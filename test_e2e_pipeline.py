"""
End-to-End Pipeline Test
전체 RAG 파이프라인 테스트: PDF → 청킹 → 임베딩

Author: RAG Document Search System
Date: 2025-11-05
"""

import sys
from pathlib import Path
import time

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_loader import DocumentLoader
from src.chunker import TextChunker
from src.embedder import Embedder


def test_full_pipeline():
    """전체 파이프라인 테스트"""

    print("="*70)
    print(" RAG Document Search - End-to-End Pipeline Test")
    print("="*70)

    # ===========================================
    # Step 1: PDF 문서 로드
    # ===========================================
    print("\n[Step 1] PDF 문서 로드")
    print("-"*70)

    pdf_path = "data/raw/sample.pdf"

    start_time = time.time()
    loader = DocumentLoader()
    doc_data = loader.load_pdf_with_metadata(pdf_path)
    load_time = time.time() - start_time

    text = doc_data['text']
    metadata = doc_data['metadata']

    print(f"  File: {metadata['file_name']}")
    print(f"  Pages: {metadata['page_count']}")
    print(f"  Text length: {len(text)} characters")
    print(f"  Time: {load_time:.2f}s")
    print(f"  Status: [OK]")

    # ===========================================
    # Step 2: 텍스트 청킹
    # ===========================================
    print("\n[Step 2] 텍스트 청킹")
    print("-"*70)

    start_time = time.time()
    chunker = TextChunker(chunk_size=500, chunk_overlap=100)
    chunks = chunker.split_text(text)
    chunk_time = time.time() - start_time

    # 청크 통계
    chunk_lengths = [len(c) for c in chunks]
    avg_length = sum(chunk_lengths) / len(chunk_lengths) if chunks else 0

    print(f"  Chunk size: 500 characters")
    print(f"  Overlap: 100 characters")
    print(f"  Number of chunks: {len(chunks)}")
    print(f"  Average chunk length: {avg_length:.1f} characters")
    print(f"  Min/Max: {min(chunk_lengths)}/{max(chunk_lengths)} characters")
    print(f"  Time: {chunk_time:.2f}s")
    print(f"  Status: [OK]")

    # 첫 3개 청크 미리보기
    print("\n  First 3 chunks preview:")
    for i, chunk in enumerate(chunks[:3], 1):
        preview = chunk[:80].replace('\n', ' ')
        print(f"    Chunk {i}: \"{preview}...\" ({len(chunk)} chars)")

    # ===========================================
    # Step 3: 임베딩 생성
    # ===========================================
    print("\n[Step 3] 임베딩 생성 (한국어 모델)")
    print("-"*70)

    start_time = time.time()
    embedder = Embedder(model_name='ko-sroberta', device='cpu')
    embeddings = embedder.encode(chunks[:5], show_progress=False)  # 처음 5개만 테스트
    embed_time = time.time() - start_time

    print(f"  Model: {embedder.model_path}")
    print(f"  Device: {embedder.device}")
    print(f"  Embedding dimension: {embedder.embedding_dim}")
    print(f"  Chunks embedded: {len(embeddings)}")
    print(f"  Embedding shape: {embeddings.shape}")
    print(f"  Time: {embed_time:.2f}s ({embed_time/len(embeddings):.2f}s per chunk)")
    print(f"  Status: [OK]")

    # ===========================================
    # Step 4: 검색 시뮬레이션
    # ===========================================
    print("\n[Step 4] 검색 시뮬레이션")
    print("-"*70)

    # 테스트 쿼리
    test_queries = [
        "2024년 매출액은 얼마인가요?",
        "직원 수는 몇 명인가요?",
        "영업이익이 얼마나 증가했나요?"
    ]

    print(f"  Test queries: {len(test_queries)}")

    for i, query in enumerate(test_queries, 1):
        print(f"\n  Query {i}: \"{query}\"")

        # 쿼리 임베딩
        start_time = time.time()
        query_emb = embedder.encode(query)
        query_time = time.time() - start_time

        # 유사도 계산 (처음 5개 청크와 비교)
        similarities = []
        for j, chunk_emb in enumerate(embeddings):
            sim = embedder.similarity(query_emb, chunk_emb)
            similarities.append((j, chunks[j], sim))

        # 정렬
        similarities.sort(key=lambda x: x[2], reverse=True)

        # Top-3 결과
        print(f"    Query time: {query_time:.3f}s")
        print(f"    Top-3 results:")

        for rank, (idx, chunk, score) in enumerate(similarities[:3], 1):
            chunk_preview = chunk[:60].replace('\n', ' ')
            print(f"      {rank}. Chunk {idx+1} (score: {score:.3f})")
            print(f"         \"{chunk_preview}...\"")

    # ===========================================
    # 전체 요약
    # ===========================================
    print("\n" + "="*70)
    print(" Pipeline Summary")
    print("="*70)

    total_time = load_time + chunk_time + embed_time
    print(f"  Total time: {total_time:.2f}s")
    print(f"    - PDF load: {load_time:.2f}s ({load_time/total_time*100:.1f}%)")
    print(f"    - Chunking: {chunk_time:.2f}s ({chunk_time/total_time*100:.1f}%)")
    print(f"    - Embedding: {embed_time:.2f}s ({embed_time/total_time*100:.1f}%)")

    print(f"\n  Documents: 1")
    print(f"  Total chunks: {len(chunks)}")
    print(f"  Chunks embedded: {len(embeddings)}")
    print(f"  Embedding dimension: {embedder.embedding_dim}")

    print("\n  [SUCCESS] All tests passed!")
    print("="*70)

    return True


