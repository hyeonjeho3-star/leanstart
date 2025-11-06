"""
RAG System Module
검색 + LLM 통합 RAG 시스템

Author: RAG Document Search System
Date: 2025-11-06
"""

from typing import List, Dict, Optional, Tuple
import logging

from .search_engine import SearchEngine, SearchResult
from .llm_client import LLMClient

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGSystem:
    """통합 RAG 시스템 (검색 + 생성)"""

    def __init__(
        self,
        search_engine: SearchEngine,
        llm_client: LLMClient,
        top_k: int = 3,
        min_score: float = 0.3
    ):
        """
        RAGSystem 초기화

        Args:
            search_engine (SearchEngine): 검색 엔진
            llm_client (LLMClient): LLM 클라이언트
            top_k (int): 검색 결과 개수
            min_score (float): 최소 유사도 점수
        """
        self.search_engine = search_engine
        self.llm_client = llm_client
        self.top_k = top_k
        self.min_score = min_score

        # 대화 히스토리
        self.conversation_history: List[Dict] = []

        logger.info("RAG System 초기화 완료")
        logger.info(f"  검색 Top-K: {top_k}")
        logger.info(f"  최소 점수: {min_score}")
        logger.info(f"  LLM 모델: {llm_client.model_name}")

    def query(
        self,
        question: str,
        use_history: bool = True,
        stream: bool = False
    ) -> Dict:
        """
        RAG 쿼리: 검색 + 답변 생성

        Args:
            question (str): 사용자 질문
            use_history (bool): 대화 히스토리 사용 여부
            stream (bool): 스트리밍 여부

        Returns:
            Dict: 결과
                - question: 질문
                - answer: 답변
                - sources: 출처 정보
                - search_results: 검색 결과
        """
        logger.info(f"\n{'='*70}")
        logger.info(f"RAG 쿼리: {question}")
        logger.info(f"{'='*70}")

        # 1. 검색
        logger.info(f"[1/2] 문서 검색 중...")
        search_results = self.search_engine.search(
            query=question,
            top_k=self.top_k,
            min_score=self.min_score
        )

        if not search_results:
            logger.warning("관련 문서를 찾을 수 없습니다.")
            return {
                'question': question,
                'answer': "죄송합니다. 관련된 문서를 찾을 수 없습니다. 다른 질문을 시도해보세요.",
                'sources': [],
                'search_results': []
            }

        logger.info(f"  검색 결과: {len(search_results)}개")

        # 2. 컨텍스트 구성
        context = self._build_context(search_results)
        logger.info(f"  컨텍스트 길이: {len(context)} 글자")

        # 3. LLM 답변 생성
        logger.info(f"[2/2] LLM 답변 생성 중...")

        history = self.conversation_history if use_history else None

        if stream:
            # 스트리밍은 generator 반환
            answer_generator = self.llm_client.stream_rag_response(
                question=question,
                context=context,
                conversation_history=history
            )

            return {
                'question': question,
                'answer_stream': answer_generator,
                'sources': self._extract_sources(search_results),
                'search_results': search_results
            }
        else:
            answer = self.llm_client.generate_rag_response(
                question=question,
                context=context,
                conversation_history=history
            )

            logger.info(f"  답변 생성 완료 ({len(answer)} 글자)")

            # 4. 출처 정보 추출
            sources = self._extract_sources(search_results)

            # 5. 출처가 포함된 답변 생성
            formatted_answer = self.format_answer_with_sources(answer, sources)

            # 6. 히스토리 업데이트
            if use_history:
                self.conversation_history.append(
                    {"role": "user", "content": question}
                )
                self.conversation_history.append(
                    {"role": "assistant", "content": answer}
                )

            return {
                'question': question,
                'answer': answer,  # 원본 답변 (LLM만)
                'formatted_answer': formatted_answer,  # 출처 포함 답변
                'sources': sources,
                'search_results': search_results
            }

    def _build_context(self, search_results: List[SearchResult]) -> str:
        """
        검색 결과로부터 컨텍스트를 구성합니다.

        Args:
            search_results (List[SearchResult]): 검색 결과

        Returns:
            str: 컨텍스트
        """
        context_parts = []

        for i, result in enumerate(search_results, 1):
            # 출처 정보
            source = result.metadata.get('file_name', 'Unknown')
            page = result.metadata.get('page_count', '?')

            # 컨텍스트 추가
            context_parts.append(
                f"[문서 {i}] {source} (페이지: {page})\n"
                f"유사도: {result.score:.3f}\n"
                f"내용: {result.document}\n"
            )

        return "\n".join(context_parts)

    def _extract_sources(self, search_results: List[SearchResult]) -> List[Dict]:
        """
        검색 결과에서 출처 정보를 추출합니다.

        Args:
            search_results (List[SearchResult]): 검색 결과

        Returns:
            List[Dict]: 출처 정보 리스트
        """
        sources = []

        for result in search_results:
            # 미리보기 텍스트 (150자로 확장, 더 많은 컨텍스트 제공)
            preview = result.document[:150].strip()
            if len(result.document) > 150:
                preview += "..."

            sources.append({
                'file_name': result.metadata.get('file_name', 'Unknown'),
                'page': result.metadata.get('page_count', '?'),
                'score': result.score,
                'preview': preview,
                'full_text': result.document  # 전체 텍스트도 포함
            })

        return sources

    def format_answer_with_sources(self, answer: str, sources: List[Dict]) -> str:
        """
        답변에 출처 정보를 포맷팅하여 추가합니다.

        Args:
            answer (str): LLM 답변
            sources (List[Dict]): 출처 정보 리스트

        Returns:
            str: 출처가 포함된 포맷팅된 답변
        """
        if not sources:
            return answer

        formatted = answer + "\n\n"
        formatted += "=" * 70 + "\n"
        formatted += "📚 **참고 문서 출처**\n"
        formatted += "=" * 70 + "\n\n"

        for i, source in enumerate(sources, 1):
            formatted += f"**[{i}] {source['file_name']}** (페이지: {source['page']}, 유사도: {source['score']:.3f})\n"
            formatted += f"```\n{source['preview']}\n```\n\n"

        return formatted

    def clear_history(self):
        """대화 히스토리를 초기화합니다."""
        self.conversation_history = []
        logger.info("대화 히스토리 초기화 완료")

    def get_history(self) -> List[Dict]:
        """대화 히스토리를 반환합니다."""
        return self.conversation_history.copy()


