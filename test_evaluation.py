"""
Task 3: RAG 시스템 평가 데이터셋 및 측정 시스템

성능 지표:
1. Precision@K: 검색 정확도
2. Response Time: 응답 시간
3. Answer Correctness: 답변 정확성 (키워드 매칭)
"""

import sys
import time
import json
from pathlib import Path
from typing import List, Dict
from datetime import datetime

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_indexer import DocumentIndexer
from src.search_engine import SearchEngine
from src.llm_client import LLMClient
from src.rag_system import RAGSystem


# 평가 데이터셋 (20개 Q&A 쌍)
TEST_CASES = [
    {
        "id": 1,
        "question": "2024년 총 매출액은 얼마인가요?",
        "expected_keywords": ["매출", "2024", "억", "원"],
        "relevant_chunks": None,  # 실제 실행 시 자동으로 찾음
        "category": "재무정보"
    },
    {
        "id": 2,
        "question": "영업이익이 전년 대비 얼마나 증가했나요?",
        "expected_keywords": ["영업이익", "증가", "전년", "%"],
        "relevant_chunks": None,
        "category": "재무정보"
    },
    {
        "id": 3,
        "question": "회사의 주요 성과를 알려주세요",
        "expected_keywords": ["성과", "달성"],
        "relevant_chunks": None,
        "category": "일반"
    },
    {
        "id": 4,
        "question": "순이익은 얼마인가요?",
        "expected_keywords": ["순이익", "억", "원"],
        "relevant_chunks": None,
        "category": "재무정보"
    },
    {
        "id": 5,
        "question": "재무제표를 요약해주세요",
        "expected_keywords": ["재무", "매출", "이익"],
        "relevant_chunks": None,
        "category": "일반"
    },
    {
        "id": 6,
        "question": "2024년도 실적은 어떤가요?",
        "expected_keywords": ["2024", "실적"],
        "relevant_chunks": None,
        "category": "일반"
    },
    {
        "id": 7,
        "question": "고객사는 몇 개인가요?",
        "expected_keywords": ["고객", "개"],
        "relevant_chunks": None,
        "category": "비즈니스"
    },
    {
        "id": 8,
        "question": "주요 사업 분야는 무엇인가요?",
        "expected_keywords": ["사업", "분야"],
        "relevant_chunks": None,
        "category": "비즈니스"
    },
    {
        "id": 9,
        "question": "기술 개발 현황을 알려주세요",
        "expected_keywords": ["기술", "개발"],
        "relevant_chunks": None,
        "category": "기술"
    },
    {
        "id": 10,
        "question": "전년 대비 성장률은 얼마인가요?",
        "expected_keywords": ["성장률", "전년", "%"],
        "relevant_chunks": None,
        "category": "재무정보"
    },
    {
        "id": 11,
        "question": "비용 절감 효과는 어느 정도인가요?",
        "expected_keywords": ["비용", "절감"],
        "relevant_chunks": None,
        "category": "재무정보"
    },
    {
        "id": 12,
        "question": "시장 점유율은 어떻게 되나요?",
        "expected_keywords": ["시장", "점유율"],
        "relevant_chunks": None,
        "category": "비즈니스"
    },
    {
        "id": 13,
        "question": "연구개발비는 얼마나 투자했나요?",
        "expected_keywords": ["연구개발", "투자", "억"],
        "relevant_chunks": None,
        "category": "재무정보"
    },
    {
        "id": 14,
        "question": "직원 수는 몇 명인가요?",
        "expected_keywords": ["직원", "명"],
        "relevant_chunks": None,
        "category": "조직"
    },
    {
        "id": 15,
        "question": "향후 계획은 무엇인가요?",
        "expected_keywords": ["계획", "향후"],
        "relevant_chunks": None,
        "category": "전략"
    },
    {
        "id": 16,
        "question": "리스크 요인은 무엇인가요?",
        "expected_keywords": ["리스크", "위험"],
        "relevant_chunks": None,
        "category": "리스크"
    },
    {
        "id": 17,
        "question": "파트너사는 어디인가요?",
        "expected_keywords": ["파트너"],
        "relevant_chunks": None,
        "category": "비즈니스"
    },
    {
        "id": 18,
        "question": "제품 포트폴리오를 알려주세요",
        "expected_keywords": ["제품", "포트폴리오"],
        "relevant_chunks": None,
        "category": "비즈니스"
    },
    {
        "id": 19,
        "question": "경쟁 우위는 무엇인가요?",
        "expected_keywords": ["경쟁", "우위"],
        "relevant_chunks": None,
        "category": "전략"
    },
    {
        "id": 20,
        "question": "투자 유치 현황은 어떤가요?",
        "expected_keywords": ["투자", "유치"],
        "relevant_chunks": None,
        "category": "재무정보"
    }
]


