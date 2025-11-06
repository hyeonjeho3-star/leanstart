"""
GPU 인식 테스트 스크립트
RTX 5070 12GB 인식 및 CUDA 사용 가능 여부 확인
"""

import sys
import os

# Windows 콘솔 UTF-8 인코딩 설정
if os.name == 'nt':
    os.system('chcp 65001 > nul')

print("=" * 60)
print("GPU Environment Test")
print("=" * 60)

# 1. Python 버전 확인
print(f"\n[OK] Python Version: {sys.version}")

# 2. PyTorch 설치 확인
try:
    import torch
    print(f"[OK] PyTorch Version: {torch.__version__}")
except ImportError:
    print("[ERROR] PyTorch not installed")
    sys.exit(1)

# 3. CUDA 사용 가능 여부
cuda_available = torch.cuda.is_available()
if cuda_available:
    print(f"[OK] CUDA Available: {cuda_available}")
    print(f"     CUDA Version: {torch.version.cuda}")

    # 4. GPU 정보
    gpu_count = torch.cuda.device_count()
    print(f"[OK] GPU Count: {gpu_count}")

    for i in range(gpu_count):
        print(f"\n     GPU {i} Details:")
        print(f"     - Name: {torch.cuda.get_device_name(i)}")

        props = torch.cuda.get_device_properties(i)
        print(f"     - Total Memory: {props.total_memory / 1e9:.2f} GB")
        print(f"     - Multiprocessors: {props.multi_processor_count}")
        print(f"     - CUDA Compute Capability: {props.major}.{props.minor}")

    # 5. 간단한 연산 테스트
    print("\n[OK] Testing GPU computation...")
    try:
        # 간단한 텐서 연산
        x = torch.randn(1000, 1000).cuda()
        y = torch.randn(1000, 1000).cuda()
        z = torch.matmul(x, y)

        print("     Matrix multiplication success!")
        print(f"     Result tensor shape: {z.shape}")
        print(f"     GPU Memory used: {torch.cuda.memory_allocated(0) / 1e6:.2f} MB")

        # 메모리 정리
        del x, y, z
        torch.cuda.empty_cache()

    except Exception as e:
        print(f"[ERROR] GPU computation failed: {e}")

else:
    print("[ERROR] CUDA not available")
    print("     - Check if NVIDIA driver is installed")
    print("     - Check if PyTorch with CUDA is installed")

# 6. 기타 패키지 확인
print("\n" + "=" * 60)
print("RAG Package Installation Check")
print("=" * 60)

packages = [
    "langchain",
    "langchain_community",
    "chromadb",
    "sentence_transformers",
    "pypdf",
    "gradio",
    "ollama"
]

for pkg in packages:
    try:
        module = __import__(pkg)
        version = getattr(module, "__version__", "No version info")
        print(f"[OK] {pkg}: {version}")
    except ImportError:
        print(f"[ERROR] {pkg}: Not installed")

print("\n" + "=" * 60)
print("Test Complete!")
print("=" * 60)
