"""
CPU vs GPU Performance Benchmark
임베딩 생성 속도 비교: CPU vs ONNX GPU

Author: RAG Document Search System
Date: 2025-11-06
"""

import time
import sys
from pathlib import Path

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.embedder import Embedder  # CPU 버전
from src.embedder_onnx import ONNXEmbedder  # GPU 버전
from src.document_loader import DocumentLoader
from src.chunker import TextChunker

print("=" * 70)
print(" CPU vs GPU Performance Benchmark")
print("=" * 70)

# ===========================================
# Step 1: 테스트 데이터 준비
# ===========================================
print("\n[Step 1] Preparing test data")
print("-" * 70)

# PDF 로드
pdf_path = "data/raw/sample.pdf"
loader = DocumentLoader()
doc_data = loader.load_pdf_with_metadata(pdf_path)
text = doc_data['text']

# 청킹
chunker = TextChunker(chunk_size=500, chunk_overlap=100)
all_chunks = chunker.split_text(text)

# 100개 청크 사용 (반복해서 생성)
target_chunks = 100
if len(all_chunks) < target_chunks:
    # 청크가 부족하면 반복
    chunks = (all_chunks * (target_chunks // len(all_chunks) + 1))[:target_chunks]
else:
    chunks = all_chunks[:target_chunks]

print(f"  PDF: {pdf_path}")
print(f"  Text length: {len(text)} characters")
print(f"  Total chunks: {len(chunks)}")
print(f"  Avg chunk length: {sum(len(c) for c in chunks) / len(chunks):.1f} chars")
print(f"  Status: [OK]")

# ===========================================
# Step 2: CPU 벤치마크 (Sentence-Transformers)
# ===========================================
print("\n[Step 2] CPU Benchmark (Sentence-Transformers)")
print("-" * 70)

try:
    # CPU 임베더 초기화
    print("  Initializing CPU embedder...")
    start_init = time.time()
    cpu_embedder = Embedder(model_name='ko-sroberta', device='cpu')
    init_time_cpu = time.time() - start_init
    print(f"  Initialization time: {init_time_cpu:.2f}s")

    # 임베딩 생성
    print(f"  Encoding {len(chunks)} chunks...")
    start_encode = time.time()
    cpu_embeddings = cpu_embedder.encode(chunks, show_progress=False)
    encode_time_cpu = time.time() - start_encode

    print(f"  Encoding time: {encode_time_cpu:.2f}s")
    print(f"  Throughput: {len(chunks) / encode_time_cpu:.2f} chunks/s")
    print(f"  Embedding shape: {cpu_embeddings.shape}")
    print(f"  Status: [OK]")

except Exception as e:
    print(f"  [ERROR] CPU benchmark failed: {e}")
    import traceback
    traceback.print_exc()
    cpu_embeddings = None
    encode_time_cpu = None

# ===========================================
# Step 3: GPU 벤치마크 (ONNX Runtime)
# ===========================================
print("\n[Step 3] GPU Benchmark (ONNX Runtime)")
print("-" * 70)

try:
    # GPU 임베더 초기화
    print("  Initializing GPU embedder...")
    start_init = time.time()
    gpu_embedder = ONNXEmbedder(use_gpu=True, batch_size=32)
    init_time_gpu = time.time() - start_init
    print(f"  Initialization time: {init_time_gpu:.2f}s")
    print(f"  Active provider: {gpu_embedder.session.get_providers()[0]}")

    # 임베딩 생성
    print(f"  Encoding {len(chunks)} chunks...")
    start_encode = time.time()
    gpu_embeddings = gpu_embedder.encode(chunks, show_progress=False)
    encode_time_gpu = time.time() - start_encode

    print(f"  Encoding time: {encode_time_gpu:.2f}s")
    print(f"  Throughput: {len(chunks) / encode_time_gpu:.2f} chunks/s")
    print(f"  Embedding shape: {gpu_embeddings.shape}")
    print(f"  Status: [OK]")

except Exception as e:
    print(f"  [ERROR] GPU benchmark failed: {e}")
    import traceback
    traceback.print_exc()
    gpu_embeddings = None
    encode_time_gpu = None

# ===========================================
# Step 4: 결과 검증
# ===========================================
if cpu_embeddings is not None and gpu_embeddings is not None:
    print("\n[Step 4] Result Validation")
    print("-" * 70)

    # 임베딩 유사도 확인
    import numpy as np

    # 첫 번째 청크의 임베딩 비교
    cpu_emb_0 = cpu_embeddings[0]
    gpu_emb_0 = gpu_embeddings[0]

    # 코사인 유사도
    similarity = np.dot(cpu_emb_0, gpu_emb_0) / (
        np.linalg.norm(cpu_emb_0) * np.linalg.norm(gpu_emb_0)
    )

    # L2 거리
    l2_distance = np.linalg.norm(cpu_emb_0 - gpu_emb_0)

    print(f"  Comparing first chunk embeddings:")
    print(f"    CPU embedding norm: {np.linalg.norm(cpu_emb_0):.4f}")
    print(f"    GPU embedding norm: {np.linalg.norm(gpu_emb_0):.4f}")
    print(f"    Cosine similarity: {similarity:.4f}")
    print(f"    L2 distance: {l2_distance:.4f}")

    if similarity > 0.95:
        print(f"  [OK] Embeddings are highly similar!")
    else:
        print(f"  [WARNING] Embeddings differ more than expected")

# ===========================================
# Step 5: 최종 요약
# ===========================================
print("\n" + "=" * 70)
print(" Benchmark Summary")
print("=" * 70)

if encode_time_cpu and encode_time_gpu:
    speedup = encode_time_cpu / encode_time_gpu

    print(f"\n  CPU Performance:")
    print(f"    Initialization: {init_time_cpu:.2f}s")
    print(f"    Encoding time: {encode_time_cpu:.2f}s")
    print(f"    Throughput: {len(chunks) / encode_time_cpu:.2f} chunks/s")

    print(f"\n  GPU Performance:")
    print(f"    Initialization: {init_time_gpu:.2f}s")
    print(f"    Encoding time: {encode_time_gpu:.2f}s")
    print(f"    Throughput: {len(chunks) / encode_time_gpu:.2f} chunks/s")

    print(f"\n  Speedup: {speedup:.2f}x faster on GPU!")

    print(f"\n  For {len(chunks)} chunks:")
    print(f"    CPU: {encode_time_cpu:.2f}s")
    print(f"    GPU: {encode_time_gpu:.2f}s")
    print(f"    Time saved: {encode_time_cpu - encode_time_gpu:.2f}s ({(1 - encode_time_gpu/encode_time_cpu)*100:.1f}%)")

    # 목표 달성 여부
    target_time = 10.0  # 목표: 10초 이내
    if encode_time_gpu < target_time:
        print(f"\n  [SUCCESS] Target achieved! ({encode_time_gpu:.2f}s < {target_time}s)")
    else:
        print(f"\n  [INFO] Target not met ({encode_time_gpu:.2f}s > {target_time}s)")
        print(f"  Consider: larger batch size, model optimization")

else:
    print("\n  [ERROR] Benchmark incomplete")

print("=" * 70 + "\n")
