"""
Task 4 테스트: 캐싱 시스템 성능 비교
"""

import sys
import time
from pathlib import Path

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_indexer import DocumentIndexer
from src.search_engine import SearchEngine
from src.llm_client import LLMClient
from src.rag_system import RAGSystem
from src.cache_manager import CacheManager


def test_cache_performance():
    """캐싱 성능 테스트"""

    print("=" * 70)
    print(" Task 4 테스트: 캐싱 시스템 성능")
    print("=" * 70)

    # 1. 시스템 초기화
    print("\n[1/4] 시스템 초기화 중...")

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

    # 캐시 매니저
    cache = CacheManager(max_size=100, ttl=3600)

    print(f"✅ 시스템 초기화 완료")

    # 2. 캐싱 없이 테스트
    print("\n[2/4] 캐싱 없이 쿼리 실행")
    print("-" * 70)

    test_query = "2024년 총 매출액은 얼마인가요?"

    # 첫 번째 실행
    start = time.time()
    result1 = rag_system.query(test_query, use_history=False, stream=False)
    time1 = time.time() - start

    # 두 번째 실행 (동일 쿼리)
    start = time.time()
    result2 = rag_system.query(test_query, use_history=False, stream=False)
    time2 = time.time() - start

    print(f"1차 실행: {time1:.3f}초")
    print(f"2차 실행: {time2:.3f}초 (캐싱 없음)")
    print(f"평균: {(time1 + time2) / 2:.3f}초")

    # 3. 캐싱 사용 테스트
    print("\n[3/4] 캐싱 사용 쿼리 실행")
    print("-" * 70)

    # 캐시에 저장
    cache.set(test_query, result1)

    # 캐시에서 조회 (10회)
    cache_times = []
    for i in range(10):
        start = time.time()
        cached_result = cache.get(test_query)
        cache_time = time.time() - start
        cache_times.append(cache_time)

    avg_cache_time = sum(cache_times) / len(cache_times)

    print(f"캐시 조회 (10회):")
    print(f"  평균: {avg_cache_time * 1000:.3f}ms ({avg_cache_time:.6f}초)")
    print(f"  최소: {min(cache_times) * 1000:.3f}ms")
    print(f"  최대: {max(cache_times) * 1000:.3f}ms")

    # 속도 향상 계산
    speedup = time1 / avg_cache_time if avg_cache_time > 0 else 0
    print(f"\n⚡ 속도 향상: {speedup:.0f}배 빠름")
    print(f"   캐싱 없음: {time1:.3f}초")
    print(f"   캐싱 사용: {avg_cache_time * 1000:.3f}ms")

    # 4. 실전 시나리오 테스트
    print("\n[4/4] 실전 시나리오: 반복 쿼리 처리")
    print("-" * 70)

    # 5개 질문을 각각 3번씩 실행 (총 15회)
    queries = [
        "2024년 총 매출액은 얼마인가요?",
        "영업이익이 전년 대비 얼마나 증가했나요?",
        "회사의 주요 성과를 알려주세요",
        "재무제표를 요약해주세요",
        "순이익은 얼마인가요?"
    ]

    cache.clear()
    cache.reset_stats()

    print(f"질문 {len(queries)}개를 각각 3번씩 실행 (총 {len(queries) * 3}회)")
    print()

    total_time_no_cache = 0
    total_time_with_cache = 0

    for i, query in enumerate(queries, 1):
        print(f"[{i}/{len(queries)}] {query[:50]}...")

        # 1차: 캐시 미스 (RAG 실행)
        cached_result = cache.get(query)
        if cached_result is None:
            start = time.time()
            result = rag_system.query(query, use_history=False, stream=False)
            query_time = time.time() - start
            cache.set(query, result)

            total_time_no_cache += query_time
            total_time_with_cache += query_time

            print(f"  1차: {query_time:.3f}s (MISS, RAG 실행)")
        else:
            print(f"  1차: CACHE HIT (이미 캐시됨)")

        # 2차, 3차: 캐시 히트
        for j in range(2, 4):
            start = time.time()
            cached_result = cache.get(query)
            cache_time = time.time() - start

            # 캐시 없다면 다시 실행
            if cached_result is None:
                start = time.time()
                result = rag_system.query(query, use_history=False, stream=False)
                query_time = time.time() - start
                cache.set(query, result)
                total_time_no_cache += query_time
                total_time_with_cache += query_time
            else:
                # 캐시 없을 때 걸렸을 시간 (평균 2초로 가정)
                estimated_time = 2.0
                total_time_no_cache += estimated_time
                total_time_with_cache += cache_time

            status = "HIT" if cached_result else "MISS"
            print(f"  {j}차: {cache_time * 1000:.1f}ms ({status})")

    # 통계
    stats = cache.get_stats()

    print("\n" + "=" * 70)
    print(" 📊 캐싱 성능 요약")
    print("=" * 70)

    print(f"\n전체 요청: {stats['total_requests']}회")
    print(f"  캐시 히트: {stats['hits']}회 ({stats['hit_rate']:.1%})")
    print(f"  캐시 미스: {stats['misses']}회")
    print(f"  만료됨: {stats['expired']}회")
    print(f"  제거됨: {stats['evictions']}회")

    print(f"\n총 소요 시간:")
    print(f"  캐싱 없음 (예상): {total_time_no_cache:.2f}초")
    print(f"  캐싱 사용: {total_time_with_cache:.2f}초")

    time_saved = total_time_no_cache - total_time_with_cache
    if total_time_no_cache > 0:
        percent_saved = (time_saved / total_time_no_cache) * 100
        print(f"\n⚡ 절약된 시간: {time_saved:.2f}초 ({percent_saved:.1f}%)")

    print("\n" + "=" * 70)
    print(" ✅ Task 4 테스트 완료!")
    print("=" * 70)

    print("\n💡 캐싱 활용 팁:")
    print("  1. FAQ (자주 묻는 질문)에 매우 효과적")
    print("  2. 동일 사용자의 반복 질문 처리")
    print("  3. TTL을 조정하여 문서 업데이트 반영 시간 조절")
    print("  4. max_size를 늘려 더 많은 쿼리 캐싱")

    print("\n⚠️ 주의사항:")
    print("  1. 문서가 업데이트되면 관련 캐시 삭제 필요")
    print("  2. 사용자별로 다른 답변이 필요하면 캐시 키에 user_id 추가")
    print("  3. 메모리 사용량 모니터링 (큰 결과 객체 캐싱 시)")


if __name__ == "__main__":
    try:
        test_cache_performance()
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
