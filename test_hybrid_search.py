"""
Task 2 테스트: 하이브리드 검색 성능 비교
"""

import sys
import time
from pathlib import Path

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_indexer import DocumentIndexer
from src.search_engine import SearchEngine
from src.hybrid_search import HybridSearch


def test_hybrid_search():
    """하이브리드 검색 vs 벡터 검색 성능 비교"""

    print("=" * 70)
    print(" Task 2 테스트: 하이브리드 검색")
    print("=" * 70)

    # 1. 시스템 초기화
    print("\n[1/4] 시스템 초기화 중...")

    indexer = DocumentIndexer(
        collection_name="rag_documents",
        persist_directory="data/vector_db",
        use_gpu=True
    )

    # 벡터 검색 엔진
    vector_search = SearchEngine(
        vector_store=indexer.vector_store,
        embedder=indexer.embedder,
        default_top_k=5
    )

    # 하이브리드 검색 엔진
    hybrid_search = HybridSearch(
        vector_store=indexer.vector_store,
        embedder=indexer.embedder,
        vector_weight=0.7,
        bm25_weight=0.3,
        default_top_k=5
    )

    print(f"✅ 시스템 초기화 완료")
    print(f"   저장된 청크: {indexer.vector_store.count()}개")

    # 2. 통계
    print("\n[2/4] 하이브리드 검색 통계")
    stats = hybrid_search.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")

    # 3. 테스트 쿼리
    print("\n[3/4] 테스트 쿼리 실행")

    test_cases = [
        {
            "query": "2024년 총 매출액은 얼마인가요?",
            "type": "정확한 키워드 (BM25 유리)"
        },
        {
            "query": "회사의 재무 현황을 요약해주세요",
            "type": "의미 기반 질문 (벡터 유리)"
        },
        {
            "query": "영업이익 증가율",
            "type": "키워드 중심 (BM25 유리)"
        },
        {
            "query": "주요 성과는 무엇인가요?",
            "type": "의미 기반 (벡터 유리)"
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        query = test_case["query"]
        query_type = test_case["type"]

        print(f"\n{'='*70}")
        print(f"[쿼리 {i}] {query}")
        print(f"유형: {query_type}")
        print('='*70)

        # 벡터 검색
        print("\n🔍 벡터 검색만:")
        start = time.time()
        vector_results = vector_search.search(query, top_k=3, min_score=0.0)
        vector_time = time.time() - start

        for j, result in enumerate(vector_results, 1):
            print(f"  {j}. (점수: {result.score:.3f}) {result.document[:80]}...")

        print(f"  ⏱️ 소요 시간: {vector_time:.3f}초")

        # 하이브리드 검색
        print("\n🔍 하이브리드 검색 (BM25 + 벡터):")
        start = time.time()
        hybrid_results = hybrid_search.search(query, top_k=3, min_score=0.0)
        hybrid_time = time.time() - start

        for j, result in enumerate(hybrid_results, 1):
            # 하이브리드 검색 결과는 score만 표시 (내부적으로 bm25_score, vector_score 계산됨)
            print(f"  {j}. (점수: {result.score:.3f}) {result.document[:80]}...")

        print(f"  ⏱️ 소요 시간: {hybrid_time:.3f}초")

        # 비교
        print(f"\n📊 비교:")
        print(f"  - 응답 시간 차이: {abs(hybrid_time - vector_time):.3f}초")
        print(f"  - 벡터 검색: {vector_time:.3f}초")
        print(f"  - 하이브리드 검색: {hybrid_time:.3f}초")

        # 상위 결과 일치 여부
        top_vector_doc = vector_results[0].document if vector_results else ""
        top_hybrid_doc = hybrid_results[0].document if hybrid_results else ""

        if top_vector_doc == top_hybrid_doc:
            print(f"  - 상위 결과 일치: ✅")
        else:
            print(f"  - 상위 결과 불일치: ⚠️ (순서 차이 발생)")

    # 4. 성능 요약
    print("\n" + "=" * 70)
    print(" [4/4] 성능 요약")
    print("=" * 70)

    print("\n✅ 하이브리드 검색 장점:")
    print("  1. 정확한 키워드 매칭 (날짜, 숫자, 고유명사)")
    print("  2. 의미 기반 검색도 유지 (벡터 검색 70% 가중치)")
    print("  3. 더 균형 잡힌 검색 결과")

    print("\n⚠️ 주의사항:")
    print("  1. BM25는 문서 추가 시 재인덱싱 필요 (rebuild_index())")
    print("  2. 토크나이징 방법에 따라 성능 차이 (현재: 공백 기반)")
    print("  3. 하이브리드 검색이 약간 느림 (BM25 점수 계산 추가)")

    print("\n💡 최적화 팁:")
    print("  1. 한국어: 형태소 분석기 사용 고려 (konlpy, mecab)")
    print("  2. 가중치 조정: vector_weight, bm25_weight 튜닝")
    print("  3. 캐싱: 자주 사용하는 쿼리는 결과 캐싱")

    print("\n" + "=" * 70)
    print(" ✅ Task 2 테스트 완료!")
    print("=" * 70)


if __name__ == "__main__":
    try:
        test_hybrid_search()
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
