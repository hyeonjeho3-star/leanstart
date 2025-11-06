"""
Ollama 모델 다운로드 스크립트
"""

import ollama
import time

model_name = "qwen2.5:7b"

print("=" * 70)
print(f" Ollama 모델 다운로드: {model_name}")
print("=" * 70)

print(f"\n모델 다운로드 시작...")
print(f"  모델: {model_name}")
print(f"  크기: 약 4.7GB")
print(f"  소요 시간: 네트워크 속도에 따라 다름 (보통 2-5분)")
print()

try:
    start_time = time.time()

    # 모델 다운로드 (스트리밍)
    current_status = None
    for progress in ollama.pull(model_name, stream=True):
        status = progress.get('status', '')

        # 상태 변경 시에만 출력
        if status != current_status:
            current_status = status
            print(f"  {status}")

        # 진행률 표시
        if 'completed' in progress and 'total' in progress:
            completed = progress['completed']
            total = progress['total']
            percent = (completed / total * 100) if total > 0 else 0
            print(f"    진행률: {percent:.1f}% ({completed / 1e9:.2f} / {total / 1e9:.2f} GB)", end='\r')

    elapsed = time.time() - start_time

    print(f"\n\n[SUCCESS] 모델 다운로드 완료!")
    print(f"  소요 시간: {elapsed:.1f}초 ({elapsed / 60:.1f}분)")

    # 다운로드 확인
    print(f"\n모델 테스트 중...")
    response = ollama.chat(
        model=model_name,
        messages=[
            {'role': 'user', 'content': '안녕하세요! 간단히 인사해주세요.'}
        ]
    )

    reply = response['message']['content']
    print(f"  테스트 질문: '안녕하세요! 간단히 인사해주세요.'")
    print(f"  모델 응답: {reply}")

    print(f"\n[OK] 모델이 정상적으로 작동합니다!")

except Exception as e:
    print(f"\n[ERROR] 다운로드 실패: {e}")
    print(f"\n해결 방법:")
    print(f"  1. 인터넷 연결을 확인하세요")
    print(f"  2. Ollama 서버가 실행 중인지 확인하세요")
    print(f"  3. 수동으로 다운로드: ollama pull {model_name}")

print("\n" + "=" * 70 + "\n")
