"""
Vector Store Module
ChromaDB를 사용한 벡터 데이터베이스 관리

Author: RAG Document Search System
Date: 2025-11-06
"""

from typing import List, Dict, Optional, Any
import logging
from pathlib import Path
import chromadb
from chromadb.config import Settings
import numpy as np

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorStore:
    """ChromaDB 기반 벡터 스토어"""

    def __init__(
        self,
        collection_name: str = "rag_documents",
        persist_directory: str = "data/vector_db",
        embedding_function: Optional[Any] = None
    ):
        """
        VectorStore 초기화

        Args:
            collection_name (str): 컬렉션 이름
            persist_directory (str): 데이터 저장 경로
            embedding_function: 임베딩 함수 (None이면 외부에서 임베딩 제공)
        """
        self.collection_name = collection_name
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        logger.info(f"VectorStore 초기화 중...")
        logger.info(f"  컬렉션: {collection_name}")
        logger.info(f"  저장 경로: {self.persist_directory}")

        # ChromaDB 클라이언트 생성
        try:
            self.client = chromadb.PersistentClient(
                path=str(self.persist_directory),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )

            # 컬렉션 가져오기 또는 생성
            try:
                self.collection = self.client.get_collection(name=collection_name)
                logger.info(f"  기존 컬렉션 로드: {self.collection.count()}개 문서")
            except:
                self.collection = self.client.create_collection(
                    name=collection_name,
                    metadata={"description": "RAG 문서 검색용 벡터 스토어"}
                )
                logger.info(f"  새 컬렉션 생성")

            logger.info(f"VectorStore 초기화 완료!")

        except Exception as e:
            logger.error(f"ChromaDB 초기화 실패: {e}")
            raise

    def add_documents(
        self,
        documents: List[str],
        embeddings: np.ndarray,
        metadatas: Optional[List[Dict]] = None,
        ids: Optional[List[str]] = None
    ) -> int:
        """
        문서를 벡터 스토어에 추가합니다.

        Args:
            documents (List[str]): 문서 텍스트 리스트
            embeddings (np.ndarray): 임베딩 벡터 (shape: [n_docs, embedding_dim])
            metadatas (List[Dict]): 메타데이터 리스트 (선택)
            ids (List[str]): 문서 ID 리스트 (선택, 자동 생성 가능)

        Returns:
            int: 추가된 문서 수

        Examples:
            >>> store.add_documents(
            ...     documents=["문서 1", "문서 2"],
            ...     embeddings=embeddings,
            ...     metadatas=[{"source": "pdf1"}, {"source": "pdf2"}]
            ... )
            2
        """
        n_docs = len(documents)

        if embeddings.shape[0] != n_docs:
            raise ValueError(
                f"문서 수({n_docs})와 임베딩 수({embeddings.shape[0]})가 일치하지 않습니다."
            )

        # ID 자동 생성
        if ids is None:
            existing_count = self.collection.count()
            ids = [f"doc_{existing_count + i}" for i in range(n_docs)]

        # 메타데이터 기본값
        if metadatas is None:
            metadatas = [{} for _ in range(n_docs)]

        # 임베딩을 리스트로 변환
        embeddings_list = embeddings.tolist()

        logger.info(f"{n_docs}개 문서 추가 중...")

        try:
            self.collection.add(
                documents=documents,
                embeddings=embeddings_list,
                metadatas=metadatas,
                ids=ids
            )

            logger.info(f"문서 추가 완료! (총 {self.collection.count()}개)")
            return n_docs

        except Exception as e:
            logger.error(f"문서 추가 실패: {e}")
            raise

    def search(
        self,
        query_embedding: np.ndarray,
        n_results: int = 5,
        where: Optional[Dict] = None,
        where_document: Optional[Dict] = None
    ) -> Dict:
        """
        벡터 유사도 검색을 수행합니다.

        Args:
            query_embedding (np.ndarray): 쿼리 임베딩 벡터
            n_results (int): 반환할 결과 수
            where (Dict): 메타데이터 필터 (선택)
            where_document (Dict): 문서 내용 필터 (선택)

        Returns:
            Dict: 검색 결과
                - ids: 문서 ID 리스트
                - documents: 문서 텍스트 리스트
                - distances: 거리 리스트 (낮을수록 유사)
                - metadatas: 메타데이터 리스트

        Examples:
            >>> results = store.search(query_embedding, n_results=3)
            >>> for i, doc in enumerate(results['documents'][0]):
            ...     print(f"{i+1}. {doc} (거리: {results['distances'][0][i]:.3f})")
        """
        # 1차원 벡터를 2차원으로 변환
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)

        query_embeddings_list = query_embedding.tolist()

        logger.info(f"검색 수행 중 (상위 {n_results}개)...")

        try:
            results = self.collection.query(
                query_embeddings=query_embeddings_list,
                n_results=n_results,
                where=where,
                where_document=where_document
            )

            logger.info(f"검색 완료: {len(results['ids'][0])}개 결과")
            return results

        except Exception as e:
            logger.error(f"검색 실패: {e}")
            raise

    def delete_documents(self, ids: List[str]) -> int:
        """
        문서를 삭제합니다.

        Args:
            ids (List[str]): 삭제할 문서 ID 리스트

        Returns:
            int: 삭제된 문서 수
        """
        logger.info(f"{len(ids)}개 문서 삭제 중...")

        try:
            self.collection.delete(ids=ids)
            logger.info(f"삭제 완료! (남은 문서: {self.collection.count()}개)")
            return len(ids)

        except Exception as e:
            logger.error(f"삭제 실패: {e}")
            raise

    def clear(self):
        """컬렉션의 모든 문서를 삭제합니다."""
        logger.warning(f"컬렉션 '{self.collection_name}' 초기화 중...")

        try:
            self.client.delete_collection(name=self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "RAG 문서 검색용 벡터 스토어"}
            )
            logger.info(f"컬렉션 초기화 완료!")

        except Exception as e:
            logger.error(f"초기화 실패: {e}")
            raise

    def get_document_by_id(self, doc_id: str) -> Optional[Dict]:
        """
        ID로 문서를 조회합니다.

        Args:
            doc_id (str): 문서 ID

        Returns:
            Dict: 문서 정보 (없으면 None)
        """
        try:
            result = self.collection.get(ids=[doc_id])

            if not result['ids']:
                return None

            return {
                'id': result['ids'][0],
                'document': result['documents'][0],
                'metadata': result['metadatas'][0] if result['metadatas'] else {}
            }

        except Exception as e:
            logger.error(f"문서 조회 실패: {e}")
            return None

    def count(self) -> int:
        """저장된 문서 수를 반환합니다."""
        return self.collection.count()

    def get_all_documents(self) -> Dict:
        """모든 문서를 반환합니다."""
        try:
            return self.collection.get()
        except Exception as e:
            logger.error(f"문서 조회 실패: {e}")
            raise

    def update_metadata(self, doc_id: str, metadata: Dict):
        """문서의 메타데이터를 업데이트합니다."""
        try:
            self.collection.update(
                ids=[doc_id],
                metadatas=[metadata]
            )
            logger.info(f"메타데이터 업데이트 완료: {doc_id}")

        except Exception as e:
            logger.error(f"메타데이터 업데이트 실패: {e}")
            raise

    def get_stats(self) -> Dict:
        """벡터 스토어 통계를 반환합니다."""
        return {
            'collection_name': self.collection_name,
            'document_count': self.count(),
            'persist_directory': str(self.persist_directory)
        }


