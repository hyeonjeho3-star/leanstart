"""
Ollama 연결 및 모델 확인 스크립트
"""

import ollama

print("=" * 70)
print(" Ollama 연결 확인")
print("=" * 70)

# 1. 연결 확인
print("\n[1] Ollama 서버 연결 확인...")
try:
    # 사용 가능한 모델 리스트
    models = ollama.list()
    print(f"  [OK] Ollama 서버 연결 성공!")
    print(f"  서버: http://localhost:11434")

    # 2. 모델 확인
    print(f"\n[2] 사용 가능한 모델:")
    if 'models' in models and len(models['models']) > 0:
        for i, model in enumerate(models['models'], 1):
            name = model.get('name', 'unknown')
            size = model.get('size', 0) / 1e9  # GB로 변환
            print(f"  {i}. {name} ({size:.2f} GB)")

        print(f"\n  총 {len(models['models'])}개 모델 사용 가능")

        # 3. 권장 모델 확인
        print(f"\n[3] RAG에 권장하는 모델:")
        recommended = [
            "qwen2.5:7b",
            "llama3.1:8b",
            "llama3:8b",
            "gemma2:9b"
        ]

        available_models = [m['name'] for m in models['models']]
        found_recommended = []

        for rec in recommended:
            # 정확한 매칭 또는 부분 매칭
            for avail in available_models:
                if rec in avail or avail.startswith(rec.split(':')[0]):
                    found_recommended.append(avail)
                    break

        if found_recommended:
            print(f"  설치된 권장 모델:")
            for model in found_recommended:
                print(f"    - {model} ✓")
            print(f"\n  [OK] 바로 사용 가능!")
        else:
            print(f"  권장 모델이 설치되어 있지 않습니다.")
            print(f"  다음 명령으로 설치할 수 있습니다:")
            print(f"    ollama pull qwen2.5:7b")
            print(f"    ollama pull llama3.1:8b")

    else:
        print(f"  [WARN] 설치된 모델이 없습니다.")
        print(f"\n  다음 명령으로 모델을 다운로드하세요:")
        print(f"    ollama pull qwen2.5:7b      # 추천 (한국어 우수)")
        print(f"    ollama pull llama3.1:8b     # 추천")
        print(f"    ollama pull gemma2:9b       # 대안")

except Exception as e:
    print(f"  [ERROR] Ollama 서버에 연결할 수 없습니다: {e}")
    print(f"\n  해결 방법:")
    print(f"    1. Ollama가 실행 중인지 확인하세요")
    print(f"    2. Windows: Ollama 앱을 실행하세요")
    print(f"    3. 또는 명령줄에서: ollama serve")

print("\n" + "=" * 70 + "\n")
