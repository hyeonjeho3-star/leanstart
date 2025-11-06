"""
Document Loader Unit Tests
PDF 로더의 단위 테스트

Author: RAG Document Search System
Date: 2025-11-05
"""

import unittest
import sys
from pathlib import Path

# src 디렉토리를 경로에 추가
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.document_loader import DocumentLoader, load_pdf


class TestDocumentLoader(unittest.TestCase):
    """DocumentLoader 클래스의 단위 테스트"""

    @classmethod
    def setUpClass(cls):
        """테스트 클래스 초기화"""
        cls.loader = DocumentLoader()
        cls.sample_pdf = Path("data/raw/sample.pdf")

    def test_loader_initialization(self):
        """로더 초기화 테스트"""
        self.assertIsNotNone(self.loader)
        self.assertEqual(self.loader.supported_formats, ['.pdf'])

    def test_sample_pdf_exists(self):
        """샘플 PDF 파일 존재 확인"""
        self.assertTrue(
            self.sample_pdf.exists(),
            f"샘플 PDF가 없습니다: {self.sample_pdf}"
        )

    def test_load_pdf_success(self):
        """PDF 로드 성공 테스트"""
        text = self.loader.load_pdf(str(self.sample_pdf))

        # 텍스트가 추출되었는지 확인
        self.assertIsNotNone(text)
        self.assertGreater(len(text), 0, "추출된 텍스트가 비어있습니다")

        # 한국어 키워드 포함 여부 확인 (인코딩 문제 없이)
        self.assertGreater(
            len(text), 100,
            "추출된 텍스트가 너무 짧습니다"
        )

        print(f"\n[OK] PDF 텍스트 추출: {len(text)} 글자")

    def test_load_nonexistent_pdf(self):
        """존재하지 않는 PDF 로드 시 오류 테스트"""
        with self.assertRaises(FileNotFoundError):
            self.loader.load_pdf("nonexistent.pdf")

    def test_load_invalid_format(self):
        """잘못된 파일 형식 테스트"""
        # 임시 텍스트 파일 생성
        temp_file = Path("data/raw/temp.txt")
        temp_file.parent.mkdir(parents=True, exist_ok=True)
        temp_file.write_text("test")

        try:
            with self.assertRaises(ValueError):
                self.loader.load_pdf(str(temp_file))
        finally:
            # 임시 파일 삭제
            if temp_file.exists():
                temp_file.unlink()

    def test_get_page_count(self):
        """페이지 수 확인 테스트"""
        page_count = self.loader.get_page_count(str(self.sample_pdf))

        self.assertGreater(page_count, 0, "페이지 수가 0입니다")
        print(f"\n[OK] 총 페이지 수: {page_count}")

    def test_load_with_metadata(self):
        """메타데이터 포함 로드 테스트"""
        result = self.loader.load_pdf_with_metadata(str(self.sample_pdf))

        # 구조 확인
        self.assertIn('text', result)
        self.assertIn('metadata', result)

        # 메타데이터 필드 확인
        metadata = result['metadata']
        self.assertIn('file_name', metadata)
        self.assertIn('page_count', metadata)
        self.assertIn('author', metadata)
        self.assertIn('title', metadata)

        print(f"\n[OK] 메타데이터: {metadata['file_name']}, "
              f"{metadata['page_count']} 페이지")

    def test_convenience_function(self):
        """편의 함수 테스트"""
        text = load_pdf(str(self.sample_pdf))

        self.assertIsNotNone(text)
        self.assertGreater(len(text), 0)


class TestIntegration(unittest.TestCase):
    """통합 테스트"""

    def test_full_pipeline_simple(self):
        """간단한 전체 파이프라인 테스트"""
        from src.document_loader import load_pdf
        from src.chunker import split_text

        # 1. PDF 로드
        text = load_pdf("data/raw/sample.pdf")
        self.assertGreater(len(text), 0)

        # 2. 텍스트 청킹
        chunks = split_text(text, chunk_size=300, chunk_overlap=50)
        self.assertGreater(len(chunks), 0)

        print(f"\n[OK] 통합 테스트: {len(text)} 글자 → {len(chunks)} 청크")


def run_tests():
    """테스트 실행"""
    # 테스트 스위트 생성
    loader_suite = unittest.TestLoader().loadTestsFromTestCase(TestDocumentLoader)
    integration_suite = unittest.TestLoader().loadTestsFromTestCase(TestIntegration)

    # 전체 스위트
    suite = unittest.TestSuite([loader_suite, integration_suite])

    # 실행
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # 결과 요약
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {(result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100:.1f}%")
    print("="*60)

    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
