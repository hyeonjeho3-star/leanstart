"""
Batch PDF Processor
폴더 내 모든 PDF를 자동으로 인덱싱하는 일괄 처리 도구

Author: RAG Document Search System
Date: 2025-11-06
"""

import sys
import time
import json
from pathlib import Path
from typing import List, Dict
from datetime import datetime
from tqdm import tqdm

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_indexer import DocumentIndexer
from src.hybrid_search import HybridSearch


class BatchProcessor:
    """PDF 일괄 처리 클래스"""

    def __init__(
        self,
        indexer: DocumentIndexer = None,
        rebuild_hybrid_index: bool = True
    ):
        """
        BatchProcessor 초기화

        Args:
            indexer (DocumentIndexer): 문서 인덱서 (None이면 자동 생성)
            rebuild_hybrid_index (bool): 하이브리드 검색 인덱스 재생성 여부
        """
        if indexer is None:
            print("인덱서 초기화 중...")
            self.indexer = DocumentIndexer(
                collection_name="rag_documents",
                persist_directory="data/vector_db",
                use_gpu=True
            )
        else:
            self.indexer = indexer

        self.rebuild_hybrid_index = rebuild_hybrid_index
        self.processed = []
        self.failed = []
        self.skipped = []
        self.existing_files = set()

        # 기존 문서 목록 가져오기
        self._load_existing_files()

    def _load_existing_files(self):
        """기존 인덱싱된 문서 목록 로드"""
        try:
            all_docs = self.indexer.vector_store.collection.get()

            if all_docs and all_docs['metadatas']:
                for metadata in all_docs['metadatas']:
                    file_name = metadata.get('file_name', '')
                    if file_name:
                        self.existing_files.add(file_name)

            print(f"기존 인덱싱된 문서: {len(self.existing_files)}개")

        except Exception as e:
            print(f"⚠️ 기존 문서 목록 로드 실패: {e}")

    def is_duplicate(self, pdf_path: Path) -> bool:
        """
        중복 문서 체크

        Args:
            pdf_path (Path): PDF 파일 경로

        Returns:
            bool: 중복이면 True
        """
        file_name = pdf_path.name
        return file_name in self.existing_files

    def process_file(self, pdf_path: Path, skip_duplicates: bool = True) -> Dict:
        """
        단일 PDF 파일 처리

        Args:
            pdf_path (Path): PDF 파일 경로
            skip_duplicates (bool): 중복 파일 건너뛰기

        Returns:
            Dict: 처리 결과
        """
        file_name = pdf_path.name

        # 중복 체크
        if skip_duplicates and self.is_duplicate(pdf_path):
            return {
                'status': 'skipped',
                'file_name': file_name,
                'reason': 'duplicate'
            }

        # 인덱싱
        try:
            start_time = time.time()

            result = self.indexer.index_pdf(
                str(pdf_path),
                metadata={
                    "source": "batch_upload",
                    "uploaded_file": file_name,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "batch_id": datetime.now().strftime("%Y%m%d_%H%M%S")
                }
            )

            elapsed = time.time() - start_time

            # 기존 파일 목록에 추가
            self.existing_files.add(file_name)

            return {
                'status': 'success',
                'file_name': file_name,
                'chunks_added': result['chunks_added'],
                'time_taken': elapsed
            }

        except Exception as e:
            return {
                'status': 'failed',
                'file_name': file_name,
                'error': str(e)
            }

    def process_folder(
        self,
        folder_path: str,
        skip_duplicates: bool = True,
        pattern: str = "*.pdf"
    ) -> Dict:
        """
        폴더 내 모든 PDF 처리

        Args:
            folder_path (str): 폴더 경로
            skip_duplicates (bool): 중복 파일 건너뛰기
            pattern (str): 파일 패턴 (기본: *.pdf)

        Returns:
            Dict: 처리 결과 요약
        """
        folder = Path(folder_path)

        if not folder.exists():
            print(f"❌ 폴더가 존재하지 않습니다: {folder_path}")
            return self.get_summary()

        if not folder.is_dir():
            print(f"❌ 폴더가 아닙니다: {folder_path}")
            return self.get_summary()

        # PDF 파일 목록
        pdf_files = list(folder.glob(pattern))

        if not pdf_files:
            print(f"⚠️ PDF 파일을 찾을 수 없습니다: {folder_path}")
            return self.get_summary()

        print(f"\n📁 폴더: {folder_path}")
        print(f"📄 발견된 PDF: {len(pdf_files)}개")
        print(f"🔄 중복 건너뛰기: {'예' if skip_duplicates else '아니오'}")
        print("=" * 70)

        # 진행 표시와 함께 처리
        for pdf_path in tqdm(pdf_files, desc="문서 인덱싱", unit="파일"):
            result = self.process_file(pdf_path, skip_duplicates)

            if result['status'] == 'success':
                self.processed.append(result)
                tqdm.write(f"  ✅ {result['file_name']} ({result['chunks_added']}개 청크, {result['time_taken']:.1f}s)")

            elif result['status'] == 'skipped':
                self.skipped.append(result)
                tqdm.write(f"  ⚠️ {result['file_name']} (중복)")

            elif result['status'] == 'failed':
                self.failed.append(result)
                tqdm.write(f"  ❌ {result['file_name']} - {result['error'][:50]}")

        # 하이브리드 검색 인덱스 재생성
        if self.rebuild_hybrid_index and len(self.processed) > 0:
            print("\n🔄 하이브리드 검색 BM25 인덱스 재생성 중...")
            try:
                hybrid_search = HybridSearch(
                    vector_store=self.indexer.vector_store,
                    embedder=self.indexer.embedder
                )
                hybrid_search.rebuild_index()
                print("✅ BM25 인덱스 재생성 완료")
            except Exception as e:
                print(f"⚠️ BM25 인덱스 재생성 실패: {e}")

        return self.get_summary()

    def get_summary(self) -> Dict:
        """
        처리 결과 요약

        Returns:
            Dict: 요약 정보
        """
        total_chunks = sum(r['chunks_added'] for r in self.processed)
        total_time = sum(r['time_taken'] for r in self.processed)

        return {
            'total_files': len(self.processed) + len(self.failed) + len(self.skipped),
            'processed': len(self.processed),
            'skipped': len(self.skipped),
            'failed': len(self.failed),
            'total_chunks_added': total_chunks,
            'total_time': total_time,
            'processed_files': [r['file_name'] for r in self.processed],
            'skipped_files': [r['file_name'] for r in self.skipped],
            'failed_files': [(r['file_name'], r['error']) for r in self.failed]
        }

    def print_report(self):
        """처리 결과 리포트 출력"""
        summary = self.get_summary()

        print("\n" + "=" * 70)
        print(" 📊 일괄 처리 결과 리포트")
        print("=" * 70)

        print(f"\n전체 파일: {summary['total_files']}개")
        print(f"  ✅ 성공: {summary['processed']}개")
        print(f"  ⚠️ 중복 건너뜀: {summary['skipped']}개")
        print(f"  ❌ 실패: {summary['failed']}개")

        print(f"\n처리 통계:")
        print(f"  총 추가된 청크: {summary['total_chunks_added']}개")
        print(f"  총 소요 시간: {summary['total_time']:.1f}초")

        if summary['processed'] > 0:
            avg_time = summary['total_time'] / summary['processed']
            avg_chunks = summary['total_chunks_added'] / summary['processed']
            print(f"  평균 처리 시간: {avg_time:.1f}초/파일")
            print(f"  평균 청크 수: {avg_chunks:.0f}개/파일")

        if summary['failed'] > 0:
            print(f"\n❌ 실패한 파일:")
            for file_name, error in summary['failed_files']:
                print(f"  - {file_name}: {error[:80]}")

        print("\n" + "=" * 70)

    def save_report(self, output_file: str = "batch_processing_report.json"):
        """
        처리 결과를 JSON 파일로 저장

        Args:
            output_file (str): 출력 파일명
        """
        summary = self.get_summary()

        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": summary,
            "processed_details": self.processed,
            "failed_details": self.failed,
            "skipped_details": self.skipped
        }

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(f"\n💾 리포트 저장: {output_file}")