if __name__ == "__main__":
    # 간단한 테스트
    print("=" * 60)
    print("VectorStore 테스트")
    print("=" * 60)

    # 테스트용 임시 스토어
    store = VectorStore(
        collection_name="test_collection",
        persist_directory="data/vector_db_test"
    )

    # 컬렉션 초기화
    store.clear()

    # 테스트 데이터
    documents = [
        "2024년 총 매출액은 50억원입니다.",
        "영업이익은 8억원으로 전년 대비 60% 증가했습니다.",
        "오늘 날씨가 매우 좋습니다."
    ]

    # 더미 임베딩 생성 (실제로는 embedder 사용)
    embeddings = np.random.randn(len(documents), 768)
    # 정규화
    embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)

    metadatas = [
        {"source": "재무보고서", "page": 1},
        {"source": "재무보고서", "page": 2},
        {"source": "일기", "page": 1}
    ]

    # 문서 추가
    print(f"\n[테스트 1] 문서 추가")
    store.add_documents(documents, embeddings, metadatas)

    # 통계
    stats = store.get_stats()
    print(f"\n[통계]")
    for key, value in stats.items():
        print(f"  {key}: {value}")

    # 검색
    print(f"\n[테스트 2] 검색")
    query_embedding = np.random.randn(768)
    query_embedding = query_embedding / np.linalg.norm(query_embedding)

    results = store.search(query_embedding, n_results=2)

    print(f"상위 2개 결과:")
    for i in range(len(results['ids'][0])):
        doc = results['documents'][0][i]
        distance = results['distances'][0][i]
        print(f"  {i+1}. {doc[:50]}... (거리: {distance:.3f})")

    # 메타데이터 필터링
    print(f"\n[테스트 3] 메타데이터 필터링")
    results = store.search(
        query_embedding,
        n_results=5,
        where={"source": "재무보고서"}
    )

    print(f"재무보고서에서만 검색:")
    for i in range(len(results['ids'][0])):
        doc = results['documents'][0][i]
        print(f"  {i+1}. {doc[:50]}...")

    # 문서 조회
    print(f"\n[테스트 4] ID로 문서 조회")
    doc_info = store.get_document_by_id("doc_0")
    if doc_info:
        print(f"  ID: {doc_info['id']}")
        print(f"  문서: {doc_info['document']}")
        print(f"  메타데이터: {doc_info['metadata']}")

    # 정리
    print(f"\n[테스트 5] 컬렉션 초기화")
    store.clear()
    print(f"  문서 수: {store.count()}")

    print("\n" + "=" * 60)
    print("테스트 완료!")
    print("=" * 60)
