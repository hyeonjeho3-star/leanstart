"""
Document Indexer Module
문서를 로드하고 벡터 데이터베이스에 인덱싱하는 시스템

Author: RAG Document Search System
Date: 2025-11-06
"""

from typing import List, Dict, Optional
import logging
from pathlib import Path
import time

from .document_loader import DocumentLoader
from .chunker import TextChunker
from .embedder_onnx import ONNXEmbedder
from .vector_store import VectorStore

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentIndexer:
    """문서 인덱싱 파이프라인 관리자"""

    def __init__(
        self,
        collection_name: str = "rag_documents",
        persist_directory: str = "data/vector_db",
        chunk_size: int = 500,
        chunk_overlap: int = 100,
        use_gpu: bool = True,
        batch_size: int = 32
    ):
        """
        DocumentIndexer 초기화

        Args:
            collection_name (str): 벡터 스토어 컬렉션 이름
            persist_directory (str): 데이터 저장 경로
            chunk_size (int): 청크 크기
            chunk_overlap (int): 청크 중복 크기
            use_gpu (bool): GPU 사용 여부
            batch_size (int): 임베딩 배치 크기
        """
        logger.info("=" * 70)
        logger.info("DocumentIndexer 초기화 중...")
        logger.info("=" * 70)

        # 컴포넌트 초기화
        self.loader = DocumentLoader()
        self.chunker = TextChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        self.embedder = ONNXEmbedder(
            use_gpu=use_gpu,
            batch_size=batch_size
        )
        self.vector_store = VectorStore(
            collection_name=collection_name,
            persist_directory=persist_directory
        )

        # 통계
        self.stats = {
            'total_documents': 0,
            'total_chunks': 0,
            'total_time': 0.0
        }

        logger.info("모든 컴포넌트 초기화 완료!")
        logger.info("=" * 70)

    def index_pdf(
        self,
        pdf_path: str,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        PDF 문서를 인덱싱합니다.

        Args:
            pdf_path (str): PDF 파일 경로
            metadata (Dict): 추가 메타데이터 (선택)

        Returns:
            Dict: 인덱싱 결과
                - chunks_added: 추가된 청크 수
                - time_taken: 소요 시간
                - document_id: 문서 ID

        Examples:
            >>> indexer = DocumentIndexer()
            >>> result = indexer.index_pdf("document.pdf")
            >>> print(f"추가된 청크: {result['chunks_added']}")
        """
        start_time = time.time()
        logger.info(f"\n{'=' * 70}")
        logger.info(f"PDF 인덱싱 시작: {pdf_path}")
        logger.info(f"{'=' * 70}")

        # 1. PDF 로드
        logger.info("\n[1/4] PDF 문서 로드 중...")
        doc_data = self.loader.load_pdf_with_metadata(pdf_path)
        text = doc_data['text']
        doc_metadata = doc_data['metadata']

        # 사용자 메타데이터 병합
        if metadata:
            doc_metadata.update(metadata)

        logger.info(f"  파일: {doc_metadata['file_name']}")
        logger.info(f"  페이지: {doc_metadata['page_count']}")
        logger.info(f"  텍스트 길이: {len(text)} 글자")

        # 2. 텍스트 청킹
        logger.info(f"\n[2/4] 텍스트 청킹 중...")
        chunks = self.chunker.split_text(text)
        logger.info(f"  생성된 청크: {len(chunks)}개")
        logger.info(f"  평균 길이: {sum(len(c) for c in chunks) / len(chunks):.1f} 글자")

        # 3. 임베딩 생성 (GPU 가속)
        logger.info(f"\n[3/4] 임베딩 생성 중 (GPU)...")
        embed_start = time.time()
        embeddings = self.embedder.encode(chunks, show_progress=False)
        embed_time = time.time() - embed_start

        logger.info(f"  임베딩 shape: {embeddings.shape}")
        logger.info(f"  소요 시간: {embed_time:.2f}s")
        logger.info(f"  처리 속도: {len(chunks) / embed_time:.2f} chunks/s")

        # 4. 벡터 스토어에 추가
        logger.info(f"\n[4/4] 벡터 스토어에 추가 중...")

        # 청크별 메타데이터 생성
        chunk_metadatas = []
        for i, chunk in enumerate(chunks):
            chunk_meta = doc_metadata.copy()
            chunk_meta.update({
                'chunk_id': i,
                'chunk_length': len(chunk),
                'total_chunks': len(chunks)
            })
            chunk_metadatas.append(chunk_meta)

        # 문서 ID 생성
        doc_count = self.vector_store.count()
        doc_id_base = f"doc_{doc_count}"

        chunk_ids = [f"{doc_id_base}_chunk_{i}" for i in range(len(chunks))]

        # 추가
        self.vector_store.add_documents(
            documents=chunks,
            embeddings=embeddings,
            metadatas=chunk_metadatas,
            ids=chunk_ids
        )

        # 통계 업데이트
        total_time = time.time() - start_time
        self.stats['total_documents'] += 1
        self.stats['total_chunks'] += len(chunks)
        self.stats['total_time'] += total_time

        # 결과 요약
        logger.info(f"\n{'=' * 70}")
        logger.info(f"인덱싱 완료!")
        logger.info(f"{'=' * 70}")
        logger.info(f"  청크 추가: {len(chunks)}개")
        logger.info(f"  총 소요 시간: {total_time:.2f}s")
        logger.info(f"  벡터 스토어 총 문서: {self.vector_store.count()}개")
        logger.info(f"{'=' * 70}\n")

        return {
            'chunks_added': len(chunks),
            'time_taken': total_time,
            'document_id': doc_id_base,
            'embedding_time': embed_time
        }

    def index_multiple_pdfs(
        self,
        pdf_paths: List[str],
        metadatas: Optional[List[Dict]] = None
    ) -> Dict:
        """
        여러 PDF 문서를 일괄 인덱싱합니다.

        Args:
            pdf_paths (List[str]): PDF 파일 경로 리스트
            metadatas (List[Dict]): 각 문서의 메타데이터 리스트

        Returns:
            Dict: 전체 인덱싱 결과
        """
        if metadatas is None:
            metadatas = [{}] * len(pdf_paths)

        if len(pdf_paths) != len(metadatas):
            raise ValueError("pdf_paths와 metadatas의 길이가 일치하지 않습니다.")

        logger.info(f"\n{'=' * 70}")
        logger.info(f"{len(pdf_paths)}개 문서 일괄 인덱싱 시작")
        logger.info(f"{'=' * 70}\n")

        total_start = time.time()
        results = []

        for i, (pdf_path, metadata) in enumerate(zip(pdf_paths, metadatas), 1):
            logger.info(f"\n진행: {i}/{len(pdf_paths)}")
            try:
                result = self.index_pdf(pdf_path, metadata)
                results.append(result)
            except Exception as e:
                logger.error(f"인덱싱 실패 ({pdf_path}): {e}")
                results.append({'error': str(e)})

        total_time = time.time() - total_start

        # 전체 요약
        successful = len([r for r in results if 'error' not in r])
        total_chunks = sum(r.get('chunks_added', 0) for r in results)

        logger.info(f"\n{'=' * 70}")
        logger.info(f"일괄 인덱싱 완료!")
        logger.info(f"{'=' * 70}")
        logger.info(f"  성공: {successful}/{len(pdf_paths)}개")
        logger.info(f"  총 청크: {total_chunks}개")
        logger.info(f"  총 소요 시간: {total_time:.2f}s")
        logger.info(f"  평균 시간/문서: {total_time / len(pdf_paths):.2f}s")
        logger.info(f"{'=' * 70}\n")

        return {
            'total_documents': len(pdf_paths),
            'successful': successful,
            'total_chunks': total_chunks,
            'total_time': total_time,
            'results': results
        }

    def get_stats(self) -> Dict:
        """인덱서 통계를 반환합니다."""
        store_stats = self.vector_store.get_stats()

        return {
            **self.stats,
            'vector_store': store_stats,
            'embedder_info': self.embedder.get_model_info()
        }

    def clear_index(self):
        """벡터 스토어를 초기화합니다."""
        logger.warning("벡터 스토어 초기화 중...")
        self.vector_store.clear()
        self.stats = {
            'total_documents': 0,
            'total_chunks': 0,
            'total_time': 0.0
        }
        logger.info("초기화 완료!")


if __name__ == "__main__":
    # 간단한 테스트
    print("\n" * 2)
    print("=" * 70)
    print("DocumentIndexer 테스트")
    print("=" * 70)

    # 인덱서 생성
    indexer = DocumentIndexer(
        collection_name="test_indexer",
        persist_directory="data/vector_db_test",
        use_gpu=True
    )

    # 인덱스 초기화
    indexer.clear_index()

    # 샘플 PDF 인덱싱
    pdf_path = "data/raw/sample.pdf"

    if Path(pdf_path).exists():
        result = indexer.index_pdf(
            pdf_path,
            metadata={"category": "테스트"}
        )

        print("\n인덱싱 결과:")
        print(f"  추가된 청크: {result['chunks_added']}")
        print(f"  소요 시간: {result['time_taken']:.2f}s")
        print(f"  문서 ID: {result['document_id']}")

        # 통계
        stats = indexer.get_stats()
        print("\n인덱서 통계:")
        print(f"  총 문서: {stats['total_documents']}")
        print(f"  총 청크: {stats['total_chunks']}")
        print(f"  벡터 스토어 문서 수: {stats['vector_store']['document_count']}")

    else:
        print(f"\n[ERROR] 샘플 PDF가 없습니다: {pdf_path}")

    print("\n" + "=" * 70)
    print("테스트 완료!")
    print("=" * 70 + "\n")