def calculate_precision_at_k(retrieved_chunks: List[str], relevant_chunks: List[str], k: int = 3) -> float:
    """
    Precision@K 계산

    Args:
        retrieved_chunks: 검색된 청크 ID 리스트
        relevant_chunks: 관련 청크 ID 리스트
        k: 상위 K개

    Returns:
        float: Precision@K 점수 (0-1)
    """
    if not relevant_chunks or not retrieved_chunks:
        return 0.0

    # 상위 K개만 고려
    top_k_retrieved = retrieved_chunks[:k]

    # 관련 청크 중 검색된 것의 개수
    relevant_found = sum(1 for chunk_id in top_k_retrieved if chunk_id in relevant_chunks)

    # Precision@K = (관련 문서 개수) / K
    precision = relevant_found / min(k, len(relevant_chunks))

    return precision


def check_answer_correctness(answer: str, expected_keywords: List[str]) -> float:
    """
    답변 정확성 체크 (키워드 매칭)

    Args:
        answer: LLM 답변
        expected_keywords: 기대되는 키워드 리스트

    Returns:
        float: 키워드 매칭 비율 (0-1)
    """
    if not expected_keywords:
        return 1.0

    answer_lower = answer.lower()

    matched = sum(1 for keyword in expected_keywords if keyword.lower() in answer_lower)

    return matched / len(expected_keywords)


def evaluate_system(rag_system: RAGSystem, test_cases: List[Dict], search_engine: SearchEngine = None) -> List[Dict]:
    """
    RAG 시스템 평가

    Args:
        rag_system: RAG 시스템
        test_cases: 테스트 케이스 리스트
        search_engine: 검색 엔진 (Precision@K 계산용)

    Returns:
        List[Dict]: 평가 결과 리스트
    """
    results = []

    print(f"\n평가 시작: {len(test_cases)}개 테스트 케이스")
    print("=" * 70)

    for i, case in enumerate(test_cases, 1):
        print(f"\n[{i}/{len(test_cases)}] {case['question']}")

        # 응답 시간 측정
        start_time = time.time()

        try:
            # RAG 쿼리 실행
            response = rag_system.query(case['question'], use_history=False, stream=False)

            elapsed = time.time() - start_time

            # 검색 결과
            search_results = response.get('search_results', [])
            retrieved_chunk_ids = [result.chunk_id for result in search_results]

            # Precision@3 계산 (관련 청크가 있는 경우)
            precision_at_3 = 0.0
            if case.get('relevant_chunks') and search_engine:
                precision_at_3 = calculate_precision_at_k(
                    retrieved_chunk_ids,
                    case['relevant_chunks'],
                    k=3
                )

            # 답변 정확성 (키워드 매칭)
            answer = response.get('answer', '')
            keyword_score = check_answer_correctness(answer, case.get('expected_keywords', []))

            # 검색 성공 여부 (최소 1개 이상 검색됨)
            search_success = len(search_results) > 0

            result = {
                "test_id": case['id'],
                "question": case['question'],
                "category": case['category'],
                "answer": answer[:200] + "..." if len(answer) > 200 else answer,  # 답변 일부만 저장
                "response_time": round(elapsed, 3),
                "search_success": search_success,
                "num_retrieved": len(search_results),
                "precision_at_3": round(precision_at_3, 3),
                "keyword_match_score": round(keyword_score, 3),
                "status": "success"
            }

            print(f"  ✅ 성공 | 시간: {elapsed:.2f}s | 검색: {len(search_results)}개 | 키워드: {keyword_score:.1%}")

        except Exception as e:
            elapsed = time.time() - start_time

            result = {
                "test_id": case['id'],
                "question": case['question'],
                "category": case['category'],
                "answer": "",
                "response_time": round(elapsed, 3),
                "search_success": False,
                "num_retrieved": 0,
                "precision_at_3": 0.0,
                "keyword_match_score": 0.0,
                "status": "error",
                "error": str(e)
            }

            print(f"  ❌ 실패 | 오류: {str(e)[:50]}")

        results.append(result)

    return results


