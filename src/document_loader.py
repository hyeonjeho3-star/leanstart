"""
Document Loader Module
PDF 파일에서 텍스트를 추출하는 모듈

Author: RAG Document Search System
Date: 2025-11-05
"""

from typing import Optional
from pathlib import Path
import logging

try:
    from pypdf import PdfReader
except ImportError:
    raise ImportError("pypdf가 설치되지 않았습니다. 'pip install pypdf'를 실행하세요.")

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentLoader:
    """PDF 문서를 로드하고 텍스트를 추출하는 클래스"""

    def __init__(self):
        """DocumentLoader 초기화"""
        self.supported_formats = ['.pdf']

    def load_pdf(self, file_path: str) -> str:
        """
        PDF 파일에서 텍스트를 추출합니다.

        Args:
            file_path (str): PDF 파일 경로

        Returns:
            str: 추출된 텍스트 (모든 페이지 통합)

        Raises:
            FileNotFoundError: 파일이 존재하지 않을 때
            ValueError: PDF가 아닌 파일이거나 손상된 경우
            Exception: 기타 예상치 못한 오류

        Examples:
            >>> loader = DocumentLoader()
            >>> text = loader.load_pdf("document.pdf")
            >>> print(len(text))
            15234
        """
        try:
            # 파일 경로 검증
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")

            if path.suffix.lower() not in self.supported_formats:
                raise ValueError(f"지원하지 않는 파일 형식입니다: {path.suffix}")

            logger.info(f"PDF 로드 중: {file_path}")

            # PDF 읽기
            reader = PdfReader(str(path))

            # 페이지 수 확인
            num_pages = len(reader.pages)
            if num_pages == 0:
                raise ValueError("PDF에 페이지가 없습니다.")

            logger.info(f"총 {num_pages}페이지 발견")

            # 모든 페이지에서 텍스트 추출
            text_content = []
            for page_num, page in enumerate(reader.pages, start=1):
                try:
                    page_text = page.extract_text()
                    if page_text and page_text.strip():
                        text_content.append(page_text)
                        logger.debug(f"페이지 {page_num}: {len(page_text)} 글자 추출")
                    else:
                        logger.warning(f"페이지 {page_num}: 추출된 텍스트 없음")
                except Exception as e:
                    logger.error(f"페이지 {page_num} 추출 오류: {e}")
                    continue

            # 전체 텍스트 결합
            full_text = "\n\n".join(text_content)

            if not full_text.strip():
                raise ValueError("PDF에서 텍스트를 추출할 수 없습니다. (스캔 이미지 PDF일 수 있습니다)")

            logger.info(f"텍스트 추출 완료: {len(full_text)} 글자")
            return full_text

        except FileNotFoundError:
            raise
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"PDF 로드 중 오류 발생: {e}")
            raise Exception(f"PDF 처리 실패: {str(e)}")

    def get_page_count(self, file_path: str) -> int:
        """
        PDF의 페이지 수를 반환합니다.

        Args:
            file_path (str): PDF 파일 경로

        Returns:
            int: 페이지 수
        """
        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")

            reader = PdfReader(str(path))
            return len(reader.pages)
        except Exception as e:
            logger.error(f"페이지 수 확인 실패: {e}")
            raise

    def load_pdf_with_metadata(self, file_path: str) -> dict:
        """
        PDF에서 텍스트와 메타데이터를 함께 추출합니다.

        Args:
            file_path (str): PDF 파일 경로

        Returns:
            dict: {
                'text': str,
                'metadata': {
                    'file_name': str,
                    'page_count': int,
                    'author': str,
                    'title': str,
                    'creation_date': str
                }
            }
        """
        try:
            path = Path(file_path)
            reader = PdfReader(str(path))

            # 텍스트 추출
            text = self.load_pdf(file_path)

            # 메타데이터 추출
            metadata = {
                'file_name': path.name,
                'page_count': len(reader.pages),
                'author': reader.metadata.get('/Author', 'Unknown'),
                'title': reader.metadata.get('/Title', path.stem),
                'creation_date': reader.metadata.get('/CreationDate', 'Unknown')
            }

            return {
                'text': text,
                'metadata': metadata
            }

        except Exception as e:
            logger.error(f"메타데이터 추출 실패: {e}")
            raise


def load_pdf(file_path: str) -> str:
    """
    편의 함수: PDF에서 텍스트를 추출합니다.

    Args:
        file_path (str): PDF 파일 경로

    Returns:
        str: 추출된 텍스트

    Examples:
        >>> text = load_pdf("document.pdf")
        >>> print(text[:100])
    """
    loader = DocumentLoader()
    return loader.load_pdf(file_path)


if __name__ == "__main__":
    # 간단한 테스트
    import sys

    if len(sys.argv) > 1:
        test_file = sys.argv[1]
        try:
            loader = DocumentLoader()
            text = loader.load_pdf(test_file)
            print(f"\n{'='*60}")
            print(f"파일: {test_file}")
            print(f"추출된 텍스트 길이: {len(text)} 글자")
            print(f"{'='*60}")
            print(f"\n처음 500자:\n{text[:500]}")
            print(f"\n{'='*60}")
        except Exception as e:
            print(f"오류: {e}")
    else:
        print("사용법: python document_loader.py <PDF 파일 경로>")