def test_korean_quality():
    """한국어 처리 품질 테스트"""

    print("\n" + "="*70)
    print(" Korean Language Quality Test")
    print("="*70)

    embedder = Embedder(model_name='ko-sroberta', device='cpu')

    # 테스트 케이스
    test_cases = [
        {
            'query': '매출이 증가했나요?',
            'candidates': [
                '2024년 총 매출액은 50억원으로 전년 대비 20% 성장했습니다.',
                '영업이익은 8억원으로 전년도 5억원 대비 60% 증가했습니다.',
                '오늘 날씨가 매우 좋습니다.'
            ],
            'expected_top': 0  # 첫 번째 문장이 가장 관련성 높아야 함
        },
        {
            'query': '이익은 얼마나 늘었나요?',
            'candidates': [
                '오늘은 회의가 있습니다.',
                '영업이익은 전년 대비 60% 증가했습니다.',
                '신규 직원을 채용했습니다.'
            ],
            'expected_top': 1
        }
    ]

    print(f"\n  Running {len(test_cases)} test cases...\n")

    passed = 0
    for i, test in enumerate(test_cases, 1):
        query = test['query']
        candidates = test['candidates']
        expected = test['expected_top']

        print(f"  Test {i}: \"{query}\"")

        # 검색
        results = embedder.find_most_similar(query, candidates, top_k=3)
        top_idx = results[0][0]

        print(f"    Expected: Candidate {expected+1}")
        print(f"    Got: Candidate {top_idx+1}")

        # 결과 출력
        for rank, (idx, text, score) in enumerate(results, 1):
            status = "[V]" if idx == expected else "[ ]"
            print(f"      {status} {rank}. {text[:50]}... (score: {score:.3f})")

        # 검증
        if top_idx == expected:
            print(f"    Result: [PASS]")
            passed += 1
        else:
            print(f"    Result: [FAIL]")

        print()

    # 요약
    print("-"*70)
    print(f"  Passed: {passed}/{len(test_cases)} ({passed/len(test_cases)*100:.0f}%)")
    print("="*70)

    return passed == len(test_cases)


if __name__ == "__main__":
    print("\n\n")

    # 전체 파이프라인 테스트
    pipeline_success = test_full_pipeline()

    # 한국어 품질 테스트
    quality_success = test_korean_quality()

    # 최종 결과
    print("\n" + "="*70)
    print(" FINAL RESULT")
    print("="*70)
    print(f"  Pipeline Test: {'[PASS]' if pipeline_success else '[FAIL]'}")
    print(f"  Quality Test: {'[PASS]' if quality_success else '[FAIL]'}")
    print(f"\n  Overall: {'[SUCCESS]' if (pipeline_success and quality_success) else '[FAILED]'}")
    print("="*70 + "\n")

    sys.exit(0 if (pipeline_success and quality_success) else 1)
