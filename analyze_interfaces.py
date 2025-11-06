"""
검색 인터페이스 분석 스크립트
모든 검색 메서드의 시그니처를 분석하여 불일치를 파악
"""

import sys
from pathlib import Path
import inspect

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))


def analyze_search_interfaces():
    """모든 검색 메서드의 시그니처 분석"""

    print("=" * 70)
    print(" 검색 인터페이스 분석")
    print("=" * 70)

    # VectorStore.search 시그니처
    print("\n[1] VectorStore.search")
    print("-" * 70)
    try:
        from src.vector_store import VectorStore

        sig = inspect.signature(VectorStore.search)
        print(f"시그니처: {sig}")

        # 파라미터 상세
        print("\n파라미터:")
        for name, param in sig.parameters.items():
            if name != 'self':
                annotation = param.annotation if param.annotation != inspect.Parameter.empty else "Any"
                default = param.default if param.default != inspect.Parameter.empty else "필수"
                print(f"  - {name}: {annotation} = {default}")

        print("\n[OK] VectorStore.search() accepts query_embedding (embedding vector)")

    except Exception as e:
        print(f"[ERROR] {e}")

    # SearchEngine.search 시그니처
    print("\n[2] SearchEngine.search")
    print("-" * 70)
    try:
        from src.search_engine import SearchEngine

        sig = inspect.signature(SearchEngine.search)
        print(f"시그니처: {sig}")

        print("\n파라미터:")
        for name, param in sig.parameters.items():
            if name != 'self':
                annotation = param.annotation if param.annotation != inspect.Parameter.empty else "Any"
                default = param.default if param.default != inspect.Parameter.empty else "필수"
                print(f"  - {name}: {annotation} = {default}")

        print("\n[OK] SearchEngine.search() accepts query (text) and embeds internally")

    except Exception as e:
        print(f"[ERROR] {e}")

    # HybridSearch.search 시그니처
    print("\n[3] HybridSearch.search")
    print("-" * 70)
    try:
        from src.hybrid_search import HybridSearch

        sig = inspect.signature(HybridSearch.search)
        print(f"시그니처: {sig}")

        print("\n파라미터:")
        for name, param in sig.parameters.items():
            if name != 'self':
                annotation = param.annotation if param.annotation != inspect.Parameter.empty else "Any"
                default = param.default if param.default != inspect.Parameter.empty else "필수"
                print(f"  - {name}: {annotation} = {default}")

        print("\n[WARNING] Need to check how HybridSearch.search() calls VectorStore.search()")

    except Exception as e:
        print(f"[ERROR] {e}")

    # 불일치 항목 분석
    print("\n" + "=" * 70)
    print(" Problem Analysis and Solutions")
    print("=" * 70)

    print("\n[PROBLEM] Current Issues:")
    print("  - VectorStore.search() requires query_embedding (vector)")
    print("  - HybridSearch.search() accepts query (text)")
    print("  - Parameter mismatch when HybridSearch calls VectorStore.search()")

    print("\n[SOLUTION] Resolution Options:")
    print("  1. Add new method to VectorStore: search_by_text(query_text, embedder)")
    print("     - Accepts text, embeds it, then calls existing search()")
    print("  2. HybridSearch generates embedding directly then calls VectorStore.search()")
    print("     - Currently using this approach but parameter names mismatch")
    print("  3. Introduce unified interface (Recommended)")
    print("     - Define BaseSearcher abstract class")
    print("     - All search classes implement same signature")

    print("\n[RECOMMENDATION]:")
    print("  - Keep VectorStore.search() as low-level API (embedding vector)")
    print("  - SearchEngine, HybridSearch as high-level API (text query)")
    print("  - HybridSearch generates embedding and calls VectorStore.search()")

    print("\n" + "=" * 70)


def check_hybrid_search_code():
    """HybridSearch의 실제 호출 코드 확인"""

    print("\n" + "=" * 70)
    print(" HybridSearch 코드 분석")
    print("=" * 70)

    try:
        # hybrid_search.py 파일 읽기
        hybrid_file = Path("src/hybrid_search.py")

        if not hybrid_file.exists():
            print("[ERROR] hybrid_search.py file not found")
            return

        with open(hybrid_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # VectorStore.search 호출 찾기
        print("\nVectorStore.search() 호출 위치:")
        for i, line in enumerate(lines, 1):
            if 'vector_store.search(' in line.lower() or 'self.vector_store.search(' in line.lower():
                print(f"\n라인 {i}: {line.strip()}")
                # 앞뒤 3줄씩 출력
                for j in range(max(0, i-3), min(len(lines), i+3)):
                    prefix = ">>> " if j == i-1 else "    "
                    print(f"{prefix}{j+1}: {lines[j].rstrip()}")

    except Exception as e:
        print(f"[ERROR] {e}")


if __name__ == "__main__":
    try:
        analyze_search_interfaces()
        check_hybrid_search_code()

        print("\n" + "=" * 70)
        print(" [SUCCESS] Analysis Complete!")
        print("=" * 70)

    except Exception as e:
        print(f"\n[ERROR] Analysis failed: {e}")
        import traceback
        traceback.print_exc()
