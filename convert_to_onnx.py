"""
Convert Sentence-Transformers Model to ONNX
ONNX Runtime GPU를 위한 모델 변환 스크립트

Author: RAG Document Search System
Date: 2025-11-06
"""

from pathlib import Path
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModel
import torch
import onnxruntime as ort

print("=" * 70)
print(" Converting ko-sroberta to ONNX Format")
print("=" * 70)

# 모델 경로 설정
model_name = "jhgan/ko-sroberta-multitask"
onnx_output_dir = Path("models/onnx")
onnx_output_dir.mkdir(parents=True, exist_ok=True)
onnx_model_path = onnx_output_dir / "ko-sroberta.onnx"

print(f"\n[Step 1] Loading original model: {model_name}")
print("-" * 70)

# Hugging Face 모델 로드
model = AutoModel.from_pretrained(model_name)
tokenizer = AutoTokenizer.from_pretrained(model_name)

print(f"  [OK] Model loaded")
print(f"  Model type: {type(model).__name__}")

# 모델을 evaluation 모드로
model.eval()

# ONNX로 변환
print(f"\n[Step 2] Converting to ONNX format")
print("-" * 70)

try:
    # 더미 입력 생성
    dummy_text = "테스트 문장입니다."
    inputs = tokenizer(
        dummy_text,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=512
    )

    # 입력 이름 정의
    input_names = ['input_ids', 'attention_mask']
    output_names = ['last_hidden_state']

    # 동적 축 정의 (배치 크기와 시퀀스 길이가 변할 수 있음)
    dynamic_axes = {
        'input_ids': {0: 'batch', 1: 'sequence'},
        'attention_mask': {0: 'batch', 1: 'sequence'},
        'last_hidden_state': {0: 'batch', 1: 'sequence'}
    }

    # ONNX 변환
    print(f"  Converting with dummy input shape: {inputs['input_ids'].shape}")

    torch.onnx.export(
        model,
        (inputs['input_ids'], inputs['attention_mask']),
        str(onnx_model_path),
        input_names=input_names,
        output_names=output_names,
        dynamic_axes=dynamic_axes,
        opset_version=14,  # CUDA 최적화
        do_constant_folding=True,
        export_params=True
    )

    # 토크나이저도 저장
    tokenizer.save_pretrained(str(onnx_output_dir))

    print(f"  [OK] Model converted and saved to: {onnx_model_path}")
    print(f"  Model size: {onnx_model_path.stat().st_size / 1e6:.1f} MB")

except Exception as e:
    print(f"  [ERROR] Conversion failed: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# 변환된 모델 검증
print(f"\n[Step 3] Validating converted model")
print("-" * 70)

try:
    # ONNX Runtime 세션 생성 (GPU 사용)
    providers = [
        ('CUDAExecutionProvider', {
            'device_id': 0,
            'gpu_mem_limit': 12 * 1024 * 1024 * 1024,  # 12GB
        }),
        'CPUExecutionProvider'
    ]

    print(f"  Creating ONNX Runtime session...")
    print(f"  Available providers: {ort.get_available_providers()}")

    session = ort.InferenceSession(str(onnx_model_path), providers=providers)

    print(f"  [OK] Session created")
    print(f"  Active provider: {session.get_providers()}")

    # 테스트 추론
    test_text = "2024년 총 매출액은 50억원입니다."
    inputs = tokenizer(test_text, return_tensors="np", padding=True, truncation=True, max_length=512)

    # ONNX 추론
    onnx_inputs = {
        'input_ids': inputs['input_ids'],
        'attention_mask': inputs['attention_mask']
    }

    outputs = session.run(None, onnx_inputs)
    last_hidden_state = outputs[0]

    # Mean pooling
    import numpy as np
    embeddings = np.mean(last_hidden_state, axis=1)

    print(f"  Test text: {test_text}")
    print(f"  Output shape: {embeddings.shape}")
    print(f"  Embedding dimension: {embeddings.shape[1]}")
    print(f"  First 5 values: {embeddings[0][:5].tolist()}")
    print(f"  [OK] Validation successful!")

except Exception as e:
    print(f"  [ERROR] Validation failed: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\n" + "=" * 70)
print(" Conversion Complete!")
print("=" * 70)
print(f"  ONNX model saved to: {onnx_model_path}")
print(f"  Ready for GPU-accelerated inference with ONNX Runtime")
print("=" * 70 + "\n")
