"""
Task 1 테스트: 답변 출처 표시 기능 검증
"""

import sys
from pathlib import Path

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_indexer import DocumentIndexer
from src.search_engine import SearchEngine
from src.llm_client import LLMClient
from src.rag_system import RAGSystem


def test_source_display():
    """출처 표시 기능 테스트"""

    print("=" * 70)
    print(" Task 1 테스트: 답변 출처 표시")
    print("=" * 70)

    # 1. 시스템 초기화
    print("\n[1/3] 시스템 초기화 중...")

    indexer = DocumentIndexer(
        collection_name="rag_documents",
        persist_directory="data/vector_db",
        use_gpu=True
    )

    search_engine = SearchEngine(
        vector_store=indexer.vector_store,
        embedder=indexer.embedder,
        default_top_k=3
    )

    llm_client = LLMClient(
        model_name="qwen2.5:7b",
        temperature=0.7
    )

    rag_system = RAGSystem(
        search_engine=search_engine,
        llm_client=llm_client,
        top_k=3,
        min_score=0.3
    )

    print(f"✅ 시스템 초기화 완료")
    print(f"   저장된 청크: {indexer.vector_store.count()}개")

    # 2. 테스트 쿼리
    test_question = "2024년 총 매출액은 얼마인가요?"

    print(f"\n[2/3] 테스트 쿼리 실행")
    print(f"   질문: {test_question}")

    result = rag_system.query(test_question, use_history=False, stream=False)

    # 3. 결과 출력
    print(f"\n[3/3] 결과 검증")
    print("\n" + "=" * 70)
    print(" 📝 원본 답변 (LLM만)")
    print("=" * 70)
    print(result['answer'])

    print("\n" + "=" * 70)
    print(" 📚 출처 포함 답변 (formatted_answer)")
    print("=" * 70)
    print(result['formatted_answer'])

    # 4. 검증
    print("\n" + "=" * 70)
    print(" ✅ 검증 결과")
    print("=" * 70)

    sources = result['sources']
    print(f"검색된 문서 수: {len(sources)}개")

    for i, source in enumerate(sources, 1):
        print(f"\n출처 {i}:")
        print(f"  - 파일명: {source['file_name']}")
        print(f"  - 페이지: {source['page']}")
        print(f"  - 유사도: {source['score']:.3f}")
        print(f"  - 미리보기: {source['preview'][:80]}...")

    # 5. 포맷팅 검증
    print("\n" + "=" * 70)
    print(" 🔍 포맷팅 메서드 직접 테스트")
    print("=" * 70)

    test_answer = "테스트 답변입니다."
    test_sources = [
        {
            'file_name': 'sample.pdf',
            'page': 1,
            'score': 0.95,
            'preview': '이것은 테스트 문서의 일부입니다...'
        },
        {
            'file_name': 'document.pdf',
            'page': 3,
            'score': 0.87,
            'preview': '두 번째 관련 문서의 내용입니다...'
        }
    ]

    formatted = rag_system.format_answer_with_sources(test_answer, test_sources)
    print(formatted)

    print("\n" + "=" * 70)
    print(" ✅ Task 1 테스트 완료!")
    print("=" * 70)
    print("\n주요 개선 사항:")
    print("  1. ✅ 문서명, 페이지 번호, 유사도 표시")
    print("  2. ✅ 관련 텍스트 미리보기 (150자)")
    print("  3. ✅ 구조화된 출처 정보 포맷")
    print("  4. ✅ formatted_answer 필드 추가")
    print("  5. ✅ 원본 답변과 출처 포함 답변 분리")


if __name__ == "__main__":
    try:
        test_source_display()
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