def main():
    """메인 함수 - CLI 인터페이스"""
    import argparse

    parser = argparse.ArgumentParser(
        description="RAG 시스템 PDF 일괄 처리 도구"
    )

    parser.add_argument(
        "--folder",
        type=str,
        required=True,
        help="처리할 PDF 파일이 있는 폴더 경로"
    )

    parser.add_argument(
        "--skip-duplicates",
        action="store_true",
        default=True,
        help="중복 파일 건너뛰기 (기본: True)"
    )

    parser.add_argument(
        "--pattern",
        type=str,
        default="*.pdf",
        help="파일 패턴 (기본: *.pdf)"
    )

    parser.add_argument(
        "--report",
        type=str,
        default="batch_processing_report.json",
        help="리포트 파일명 (기본: batch_processing_report.json)"
    )

    args = parser.parse_args()

    # 배치 처리 실행
    print("=" * 70)
    print(" RAG 시스템 일괄 처리 도구")
    print("=" * 70)

    processor = BatchProcessor()

    # 폴더 처리
    processor.process_folder(
        folder_path=args.folder,
        skip_duplicates=args.skip_duplicates,
        pattern=args.pattern
    )

    # 리포트 출력
    processor.print_report()

    # 리포트 저장
    processor.save_report(args.report)

    print("\n✅ 일괄 처리 완료!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ 사용자가 중단했습니다.")
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
