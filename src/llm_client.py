"""
LLM Client Module
Ollama LLM과의 통신 및 프롬프트 관리

Author: RAG Document Search System
Date: 2025-11-06
"""

from typing import List, Dict, Optional
import logging
import ollama

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LLMClient:
    """Ollama LLM 클라이언트"""

    # RAG 전용 프롬프트 템플릿
    RAG_SYSTEM_PROMPT = """당신은 문서 검색 결과를 기반으로 질문에 답변하는 AI 어시스턴트입니다.

다음 규칙을 따르세요:
1. 제공된 컨텍스트(문서 내용)를 기반으로만 답변하세요
2. 컨텍스트에 답변이 없으면 "제공된 문서에서 해당 정보를 찾을 수 없습니다"라고 답하세요
3. 답변은 간결하고 정확하게 작성하세요
4. 가능하면 출처(문서 이름, 페이지)를 함께 언급하세요
5. 한국어로 자연스럽게 답변하세요"""

    RAG_USER_PROMPT_TEMPLATE = """다음은 문서 검색 결과입니다:

{context}

질문: {question}

위 검색 결과를 기반으로 질문에 답변해주세요."""

    def __init__(
        self,
        model_name: str = "qwen2.5:7b",
        temperature: float = 0.7,
        max_tokens: int = 512
    ):
        """
        LLMClient 초기화

        Args:
            model_name (str): 사용할 Ollama 모델 이름
            temperature (float): 생성 온도 (0.0 ~ 1.0, 낮을수록 deterministic)
            max_tokens (int): 최대 생성 토큰 수
        """
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens

        logger.info(f"LLMClient 초기화")
        logger.info(f"  모델: {model_name}")
        logger.info(f"  Temperature: {temperature}")
        logger.info(f"  Max tokens: {max_tokens}")

        # 연결 테스트
        try:
            ollama.list()
            logger.info(f"  Ollama 서버 연결 성공!")
        except Exception as e:
            logger.error(f"Ollama 서버 연결 실패: {e}")
            raise ConnectionError(
                f"Ollama 서버에 연결할 수 없습니다. "
                f"Ollama가 실행 중인지 확인하세요: {e}"
            )

    def chat(
        self,
        messages: List[Dict[str, str]],
        stream: bool = False
    ) -> str:
        """
        LLM과 대화합니다.

        Args:
            messages (List[Dict]): 대화 메시지 리스트
                [{"role": "user", "content": "질문"}]
            stream (bool): 스트리밍 여부

        Returns:
            str: LLM 응답

        Examples:
            >>> client = LLMClient()
            >>> response = client.chat([
            ...     {"role": "user", "content": "안녕하세요"}
            ... ])
        """
        try:
            response = ollama.chat(
                model=self.model_name,
                messages=messages,
                stream=stream,
                options={
                    'temperature': self.temperature,
                    'num_predict': self.max_tokens
                }
            )

            if stream:
                return response
            else:
                return response['message']['content']

        except Exception as e:
            logger.error(f"LLM 호출 실패: {e}")
            raise

    def generate_rag_response(
        self,
        question: str,
        context: str,
        conversation_history: Optional[List[Dict]] = None
    ) -> str:
        """
        RAG 기반 답변을 생성합니다.

        Args:
            question (str): 사용자 질문
            context (str): 검색된 문서 컨텍스트
            conversation_history (List[Dict]): 이전 대화 히스토리 (선택)

        Returns:
            str: LLM 생성 답변

        Examples:
            >>> client = LLMClient()
            >>> context = "2024년 총 매출액은 50억원입니다."
            >>> response = client.generate_rag_response(
            ...     "매출이 얼마인가요?",
            ...     context
            ... )
        """
        # 프롬프트 생성
        user_prompt = self.RAG_USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question
        )

        # 메시지 구성
        messages = [
            {"role": "system", "content": self.RAG_SYSTEM_PROMPT}
        ]

        # 대화 히스토리 추가 (선택)
        if conversation_history:
            messages.extend(conversation_history[-6:])  # 최근 3턴만 (user+assistant 쌍)

        # 현재 질문 추가
        messages.append({"role": "user", "content": user_prompt})

        logger.info(f"RAG 답변 생성 중...")
        logger.info(f"  질문: {question}")
        logger.info(f"  컨텍스트 길이: {len(context)} 글자")

        # LLM 호출
        response = self.chat(messages)

        logger.info(f"  응답 길이: {len(response)} 글자")

        return response

    def generate_simple_response(
        self,
        question: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        컨텍스트 없이 간단한 답변을 생성합니다.

        Args:
            question (str): 사용자 질문
            system_prompt (str): 시스템 프롬프트 (선택)

        Returns:
            str: LLM 응답
        """
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": question})

        return self.chat(messages)

    def stream_rag_response(
        self,
        question: str,
        context: str,
        conversation_history: Optional[List[Dict]] = None
    ):
        """
        RAG 기반 답변을 스트리밍으로 생성합니다.

        Args:
            question (str): 사용자 질문
            context (str): 검색된 문서 컨텍스트
            conversation_history (List[Dict]): 이전 대화 히스토리

        Yields:
            str: LLM 응답 청크

        Examples:
            >>> client = LLMClient()
            >>> for chunk in client.stream_rag_response("질문", "컨텍스트"):
            ...     print(chunk, end='', flush=True)
        """
        # 프롬프트 생성
        user_prompt = self.RAG_USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question
        )

        # 메시지 구성
        messages = [
            {"role": "system", "content": self.RAG_SYSTEM_PROMPT}
        ]

        if conversation_history:
            messages.extend(conversation_history[-6:])

        messages.append({"role": "user", "content": user_prompt})

        # 스트리밍 호출
        stream = ollama.chat(
            model=self.model_name,
            messages=messages,
            stream=True,
            options={
                'temperature': self.temperature,
                'num_predict': self.max_tokens
            }
        )

        for chunk in stream:
            yield chunk['message']['content']

    def get_model_info(self) -> Dict:
        """모델 정보를 반환합니다."""
        return {
            'model_name': self.model_name,
            'temperature': self.temperature,
            'max_tokens': self.max_tokens
        }


if __name__ == "__main__":
    # 간단한 테스트
    print("=" * 70)
    print("LLM Client 테스트")
    print("=" * 70)

    # 클라이언트 생성
    client = LLMClient(model_name="qwen2.5:7b", temperature=0.7)

    # 모델 정보
    info = client.get_model_info()
    print(f"\n모델 정보:")
    for key, value in info.items():
        print(f"  {key}: {value}")

    # 테스트 1: 간단한 대화
    print(f"\n[테스트 1] 간단한 대화")
    print("-" * 70)
    response = client.generate_simple_response(
        "안녕하세요! 간단히 인사해주세요."
    )
    print(f"응답: {response}")

    # 테스트 2: RAG 기반 답변
    print(f"\n[테스트 2] RAG 기반 답변")
    print("-" * 70)

    context = """
    2024년 회사 재무 보고서

    1. 재무 현황
    우리 회사는 2024년 총 매출액 50억원을 기록했습니다.
    영업이익은 8억원으로 전년 대비 60% 증가했습니다.
    순이익은 6억원을 달성했습니다.

    2. 주요 성과
    - GPU 기반 RAG 시스템 개발 완료
    - 한국어 자연어처리 엔진 성능 30% 향상
    - 고객사 50개 달성
    """

    test_questions = [
        "2024년 총 매출액은 얼마인가요?",
        "영업이익은 전년 대비 얼마나 증가했나요?",
        "주요 성과는 무엇인가요?"
    ]

    for i, question in enumerate(test_questions, 1):
        print(f"\n질문 {i}: {question}")
        response = client.generate_rag_response(question, context)
        print(f"답변: {response}")

    # 테스트 3: 스트리밍 응답
    print(f"\n[테스트 3] 스트리밍 응답")
    print("-" * 70)
    print(f"질문: 회사의 전체적인 재무 상태를 요약해주세요.")
    print(f"답변: ", end='', flush=True)

    for chunk in client.stream_rag_response(
        "회사의 전체적인 재무 상태를 요약해주세요.",
        context
    ):
        print(chunk, end='', flush=True)

    print("\n\n" + "=" * 70)
    print("테스트 완료!")
    print("=" * 70)
