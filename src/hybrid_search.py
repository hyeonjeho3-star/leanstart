"""
Hybrid Search Module
BM25 키워드 검색과 벡터 검색을 결합한 하이브리드 검색 엔진

Author: RAG Document Search System
Date: 2025-11-06
"""

from typing import List, Dict, Tuple
import logging
import numpy as np
from rank_bm25 import BM25Okapi

from .vector_store import VectorStore
from .embedder_onnx import ONNXEmbedder
from .search_engine import SearchResult

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HybridSearch:
    """BM25 + 벡터 검색 하이브리드 검색 엔진"""

    def __init__(
        self,
        vector_store: VectorStore,
        embedder: ONNXEmbedder,
        vector_weight: float = 0.7,
        bm25_weight: float = 0.3,
        default_top_k: int = 5
    ):
        """
        HybridSearch 초기화

        Args:
            vector_store (VectorStore): 벡터 저장소
            embedder (ONNXEmbedder): 임베딩 모델
            vector_weight (float): 벡터 검색 가중치 (기본: 0.7)
            bm25_weight (float): BM25 검색 가중치 (기본: 0.3)
            default_top_k (int): 기본 검색 결과 개수
        """
        self.vector_store = vector_store
        self.embedder = embedder
        self.vector_weight = vector_weight
        self.bm25_weight = bm25_weight
        self.default_top_k = default_top_k

        # BM25 인덱스 생성
        self.bm25_index = None
        self.documents = []
        self.doc_ids = []
        self.doc_metadata = []

        # 초기화
        self._build_bm25_index()

        logger.info(f"HybridSearch 초기화 완료")
        logger.info(f"  벡터 가중치: {vector_weight:.1f}, BM25 가중치: {bm25_weight:.1f}")
        logger.info(f"  문서 수: {len(self.documents)}개")

    def _build_bm25_index(self):
        """
        ChromaDB에서 모든 문서를 가져와 BM25 인덱스를 생성합니다.
        """
        logger.info("BM25 인덱스 생성 중...")

        # ChromaDB에서 모든 문서 가져오기
        all_docs = self.vector_store.collection.get()

        if not all_docs or not all_docs['documents']:
            logger.warning("문서가 없습니다. BM25 인덱스를 생성할 수 없습니다.")
            self.bm25_index = None
            return

        self.documents = all_docs['documents']
        self.doc_ids = all_docs['ids']
        self.doc_metadata = all_docs['metadatas']

        # 토크나이징 (공백 기반 단순 분할)
        tokenized_docs = [doc.split() for doc in self.documents]

        # BM25 인덱스 생성
        self.bm25_index = BM25Okapi(tokenized_docs)

        logger.info(f"BM25 인덱스 생성 완료: {len(self.documents)}개 문서")

    def _normalize_scores(self, scores: np.ndarray) -> np.ndarray:
        """
        점수를 0-1 범위로 정규화합니다 (Min-Max Normalization).

        Args:
            scores (np.ndarray): 원본 점수

        Returns:
            np.ndarray: 정규화된 점수 (0-1 범위)
        """
        if len(scores) == 0:
            return scores

        min_score = np.min(scores)
        max_score = np.max(scores)

        # 모든 점수가 같은 경우
        if max_score == min_score:
            return np.ones_like(scores)

        # Min-Max 정규화
        normalized = (scores - min_score) / (max_score - min_score)
        return normalized

    def search(
        self,
        query: str,
        top_k: int = None,
        min_score: float = 0.0
    ) -> List[SearchResult]:
        """
        하이브리드 검색: BM25 + 벡터 검색

        Args:
            query (str): 검색 쿼리
            top_k (int): 반환할 결과 개수
            min_score (float): 최소 점수 (결합 점수 기준)

        Returns:
            List[SearchResult]: 검색 결과 리스트 (점수 내림차순)
        """
        if top_k is None:
            top_k = self.default_top_k

        logger.info(f"하이브리드 검색: '{query}'")

        # BM25 인덱스가 없으면 벡터 검색만 사용
        if self.bm25_index is None:
            logger.warning("BM25 인덱스가 없습니다. 벡터 검색만 사용합니다.")
            from .search_engine import SearchEngine
            search_engine = SearchEngine(
                vector_store=self.vector_store,
                embedder=self.embedder,
                default_top_k=top_k
            )
            return search_engine.search(query, top_k, min_score)

        # 1. BM25 검색
        logger.info("  [1/3] BM25 검색 중...")
        tokenized_query = query.split()
        bm25_scores = self.bm25_index.get_scores(tokenized_query)

        # BM25 점수 정규화
        bm25_scores_norm = self._normalize_scores(bm25_scores)

        logger.info(f"    BM25 점수 범위: {bm25_scores.min():.3f} ~ {bm25_scores.max():.3f}")

        # 2. 벡터 검색
        logger.info("  [2/3] 벡터 검색 중...")

        # 먼저 쿼리 임베딩 생성
        query_embedding = self.embedder.encode([query])[0]  # encode() 메서드 사용

        # 더 많은 후보를 가져와서 하이브리드 결합
        vector_results = self.vector_store.search(
            query_embedding=query_embedding,  # 올바른 파라미터명
            n_results=top_k * 3  # 3배 더 가져오기
        )

        # 벡터 검색 결과를 ID 기반 딕셔너리로 변환
        # VectorStore.search()는 {'ids': [[...]], 'distances': [[...]], ...} 형식 반환
        vector_scores_dict = {}
        if vector_results and 'ids' in vector_results and vector_results['ids']:
            ids = vector_results['ids'][0]
            distances = vector_results['distances'][0]

            for doc_id, distance in zip(ids, distances):
                vector_scores_dict[doc_id] = distance

        logger.info(f"    벡터 검색 결과: {len(vector_scores_dict)}개")

        # 3. 점수 결합
        logger.info("  [3/3] 점수 결합 중...")

        combined_results = []

        for i, doc_id in enumerate(self.doc_ids):
            # BM25 점수 (정규화됨, 0-1)
            bm25_score = bm25_scores_norm[i]

            # 벡터 점수 (거리 → 유사도 변환, ChromaDB는 거리 반환)
            # 거리가 작을수록 유사도가 높으므로 (1 - distance)로 변환
            vector_score = 0.0
            if doc_id in vector_scores_dict:
                distance = vector_scores_dict[doc_id]
                # 거리를 유사도로 변환 (L2 distance 가정)
                # ChromaDB의 L2 거리는 보통 0-2 범위
                vector_score = max(0, 1 - distance / 2)

            # 가중 평균 (벡터 0.7, BM25 0.3)
            combined_score = (
                self.vector_weight * vector_score +
                self.bm25_weight * bm25_score
            )

            # 최소 점수 필터링
            if combined_score >= min_score:
                combined_results.append({
                    'doc_id': doc_id,
                    'document': self.documents[i],
                    'metadata': self.doc_metadata[i],
                    'score': combined_score,
                    'bm25_score': bm25_score,
                    'vector_score': vector_score
                })

        # 점수 내림차순 정렬
        combined_results.sort(key=lambda x: x['score'], reverse=True)

        # 상위 K개 선택
        top_results = combined_results[:top_k]

        logger.info(f"  결합 완료: {len(top_results)}개 결과 (총 {len(combined_results)}개 중)")

        # SearchResult 형식으로 변환
        search_results = []
        for result in top_results:
            search_results.append(
                SearchResult(
                    document=result['document'],
                    score=result['score'],
                    metadata=result['metadata'],
                    doc_id=result['doc_id'],
                    rank=len(search_results) + 1  # rank 추가
                )
            )

        return search_results

    def rebuild_index(self):
        """
        BM25 인덱스를 재생성합니다.
        새로운 문서가 추가되었을 때 호출하세요.
        """
        logger.info("BM25 인덱스 재생성 중...")
        self._build_bm25_index()

    def get_stats(self) -> Dict:
        """
        검색 엔진 통계를 반환합니다.

        Returns:
            Dict: 통계 정보
        """
        return {
            'total_documents': len(self.documents),
            'vector_weight': self.vector_weight,
            'bm25_weight': self.bm25_weight,
            'bm25_index_exists': self.bm25_index is not None,
            'default_top_k': self.default_top_k
        }


