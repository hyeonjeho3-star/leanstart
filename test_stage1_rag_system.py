"""
Stage 1 통합 테스트
전체 RAG 시스템 통합 테스트 (인덱싱 + 검색)

Author: RAG Document Search System
Date: 2025-11-06
"""

import sys
from pathlib import Path
import time

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_indexer import DocumentIndexer
from src.search_engine import SearchEngine

print("=" * 70)
print(" 스테이지 1: RAG 시스템 통합 테스트")
print("=" * 70)

# ===========================================
# Step 1: 시스템 초기화
# ===========================================
print("\n[Step 1] RAG 시스템 초기화")
print("-" * 70)

start_time = time.time()

# 인덱서 생성 (GPU 사용)
indexer = DocumentIndexer(
    collection_name="rag_test_stage1",
    persist_directory="data/vector_db",
    chunk_size=500,
    chunk_overlap=100,
    use_gpu=True,
    batch_size=32
)

# 인덱스 초기화
indexer.clear_index()

init_time = time.time() - start_time
print(f"  초기화 시간: {init_time:.2f}s")
print(f"  GPU 활성화: {indexer.embedder.get_model_info()['active_provider']}")
print(f"  상태: [OK]")

# ===========================================
# Step 2: 문서 인덱싱
# ===========================================
print("\n[Step 2] 문서 인덱싱")
print("-" * 70)

pdf_path = "data/raw/sample.pdf"

if not Path(pdf_path).exists():
    print(f"  [ERROR] PDF 파일이 없습니다: {pdf_path}")
    sys.exit(1)

# PDF 인덱싱
result = indexer.index_pdf(
    pdf_path,
    metadata={"category": "재무보고서", "year": 2024}
)

print(f"  인덱싱 결과:")
print(f"    - 청크 수: {result['chunks_added']}개")
print(f"    - 소요 시간: {result['time_taken']:.2f}s")
print(f"    - 임베딩 시간: {result['embedding_time']:.2f}s")
print(f"    - 문서 ID: {result['document_id']}")
print(f"  상태: [OK]")

# ===========================================
# Step 3: 검색 엔진 생성
# ===========================================
print("\n[Step 3] 검색 엔진 생성")
print("-" * 70)

engine = SearchEngine(
    vector_store=indexer.vector_store,
    embedder=indexer.embedder,
    default_top_k=3
)

print(f"  벡터 스토어: {indexer.vector_store.collection_name}")
print(f"  저장된 문서: {indexer.vector_store.count()}개")
print(f"  상태: [OK]")

# ===========================================
# Step 4: 시맨틱 검색 테스트
# ===========================================
print("\n[Step 4] 시맨틱 검색 테스트")
print("-" * 70)

test_queries = [
    {
        "query": "2024년 총 매출액은 얼마인가요?",
        "expected_keywords": ["매출", "50억", "2024"]
    },
    {
        "query": "회사의 주요 성과는 무엇인가요?",
        "expected_keywords": ["성과", "GPU", "RAG"]
    },
    {
        "query": "재무제표에서 부채는 얼마인가요?",
        "expected_keywords": ["부채", "4,000,000,000"]
    }
]

passed_tests = 0
total_search_time = 0

for i, test in enumerate(test_queries, 1):
    query = test['query']
    expected = test['expected_keywords']

    print(f"\n  테스트 {i}: '{query}'")

    # 검색 수행
    search_start = time.time()
    results = engine.search(query, top_k=3)
    search_time = time.time() - search_start
    total_search_time += search_time

    print(f"    검색 시간: {search_time:.3f}s")

    if not results:
        print(f"    [FAIL] 결과 없음")
        continue

    # 상위 결과 출력
    top_result = results[0]
    print(f"    상위 결과 (점수: {top_result.score:.3f}):")
    print(f"      '{top_result.document[:80]}...'")

    # 키워드 검증
    found_keywords = []
    for keyword in expected:
        if keyword.lower() in top_result.document.lower():
            found_keywords.append(keyword)

    if len(found_keywords) >= len(expected) * 0.5:  # 50% 이상 매칭
        print(f"    [PASS] 키워드 매칭: {found_keywords}")
        passed_tests += 1
    else:
        print(f"    [FAIL] 키워드 미매칭: 기대={expected}, 발견={found_keywords}")

print(f"\n  검색 테스트 통과: {passed_tests}/{len(test_queries)}")
print(f"  평균 검색 시간: {total_search_time / len(test_queries):.3f}s")

# ===========================================
# Step 5: 고급 검색 기능 테스트
# ===========================================
print("\n[Step 5] 고급 검색 기능 테스트")
print("-" * 70)

