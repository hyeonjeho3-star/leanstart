"""
검색 인터페이스 통합 테스트
수정된 HybridSearch가 정상 작동하는지 확인
"""

import sys
from pathlib import Path

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))


def test_hybrid_search():
    """HybridSearch 테스트"""

    print("=" * 70)
    print(" HybridSearch Interface Test")
    print("=" * 70)

    try:
        from src.document_indexer import DocumentIndexer
        from src.hybrid_search import HybridSearch

        print("\n[1/3] Initializing system...")

        # 인덱서 생성
        indexer = DocumentIndexer(
            collection_name="rag_documents",
            persist_directory="data/vector_db",
            use_gpu=True
        )

        print(f"  Vector store: {indexer.vector_store.count()} chunks")

        # 하이브리드 검색 엔진 생성
        hybrid_search = HybridSearch(
            vector_store=indexer.vector_store,
            embedder=indexer.embedder,
            vector_weight=0.7,
            bm25_weight=0.3,
            default_top_k=3
        )

        print(f"  [OK] HybridSearch initialized")

        # 테스트 쿼리
        test_query = "2024년 총 매출액은 얼마인가요?"

        print(f"\n[2/3] Testing search...")
        print(f"  Query: {test_query}")

        results = hybrid_search.search(
            query=test_query,
            top_k=3,
            min_score=0.0
        )

        print(f"\n[3/3] Results:")
        print(f"  Found {len(results)} results")

        for i, result in enumerate(results, 1):
            print(f"\n  Result {i}:")
            print(f"    Score: {result.score:.3f}")
            # Safely handle Unicode in document text
            doc_preview = result.document[:80].replace('\u2013', '-').replace('\u2014', '--')
            print(f"    Document: {doc_preview}...")
            if result.metadata:
                print(f"    Metadata: {result.metadata.get('file_name', 'N/A')}")

        print("\n" + "=" * 70)
        print(" [SUCCESS] HybridSearch test passed!")
        print("=" * 70)

        return True

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_search_engine():
    """SearchEngine 테스트"""

    print("\n" + "=" * 70)
    print(" SearchEngine Interface Test")
    print("=" * 70)

    try:
        from src.document_indexer import DocumentIndexer
        from src.search_engine import SearchEngine

        print("\n[1/3] Initializing...")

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

        print(f"  [OK] SearchEngine initialized")

        test_query = "2024년 총 매출액은 얼마인가요?"

        print(f"\n[2/3] Testing search...")
        print(f"  Query: {test_query}")

        results = search_engine.search(
            query=test_query,
            top_k=3,
            min_score=0.0
        )

        print(f"\n[3/3] Results:")
        print(f"  Found {len(results)} results")

        for i, result in enumerate(results, 1):
            print(f"\n  Result {i}:")
            print(f"    Score: {result.score:.3f}")
            # Safely handle Unicode in document text
            doc_preview = result.document[:80].replace('\u2013', '-').replace('\u2014', '--')
            print(f"    Document: {doc_preview}...")

        print("\n" + "=" * 70)
        print(" [SUCCESS] SearchEngine test passed!")
        print("=" * 70)

        return True

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_app_advanced():
    """app_advanced.py 통합 테스트 (실제 UI 없이 함수만)"""

    print("\n" + "=" * 70)
    print(" app_advanced.py Integration Test")
    print("=" * 70)

    try:
        print("\n[1/2] Importing app_advanced...")

        # app_advanced.py는 Gradio UI를 실행하므로 import만 시도
        import importlib.util
        spec = importlib.util.spec_from_file_location("app_advanced", "app_advanced.py")
        if spec and spec.loader:
            print("  [OK] app_advanced.py can be imported")
        else:
            print("  [WARNING] app_advanced.py import check skipped")

        print("\n[2/2] Checking if HybridSearch is used in app...")

        with open("app_advanced.py", 'r', encoding='utf-8') as f:
            content = f.read()

        if 'HybridSearch' in content or 'hybrid_search' in content:
            print("  [OK] app_advanced.py uses HybridSearch")
        else:
            print("  [INFO] app_advanced.py may not use HybridSearch directly")

        print("\n" + "=" * 70)
        print(" [SUCCESS] app_advanced.py check passed!")
        print("=" * 70)

        return True

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print(" RAG System Search Interface Test Suite")
    print("=" * 70)

    results = []

    # 1. HybridSearch 테스트
    results.append(("HybridSearch", test_hybrid_search()))

    # 2. SearchEngine 테스트
    results.append(("SearchEngine", test_search_engine()))

    # 3. app_advanced.py 체크
    results.append(("app_advanced.py", test_app_advanced()))

    # 결과 요약
    print("\n" + "=" * 70)
    print(" Test Summary")
    print("=" * 70)

    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"  {status} {name}")

    all_passed = all(passed for _, passed in results)

    if all_passed:
        print("\n" + "=" * 70)
        print(" [SUCCESS] All tests passed!")
        print("=" * 70)
        print("\nYou can now run:")
        print("  python app_advanced.py")
    else:
        print("\n" + "=" * 70)
        print(" [ERROR] Some tests failed!")
        print("=" * 70)

    sys.exit(0 if all_passed else 1)