def calculate_summary_stats(results: List[Dict]) -> Dict:
    """
    평가 결과 요약 통계 계산

    Args:
        results: 평가 결과 리스트

    Returns:
        Dict: 요약 통계
    """
    total = len(results)
    success_count = sum(1 for r in results if r['status'] == 'success')

    # 성공한 케이스만 대상
    success_results = [r for r in results if r['status'] == 'success']

    if not success_results:
        return {
            "total_tests": total,
            "success_count": 0,
            "success_rate": 0.0,
            "avg_response_time": 0.0,
            "avg_keyword_match": 0.0,
            "avg_num_retrieved": 0.0
        }

    avg_response_time = sum(r['response_time'] for r in success_results) / len(success_results)
    avg_keyword_match = sum(r['keyword_match_score'] for r in success_results) / len(success_results)
    avg_num_retrieved = sum(r['num_retrieved'] for r in success_results) / len(success_results)

    # 카테고리별 통계
    categories = {}
    for r in success_results:
        cat = r['category']
        if cat not in categories:
            categories[cat] = {
                'count': 0,
                'avg_response_time': 0.0,
                'avg_keyword_match': 0.0
            }

        categories[cat]['count'] += 1

    for cat in categories:
        cat_results = [r for r in success_results if r['category'] == cat]
        categories[cat]['avg_response_time'] = sum(r['response_time'] for r in cat_results) / len(cat_results)
        categories[cat]['avg_keyword_match'] = sum(r['keyword_match_score'] for r in cat_results) / len(cat_results)

    return {
        "total_tests": total,
        "success_count": success_count,
        "success_rate": round(success_count / total, 3),
        "avg_response_time": round(avg_response_time, 3),
        "avg_keyword_match": round(avg_keyword_match, 3),
        "avg_num_retrieved": round(avg_num_retrieved, 2),
        "categories": categories
    }


def save_results(results: List[Dict], summary: Dict, output_file: str = "evaluation_results.json"):
    """
    평가 결과를 JSON 파일로 저장

    Args:
        results: 평가 결과 리스트
        summary: 요약 통계
        output_file: 출력 파일명
    """
    output = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "total_tests": len(results),
            "model": "qwen2.5:7b",
            "embedding_model": "ko-sroberta (ONNX)"
        },
        "summary": summary,
        "detailed_results": results
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n💾 결과 저장: {output_file}")


def main():
    """메인 함수"""

    print("=" * 70)
    print(" Task 3: RAG 시스템 평가")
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

    print(f"✅ 시스템 초기화 완료")
    print(f"   저장된 청크: {indexer.vector_store.count()}개")

    # 2. 평가 실행
    print(f"\n[2/4] 평가 실행 중... ({len(TEST_CASES)}개 테스트)")

    results = evaluate_system(rag_system, TEST_CASES, search_engine)

    # 3. 요약 통계
    print("\n[3/4] 요약 통계 계산 중...")

    summary = calculate_summary_stats(results)

    print("\n" + "=" * 70)
    print(" 📊 평가 결과 요약")
    print("=" * 70)
    print(f"전체 테스트: {summary['total_tests']}개")
    print(f"성공: {summary['success_count']}개 ({summary['success_rate']:.1%})")
    print(f"평균 응답 시간: {summary['avg_response_time']:.3f}초")
    print(f"평균 키워드 매칭: {summary['avg_keyword_match']:.1%}")
    print(f"평균 검색 결과 수: {summary['avg_num_retrieved']:.1f}개")

    # 카테고리별 통계
    print("\n📂 카테고리별 통계:")
    for cat, stats in summary['categories'].items():
        print(f"  {cat}: {stats['count']}개 | "
              f"응답 시간: {stats['avg_response_time']:.2f}s | "
              f"키워드: {stats['avg_keyword_match']:.1%}")

    # 4. 결과 저장
    print("\n[4/4] 결과 저장 중...")

    save_results(results, summary, "evaluation_results.json")

    print("\n" + "=" * 70)
    print(" ✅ Task 3 평가 완료!")
    print("=" * 70)

    print("\n📈 개선 제안:")
    if summary['avg_keyword_match'] < 0.5:
        print("  ⚠️ 키워드 매칭 낮음 → LLM 프롬프트 개선 필요")
    if summary['avg_response_time'] > 3.0:
        print("  ⚠️ 응답 시간 느림 → 캐싱 또는 최적화 필요")
    if summary['avg_num_retrieved'] < 2.0:
        print("  ⚠️ 검색 결과 적음 → min_score 조정 또는 문서 추가 필요")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 평가 실패: {e}")
        import traceback
        traceback.print_exc()