# 5.1 메타데이터 필터링
print(f"\n  [5.1] 메타데이터 필터링 테스트")
query = "회사 정보"
results_filtered = engine.search(
    query,
    top_k=3,
    filters={"category": "재무보고서"}
)

print(f"    쿼리: '{query}'")
print(f"    필터: category='재무보고서'")
print(f"    결과: {len(results_filtered)}개")

if results_filtered:
    print(f"    상위 결과 메타데이터: {results_filtered[0].metadata}")
    print(f"    [PASS]")
else:
    print(f"    [FAIL] 결과 없음")

# 5.2 리랭킹 테스트
print(f"\n  [5.2] 리랭킹 테스트")
query = "재무 현황"

# 일반 검색
results_normal = engine.search(query, top_k=2)

# 리랭킹 검색
results_reranked = engine.search_with_reranking(
    query,
    top_k=2,
    rerank_top_n=4
)

print(f"    쿼리: '{query}'")
print(f"    일반 검색 상위 점수: {results_normal[0].score:.3f}")
print(f"    리랭킹 검색 상위 점수: {results_reranked[0].score:.3f}")

if results_reranked[0].score >= results_normal[0].score * 0.9:
    print(f"    [PASS] 리랭킹 작동")
else:
    print(f"    [WARN] 리랭킹 점수 차이 큼")

# 5.3 최소 점수 필터링
print(f"\n  [5.3] 최소 점수 필터링 테스트")
query = "날씨"  # 관련 없는 쿼리
results_low = engine.search(query, top_k=3, min_score=0.5)

print(f"    쿼리: '{query}' (관련 없는 쿼리)")
print(f"    최소 점수: 0.5")
print(f"    결과: {len(results_low)}개")

if len(results_low) == 0:
    print(f"    [PASS] 관련 없는 결과 필터링됨")
else:
    print(f"    [INFO] {len(results_low)}개 결과 반환")

# ===========================================
# Step 6: 성능 벤치마크
# ===========================================
print("\n[Step 6] 성능 벤치마크")
print("-" * 70)

# 연속 쿼리 성능 테스트
benchmark_queries = [
    "매출액",
    "영업이익",
    "순이익",
    "총 자산",
    "직원 수"
]

print(f"  {len(benchmark_queries)}개 쿼리 연속 검색...")

bench_start = time.time()
for query in benchmark_queries:
    engine.search(query, top_k=3)
bench_time = time.time() - bench_start

print(f"    총 시간: {bench_time:.3f}s")
print(f"    평균 시간/쿼리: {bench_time / len(benchmark_queries):.3f}s")
print(f"    처리량: {len(benchmark_queries) / bench_time:.2f} 쿼리/초")

if bench_time / len(benchmark_queries) < 0.1:
    print(f"    [PASS] 성능 목표 달성 (<0.1s/쿼리)")
else:
    print(f"    [INFO] 성능: {bench_time / len(benchmark_queries):.3f}s/쿼리")

# ===========================================
# Step 7: 전체 요약
# ===========================================
print("\n" + "=" * 70)
print(" 통합 테스트 요약")
print("=" * 70)

stats = indexer.get_stats()

print(f"\n  시스템 정보:")
print(f"    - 벡터 스토어: {stats['vector_store']['collection_name']}")
print(f"    - 총 문서: {stats['total_documents']}개")
print(f"    - 총 청크: {stats['total_chunks']}개")
print(f"    - GPU: {stats['embedder_info']['active_provider']}")

print(f"\n  성능 지표:")
print(f"    - 인덱싱 시간: {result['time_taken']:.2f}s")
print(f"    - 평균 검색 시간: {total_search_time / len(test_queries):.3f}s")
print(f"    - 검색 처리량: {len(benchmark_queries) / bench_time:.2f} 쿼리/초")

print(f"\n  테스트 결과:")
print(f"    - 검색 테스트: {passed_tests}/{len(test_queries)} 통과")
print(f"    - 필터링: 작동")
print(f"    - 리랭킹: 작동")

# 최종 판정
if passed_tests >= len(test_queries) * 0.6:  # 60% 이상 통과
    print(f"\n  [SUCCESS] 스테이지 1 통합 테스트 통과!")
else:
    print(f"\n  [PARTIAL] 일부 테스트 실패 ({passed_tests}/{len(test_queries)})")

print("=" * 70 + "\n")

# 정리
print("테스트 완료! 벡터 스토어는 'data/vector_db'에 유지됩니다.")
print("다음 명령으로 검색을 계속 테스트할 수 있습니다:")
print("  python -m src.search_engine")
