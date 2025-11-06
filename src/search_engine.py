"""
Search Engine Module
시맨틱 검색 엔진 및 결과 랭킹

Author: RAG Document Search System
Date: 2025-11-06
"""

from typing import List, Dict, Optional, Tuple
import logging
import time
import numpy as np

from .embedder_onnx import ONNXEmbedder
from .vector_store import VectorStore

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SearchResult:
    """검색 결과 클래스"""

    def __init__(
        self,
        document: str,
        score: float,
        metadata: Dict,
        doc_id: str,
        rank: int
    ):
        self.document = document
        self.score = score  # 유사도 점수 (높을수록 유사)
        self.metadata = metadata
        self.doc_id = doc_id
        self.rank = rank

    def __repr__(self):
        preview = self.document[:50] + "..." if len(self.document) > 50 else self.document
        return f"SearchResult(rank={self.rank}, score={self.score:.3f}, doc='{preview}')"

    def to_dict(self) -> Dict:
        """딕셔너리로 변환"""
        return {
            'rank': self.rank,
            'document': self.document,
            'score': self.score,
            'metadata': self.metadata,
            'doc_id': self.doc_id
        }


class SearchEngine:
    """시맨틱 검색 엔진"""

    def __init__(
        self,
        vector_store: VectorStore,
        embedder: ONNXEmbedder,
        default_top_k: int = 5
    ):
        """
        SearchEngine 초기화

        Args:
            vector_store (VectorStore): 벡터 데이터베이스
            embedder (ONNXEmbedder): 임베딩 생성기
            default_top_k (int): 기본 반환 결과 수
        """
        self.vector_store = vector_store
        self.embedder = embedder
        self.default_top_k = default_top_k

        logger.info("SearchEngine 초기화 완료")
        logger.info(f"  벡터 스토어: {vector_store.collection_name}")
        logger.info(f"  임베더: {embedder.get_model_info()['active_provider']}")
        logger.info(f"  기본 결과 수: {default_top_k}")

    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        filters: Optional[Dict] = None,
        min_score: float = 0.0
    ) -> List[SearchResult]:
        """
        시맨틱 검색을 수행합니다.

        Args:
            query (str): 검색 쿼리
            top_k (int): 반환할 결과 수 (None이면 기본값 사용)
            filters (Dict): 메타데이터 필터 (예: {"source": "재무보고서"})
            min_score (float): 최소 유사도 점수 (0.0 ~ 1.0)

        Returns:
            List[SearchResult]: 검색 결과 리스트

        Examples:
            >>> results = engine.search("2024년 매출액은?", top_k=3)
            >>> for result in results:
            ...     print(f"{result.rank}. {result.document[:50]} (score: {result.score:.3f})")
        """
        if top_k is None:
            top_k = self.default_top_k

        start_time = time.time()

        # 1. 쿼리 임베딩 생성
        logger.info(f"검색 쿼리: '{query}'")
        query_embedding = self.embedder.encode(query)

        # 2. 벡터 검색
        raw_results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=top_k * 2,  # 필터링을 위해 더 많이 가져옴
            where=filters
        )

        # 3. 결과 처리
        search_results = []

        for i in range(len(raw_results['ids'][0])):
            doc_id = raw_results['ids'][0][i]
            document = raw_results['documents'][0][i]
            distance = raw_results['distances'][0][i]
            metadata = raw_results['metadatas'][0][i]

            # 거리를 유사도로 변환 (L2 거리 → 코사인 유사도)
            # ChromaDB는 L2 거리를 반환하므로 변환 필요
            # 정규화된 벡터의 경우: score = 1 - (distance^2 / 2)
            score = max(0.0, 1.0 - (distance ** 2 / 2))

            # 최소 점수 필터링
            if score < min_score:
                continue

            result = SearchResult(
                document=document,
                score=score,
                metadata=metadata,
                doc_id=doc_id,
                rank=len(search_results) + 1
            )
            search_results.append(result)

            # top_k 개수 달성하면 중단
            if len(search_results) >= top_k:
                break

        elapsed = time.time() - start_time

        logger.info(f"검색 완료: {len(search_results)}개 결과 ({elapsed:.3f}s)")

        return search_results

    def search_with_reranking(
        self,
        query: str,
        top_k: int = 5,
        rerank_top_n: int = 20,
        filters: Optional[Dict] = None
    ) -> List[SearchResult]:
        """
        리랭킹을 포함한 검색 (더 정확한 결과)

        Args:
            query (str): 검색 쿼리
            top_k (int): 최종 반환 결과 수
            rerank_top_n (int): 리랭킹할 초기 후보 수
            filters (Dict): 메타데이터 필터

        Returns:
            List[SearchResult]: 리랭킹된 검색 결과
        """
        # 1차 검색: 더 많은 후보 가져오기
        candidates = self.search(
            query=query,
            top_k=rerank_top_n,
            filters=filters,
            min_score=0.0
        )

        if not candidates:
            return []

        # 2차 리랭킹: 쿼리와 각 문서의 정확한 유사도 재계산
        logger.info(f"리랭킹 수행 중 ({len(candidates)}개 후보)...")

        query_embedding = self.embedder.encode(query)
        documents = [c.document for c in candidates]
        doc_embeddings = self.embedder.encode(documents)

        # 코사인 유사도 재계산
        reranked_results = []
        for i, candidate in enumerate(candidates):
            # 정확한 유사도 계산
            similarity = np.dot(query_embedding, doc_embeddings[i])

            result = SearchResult(
                document=candidate.document,
                score=float(similarity),
                metadata=candidate.metadata,
                doc_id=candidate.doc_id,
                rank=i + 1  # 나중에 재정렬
            )
            reranked_results.append(result)

        # 점수 기준으로 재정렬
        reranked_results.sort(key=lambda x: x.score, reverse=True)

        # 순위 재할당
        for i, result in enumerate(reranked_results[:top_k]):
            result.rank = i + 1

        logger.info(f"리랭킹 완료: 상위 {top_k}개 반환")

        return reranked_results[:top_k]

    def multi_query_search(
        self,
        queries: List[str],
        top_k: int = 5,
        aggregation: str = "max"
    ) -> List[SearchResult]:
        """
        여러 쿼리로 검색 후 결과를 집계합니다.

        Args:
            queries (List[str]): 검색 쿼리 리스트
            top_k (int): 반환 결과 수
            aggregation (str): 집계 방식 ("max", "avg", "sum")

        Returns:
            List[SearchResult]: 집계된 검색 결과
        """
        logger.info(f"{len(queries)}개 쿼리로 다중 검색 수행...")

        # 각 쿼리별로 검색
        all_results = {}  # doc_id -> [scores]

        for query in queries:
            results = self.search(query, top_k=top_k * 2)

            for result in results:
                if result.doc_id not in all_results:
                    all_results[result.doc_id] = {
                        'document': result.document,
                        'metadata': result.metadata,
                        'scores': []
                    }
                all_results[result.doc_id]['scores'].append(result.score)

        # 점수 집계
        aggregated_results = []

        for doc_id, data in all_results.items():
            scores = data['scores']

            if aggregation == "max":
                final_score = max(scores)
            elif aggregation == "avg":
                final_score = sum(scores) / len(scores)
            elif aggregation == "sum":
                final_score = sum(scores)
            else:
                raise ValueError(f"지원하지 않는 집계 방식: {aggregation}")

            result = SearchResult(
                document=data['document'],
                score=final_score,
                metadata=data['metadata'],
                doc_id=doc_id,
                rank=0  # 나중에 할당
            )
            aggregated_results.append(result)

        # 정렬 및 순위 할당
        aggregated_results.sort(key=lambda x: x.score, reverse=True)

        for i, result in enumerate(aggregated_results[:top_k]):
            result.rank = i + 1

        logger.info(f"다중 검색 완료: {len(aggregated_results[:top_k])}개 결과")

        return aggregated_results[:top_k]

    def get_similar_documents(
        self,
        doc_id: str,
        top_k: int = 5
    ) -> List[SearchResult]:
        """
        주어진 문서와 유사한 문서를 찾습니다.

        Args:
            doc_id (str): 기준 문서 ID
            top_k (int): 반환 결과 수

        Returns:
            List[SearchResult]: 유사 문서 리스트
        """
        # 문서 조회
        doc_info = self.vector_store.get_document_by_id(doc_id)

        if not doc_info:
            logger.error(f"문서를 찾을 수 없습니다: {doc_id}")
            return []

        # 문서 텍스트로 검색
        return self.search(doc_info['document'], top_k=top_k + 1)[1:]  # 자기 자신 제외


