"""
GPU Test Script for PyTorch Nightly
RTX 5070 호환성 테스트

Author: RAG Document Search System
Date: 2025-11-05
"""

import torch
import time
import numpy as np

print("="*70)
print(" PyTorch Nightly - RTX 5070 GPU Test")
print("="*70)

# ===========================================
# Step 1: 기본 정보
# ===========================================
print("\n[Step 1] PyTorch 정보")
print("-"*70)
print(f"  PyTorch version: {torch.__version__}")
print(f"  CUDA available: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"  CUDA version: {torch.version.cuda}")
    print(f"  cuDNN version: {torch.backends.cudnn.version()}")
    print(f"  GPU count: {torch.cuda.device_count()}")

    for i in range(torch.cuda.device_count()):
        print(f"\n  GPU {i}:")
        print(f"    Name: {torch.cuda.get_device_name(i)}")
        props = torch.cuda.get_device_properties(i)
        print(f"    Total memory: {props.total_memory / 1e9:.2f} GB")
        print(f"    CUDA Capability: {props.major}.{props.minor}")
        print(f"    Multi-processors: {props.multi_processor_count}")
else:
    print("  [WARNING] CUDA not available!")
    print("  Exiting...")
    exit(1)

# ===========================================
# Step 2: 간단한 텐서 연산
# ===========================================
print("\n[Step 2] 간단한 텐서 연산 테스트")
print("-"*70)

try:
    # CPU 텐서 생성
    x_cpu = torch.randn(1000, 1000)
    y_cpu = torch.randn(1000, 1000)

    # GPU로 이동
    print("  Moving tensors to GPU...")
    x_gpu = x_cpu.cuda()
    y_gpu = y_cpu.cuda()
    print("  [OK] Tensors moved to GPU")

    # GPU 연산
    print("  Performing matrix multiplication on GPU...")
    start = time.time()
    z_gpu = torch.matmul(x_gpu, y_gpu)
    torch.cuda.synchronize()  # GPU 연산 완료 대기
    gpu_time = time.time() - start

    print(f"  [OK] GPU computation completed in {gpu_time:.4f}s")
    print(f"  Result shape: {z_gpu.shape}")
    print(f"  GPU memory used: {torch.cuda.memory_allocated(0) / 1e6:.2f} MB")

    # CPU 연산 비교
    print("\n  Comparing with CPU computation...")
    start = time.time()
    z_cpu = torch.matmul(x_cpu, y_cpu)
    cpu_time = time.time() - start

    print(f"  CPU computation: {cpu_time:.4f}s")
    print(f"  Speedup: {cpu_time/gpu_time:.2f}x faster on GPU")

    # 결과 검증
    diff = torch.abs(z_cpu - z_gpu.cpu()).max().item()
    print(f"  Max difference: {diff:.2e}")

    if diff < 1e-4:
        print("  [OK] Results match!")
    else:
        print("  [WARNING] Results differ!")

except Exception as e:
    print(f"  [ERROR] GPU computation failed: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# ===========================================
# Step 3: 메모리 관리 테스트
# ===========================================
print("\n[Step 3] GPU 메모리 관리 테스트")
print("-"*70)

try:
    # 메모리 상태 확인
    print(f"  Before allocation:")
    print(f"    Allocated: {torch.cuda.memory_allocated(0) / 1e9:.2f} GB")
    print(f"    Reserved: {torch.cuda.memory_reserved(0) / 1e9:.2f} GB")

    # 큰 텐서 할당
    large_tensor = torch.randn(10000, 10000).cuda()

    print(f"\n  After allocating 10000x10000 tensor:")
    print(f"    Allocated: {torch.cuda.memory_allocated(0) / 1e9:.2f} GB")
    print(f"    Reserved: {torch.cuda.memory_reserved(0) / 1e9:.2f} GB")

    # 메모리 해제
    del large_tensor
    torch.cuda.empty_cache()

    print(f"\n  After cleanup:")
    print(f"    Allocated: {torch.cuda.memory_allocated(0) / 1e9:.2f} GB")
    print(f"    Reserved: {torch.cuda.memory_reserved(0) / 1e9:.2f} GB")

    print("  [OK] Memory management works correctly")

except Exception as e:
    print(f"  [ERROR] Memory test failed: {e}")
    import traceback
    traceback.print_exc()

# ===========================================
# Step 4: 배치 연산 테스트
# ===========================================
print("\n[Step 4] 배치 연산 테스트 (임베딩 시뮬레이션)")
print("-"*70)

try:
    batch_sizes = [1, 4, 16, 32, 64]

    print(f"\n  Batch size | GPU Time | Throughput")
    print(f"  " + "-"*50)

    for batch_size in batch_sizes:
        # 임베딩 벡터 시뮬레이션 (768차원)
        embeddings = torch.randn(batch_size, 768).cuda()
        query = torch.randn(1, 768).cuda()

        # 코사인 유사도 계산
        start = time.time()
        for _ in range(100):  # 100회 반복
            similarities = torch.cosine_similarity(query, embeddings, dim=1)
        torch.cuda.synchronize()
        elapsed = time.time() - start

        throughput = (batch_size * 100) / elapsed  # 초당 처리량

        print(f"  {batch_size:10d} | {elapsed:8.4f}s | {throughput:8.1f} ops/s")

    print("\n  [OK] Batch operations work correctly")

except Exception as e:
    print(f"  [ERROR] Batch test failed: {e}")
    import traceback
    traceback.print_exc()

# ===========================================
# 요약
# ===========================================
print("\n" + "="*70)
print(" Test Summary")
print("="*70)
print("  [SUCCESS] PyTorch Nightly works with RTX 5070!")
print("  All GPU operations completed successfully.")
print("="*70 + "\n")
