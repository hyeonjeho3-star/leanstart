"""
Text Chunker Module
텍스트를 작은 청크로 분할하는 모듈

Author: RAG Document Search System
Date: 2025-11-05
"""

from typing import List, Optional
import logging
import re

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextChunker:
    """텍스트를 청크로 분할하는 클래스"""

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 100,
        separators: Optional[List[str]] = None
    ):
        """
        TextChunker 초기화

        Args:
            chunk_size (int): 청크의 최대 길이 (글자 수)
            chunk_overlap (int): 청크 간 중복 길이
            separators (List[str]): 분할 우선순위 구분자 리스트
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # 기본 구분자: 한국어 문장 단위 우선
        if separators is None:
            self.separators = [
                "\n\n",  # 문단
                "\n",    # 줄바꿈
                ". ",    # 영어 문장
                "。",    # 일본어/중국어 문장
                "! ",    # 느낌표
                "? ",    # 물음표
                ".",     # 마침표만
                " ",     # 공백
                ""       # 마지막 수단: 글자 단위
            ]
        else:
            self.separators = separators

        logger.info(f"TextChunker 초기화: chunk_size={chunk_size}, overlap={chunk_overlap}")

    def split_text(self, text: str) -> List[str]:
        """
        텍스트를 청크로 분할합니다.

        Args:
            text (str): 분할할 텍스트

        Returns:
            List[str]: 청크 리스트

        Examples:
            >>> chunker = TextChunker(chunk_size=100, chunk_overlap=20)
            >>> text = "긴 텍스트..." * 100
            >>> chunks = chunker.split_text(text)
            >>> len(chunks)
            5
        """
        if not text or not text.strip():
            logger.warning("빈 텍스트가 입력되었습니다.")
            return []

        # 텍스트 정규화
        text = self._normalize_text(text)

        # 재귀적 분할
        chunks = self._split_text_recursive(text, self.separators)

        # 오버랩 적용
        if self.chunk_overlap > 0:
            chunks = self._add_overlap(chunks)

        # 빈 청크 제거
        chunks = [chunk for chunk in chunks if chunk.strip()]

        logger.info(f"텍스트 분할 완료: {len(chunks)}개 청크 생성")
        return chunks

    def _normalize_text(self, text: str) -> str:
        """
        텍스트를 정규화합니다.

        Args:
            text (str): 원본 텍스트

        Returns:
            str: 정규화된 텍스트
        """
        # 연속된 공백을 하나로
        text = re.sub(r' +', ' ', text)

        # 연속된 줄바꿈 제한 (최대 2개)
        text = re.sub(r'\n{3,}', '\n\n', text)

        # 탭을 공백으로
        text = text.replace('\t', ' ')

        return text.strip()

    def _split_text_recursive(
        self,
        text: str,
        separators: List[str]
    ) -> List[str]:
        """
        재귀적으로 텍스트를 분할합니다.

        Args:
            text (str): 분할할 텍스트
            separators (List[str]): 사용할 구분자 리스트

        Returns:
            List[str]: 청크 리스트
        """
        final_chunks = []

        # 구분자 선택
        separator = separators[0] if separators else ""

        # 현재 구분자로 분할
        if separator:
            splits = text.split(separator)
        else:
            # 마지막 수단: 글자 단위 분할
            splits = [text]

        # 각 분할된 부분 처리
        current_chunk = ""

        for split in splits:
            # 분할된 조각이 이미 너무 크면 다음 구분자로 재귀
            if len(split) > self.chunk_size:
                # 현재 청크가 있으면 저장
                if current_chunk:
                    final_chunks.append(current_chunk)
                    current_chunk = ""

                # 다음 구분자로 재귀 분할
                if len(separators) > 1:
                    sub_chunks = self._split_text_recursive(split, separators[1:])
                    final_chunks.extend(sub_chunks)
                else:
                    # 더 이상 구분자가 없으면 강제 분할
                    for i in range(0, len(split), self.chunk_size):
                        final_chunks.append(split[i:i + self.chunk_size])

            # 현재 청크에 추가 가능하면 추가
            elif len(current_chunk) + len(split) + len(separator) <= self.chunk_size:
                if current_chunk:
                    current_chunk += separator + split
                else:
                    current_chunk = split

            # 현재 청크가 가득 찼으면 저장하고 새 청크 시작
            else:
                if current_chunk:
                    final_chunks.append(current_chunk)
                current_chunk = split

        # 마지막 청크 추가
        if current_chunk:
            final_chunks.append(current_chunk)

        return final_chunks

    def _add_overlap(self, chunks: List[str]) -> List[str]:
        """
        청크 간 오버랩을 추가합니다.

        Args:
            chunks (List[str]): 원본 청크 리스트

        Returns:
            List[str]: 오버랩이 추가된 청크 리스트
        """
        if len(chunks) <= 1:
            return chunks

        overlapped_chunks = []

        for i in range(len(chunks)):
            chunk = chunks[i]

            # 이전 청크의 끝부분 추가
            if i > 0 and self.chunk_overlap > 0:
                prev_chunk = chunks[i - 1]
                overlap_text = prev_chunk[-self.chunk_overlap:]
                chunk = overlap_text + " " + chunk

            overlapped_chunks.append(chunk)

        return overlapped_chunks

    def get_chunk_metadata(self, chunks: List[str]) -> List[dict]:
        """
        각 청크의 메타데이터를 생성합니다.

        Args:
            chunks (List[str]): 청크 리스트

        Returns:
            List[dict]: 메타데이터 리스트
        """
        metadata_list = []

        for i, chunk in enumerate(chunks):
            metadata = {
                'chunk_id': i,
                'chunk_length': len(chunk),
                'chunk_words': len(chunk.split()),
                'chunk_preview': chunk[:50] + "..." if len(chunk) > 50 else chunk
            }
            metadata_list.append(metadata)

        return metadata_list


def split_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> List[str]:
    """
    편의 함수: 텍스트를 청크로 분할합니다.

    Args:
        text (str): 분할할 텍스트
        chunk_size (int): 청크 크기
        chunk_overlap (int): 오버랩 크기

    Returns:
        List[str]: 청크 리스트

    Examples:
        >>> chunks = split_text("긴 텍스트...", chunk_size=500)
        >>> len(chunks)
        3
    """
    chunker = TextChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return chunker.split_text(text)


if __name__ == "__main__":
    # 간단한 테스트
    test_text = """
    2024년 우리 회사의 총 매출액은 50억원을 기록했습니다.
    영업이익은 8억원으로 전년도 5억 대비 60% 증가했습니다.
    순이익은 6억원을 기록하여 목표치를 초과 달성했습니다.

    주요 성장 동력은 다음과 같습니다:
    - AI 솔루션 부문: 20억원 (전체 매출의 40%)
    - 클라우드 서비스: 15억원 (30%)
    - 컨설팅 서비스: 10억원 (20%)
    - 기타: 5억원 (10%)

    올해 우리 회사는 여러 중요한 이정표를 달성했습니다.
    GPU 기반 RAG 시스템 개발을 완료했으며,
    한국어 자연어처리 엔진 성능을 30% 향상시켰습니다.
    """ * 3  # 반복해서 긴 텍스트 만들기

    print("="*60)
    print("Text Chunker Test")
    print("="*60)

    chunker = TextChunker(chunk_size=200, chunk_overlap=50)
    chunks = chunker.split_text(test_text)

    print(f"\nOriginal text length: {len(test_text)} characters")
    print(f"Number of chunks: {len(chunks)}")
    print(f"\nFirst 3 chunks:\n")

    for i, chunk in enumerate(chunks[:3]):
        print(f"--- Chunk {i+1} ({len(chunk)} chars) ---")
        print(chunk[:100] + "..." if len(chunk) > 100 else chunk)
        print()

    # 메타데이터 출력
    metadata = chunker.get_chunk_metadata(chunks)
    print("Chunk metadata:")
    for i, meta in enumerate(metadata[:3]):
        print(f"Chunk {i+1}: {meta}")