if __name__ == "__main__":
    from src.document_indexer import DocumentIndexer

    print("\n" * 2)
    print("=" * 70)
    print("RAG System 테스트")
    print("=" * 70)

    # 인덱서 생성
    indexer = DocumentIndexer(
        collection_name="rag_test",
        persist_directory="data/vector_db",
        use_gpu=True
    )

    # 검색 엔진 생성
    search_engine = SearchEngine(
        vector_store=indexer.vector_store,
        embedder=indexer.embedder
    )

    # LLM 클라이언트 생성
    llm_client = LLMClient(model_name="qwen2.5:7b")

    # RAG 시스템 생성
    rag = RAGSystem(
        search_engine=search_engine,
        llm_client=llm_client,
        top_k=3
    )

    # 테스트 쿼리
    test_questions = [
        "2024년 총 매출액은 얼마인가요?",
        "영업이익이 전년 대비 얼마나 증가했나요?",
        "회사의 주요 성과를 알려주세요"
    ]

    for i, question in enumerate(test_questions, 1):
        print(f"\n[질문 {i}] {question}")
        print("-" * 70)

        result = rag.query(question, use_history=True)

        print(f"\n답변: {result['answer']}")

        print(f"\n출처:")
        for j, source in enumerate(result['sources'], 1):
            print(f"  {j}. {source['file_name']} (점수: {source['score']:.3f})")

    print("\n" + "=" * 70)
    print("테스트 완료!")
    print("=" * 70)