if __name__ == "__main__":
    from src.document_indexer import DocumentIndexer

    print("=" * 70)
    print(" HybridSearch 테스트")
    print("=" * 70)

    # 인덱서 생성
    indexer = DocumentIndexer(
        collection_name="rag_documents",
        persist_directory="data/vector_db",
        use_gpu=True
    )

    # 하이브리드 검색 엔진 생성
    hybrid_search = HybridSearch(
        vector_store=indexer.vector_store,
        embedder=indexer.embedder,
        vector_weight=0.7,
        bm25_weight=0.3,
        default_top_k=5
    )

    # 통계
    stats = hybrid_search.get_stats()
    print(f"\n통계:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

    # 테스트 쿼리
    test_queries = [
        "2024년 총 매출액은 얼마인가요?",  # 정확한 키워드 (BM25 유리)
        "회사의 재무 상태를 알려주세요",  # 의미 기반 (벡터 유리)
        "영업이익 증가율"  # 키워드 중심 (BM25 유리)
    ]

    for i, query in enumerate(test_queries, 1):
        print(f"\n[쿼리 {i}] {query}")
        print("-" * 70)

        results = hybrid_search.search(query, top_k=3, min_score=0.0)

        for j, result in enumerate(results, 1):
            print(f"\n  결과 {j}:")
            print(f"    점수: {result.score:.3f}")
            print(f"    문서: {result.document[:100]}...")
            print(f"    메타데이터: {result.metadata}")

    print("\n" + "=" * 70)
    print(" 테스트 완료!")
    print("=" * 70)