if __name__ == "__main__":
    from pathlib import Path
    from .document_indexer import DocumentIndexer

    print("\n" * 2)
    print("=" * 70)
    print("SearchEngine 테스트")
    print("=" * 70)

    # 인덱서로 샘플 데이터 준비
    indexer = DocumentIndexer(
        collection_name="test_search",
        persist_directory="data/vector_db_test",
        use_gpu=True
    )

    # 인덱스 초기화
    indexer.clear_index()

    # 샘플 PDF 인덱싱
    pdf_path = "data/raw/sample.pdf"

    if Path(pdf_path).exists():
        indexer.index_pdf(pdf_path)

        # 검색 엔진 생성
        engine = SearchEngine(
            vector_store=indexer.vector_store,
            embedder=indexer.embedder,
            default_top_k=3
        )

        # 테스트 쿼리
        test_queries = [
            "2024년 매출액은 얼마인가요?",
            "직원 수는 몇 명인가요?",
            "영업이익이 얼마나 증가했나요?"
        ]

        for i, query in enumerate(test_queries, 1):
            print(f"\n[쿼리 {i}] {query}")
            print("-" * 70)

            results = engine.search(query, top_k=3)

            if results:
                for result in results:
                    print(f"\n  순위 {result.rank}: (점수: {result.score:.3f})")
                    print(f"  {result.document[:100]}...")
                    print(f"  출처: {result.metadata.get('file_name', 'N/A')}")
            else:
                print("  결과 없음")

        # 리랭킹 테스트
        print(f"\n\n[리랭킹 테스트]")
        print("-" * 70)
        query = "회사의 재무 현황"

        print(f"쿼리: {query}")
        results = engine.search_with_reranking(query, top_k=2, rerank_top_n=4)

        for result in results:
            print(f"\n  순위 {result.rank}: (점수: {result.score:.3f})")
            print(f"  {result.document[:80]}...")

    else:
        print(f"\n[ERROR] 샘플 PDF가 없습니다: {pdf_path}")

    print("\n" + "=" * 70)
    print("테스트 완료!")
    print("=" * 70 + "\n")
