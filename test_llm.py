"""
LLM 테스트 스크립트
"""

import ollama

print("=" * 70)
print(" LLM 테스트")
print("=" * 70)

model_name = "qwen2.5:7b"

print(f"\n모델: {model_name}")
print(f"테스트 질문: '2024년 한국의 주요 경제 동향을 간단히 설명해주세요.'")
print()

try:
    response = ollama.chat(
        model=model_name,
        messages=[
            {
                'role': 'user',
                'content': '2024년 한국의 주요 경제 동향을 간단히 설명해주세요. 2-3문장으로 간략하게 답변해주세요.'
            }
        ]
    )

    reply = response['message']['content']

    print(f"[SUCCESS] 모델 응답:")
    print(f"{reply}")

    print(f"\n[OK] qwen2.5:7b 모델이 정상적으로 작동합니다!")

except Exception as e:
    print(f"[ERROR] 모델 테스트 실패: {e}")

print("\n" + "=" * 70 + "\n")
