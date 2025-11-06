"""
Gradio UI for RAG Document Search System
웹 기반 대화형 문서 검색 시스템

Author: RAG Document Search System
Date: 2025-11-06
"""

import gradio as gr
import sys
from pathlib import Path

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_indexer import DocumentIndexer
from src.search_engine import SearchEngine
from src.llm_client import LLMClient
from src.rag_system import RAGSystem


# 전역 RAG 시스템
rag_system = None
indexer_global = None


def initialize_system():
    """RAG 시스템 초기화"""
    global rag_system, indexer_global

    print("RAG 시스템 초기화 중...")

    # 인덱서 생성
    indexer = DocumentIndexer(
        collection_name="rag_documents",
        persist_directory="data/vector_db",
        use_gpu=True
    )

    # 검색 엔진 생성
    search_engine = SearchEngine(
        vector_store=indexer.vector_store,
        embedder=indexer.embedder,
        default_top_k=3
    )

    # LLM 클라이언트 생성
    llm_client = LLMClient(
        model_name="qwen2.5:7b",
        temperature=0.7
    )

    # RAG 시스템 생성
    rag_system = RAGSystem(
        search_engine=search_engine,
        llm_client=llm_client,
        top_k=3,
        min_score=0.3
    )

    print("RAG 시스템 초기화 완료!")

    indexer_global = indexer
    return indexer


def chat(message, history):
    """
    챗봇 응답 생성

    Args:
        message (str): 사용자 메시지
        history (List): 대화 히스토리 [(user, bot), ...]

    Returns:
        List: 업데이트된 대화 히스토리
    """
    if rag_system is None:
        return history + [(message, "시스템이 초기화되지 않았습니다. 잠시 후 다시 시도해주세요.")]

    try:
        # RAG 쿼리 실행
        result = rag_system.query(message, use_history=True, stream=False)

        # 출처가 포함된 포맷팅된 답변 사용
        response = result.get('formatted_answer', result['answer'])

        # 대화 히스토리에 새 메시지 추가
        return history + [(message, response)]

    except Exception as e:
        return history + [(message, f"오류가 발생했습니다: {str(e)}")]


def index_pdf(file):
    """
    PDF 문서 인덱싱

    Args:
        file: 업로드된 파일

    Returns:
        str: 인덱싱 결과 메시지
    """
    if indexer_global is None:
        return "시스템이 초기화되지 않았습니다."

    try:
        # 파일 경로
        file_path = file.name
        file_name = Path(file_path).name

        # 인덱싱 전 청크 수
        before_count = indexer_global.vector_store.count()

        # 실제 인덱싱 수행
        result = indexer_global.index_pdf(
            file_path,
            metadata={"source": "upload", "uploaded_file": file_name}
        )

        # 인덱싱 후 청크 수
        after_count = indexer_global.vector_store.count()
        chunks_added = result['chunks_added']

        return f"""✅ 파일 '{file_name}' 인덱싱 완료!

📊 인덱싱 결과:
  - 추가된 청크: {chunks_added}개
  - 소요 시간: {result['time_taken']:.2f}초
  - 임베딩 시간: {result['embedding_time']:.2f}초

📚 현재 시스템:
  - 인덱싱 전: {before_count}개
  - 인덱싱 후: {after_count}개
  - 총 증가: {after_count - before_count}개"""

    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        return f"❌ 인덱싱 중 오류 발생:\n{str(e)}\n\n상세:\n{error_detail}"


def clear_conversation():
    """대화 히스토리 초기화"""
    if rag_system:
        rag_system.clear_history()
    return []


def refresh_stats():
    """시스템 통계 새로고침"""
    if indexer_global is None:
        return "시스템이 초기화되지 않았습니다."

    try:
        chunk_count = indexer_global.vector_store.count()
        gpu_provider = indexer_global.embedder.get_model_info()['active_provider']

        return f"""📊 시스템 통계:
  - 저장된 문서 청크: {chunk_count}개
  - GPU: {gpu_provider}
  - LLM: qwen2.5:7b
  - 임베딩 모델: ko-sroberta (ONNX)
  - 벡터 DB: ChromaDB"""
    except Exception as e:
        return f"통계 조회 실패: {str(e)}"


# RAG 시스템 초기화
indexer = initialize_system()

# Gradio UI 구성
with gr.Blocks(title="RAG 문서 검색 시스템", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        """
        # 📚 RAG 문서 검색 시스템

        **GPU 가속** 시맨틱 검색 + **Qwen2.5:7b** LLM

        문서에 대해 질문하면 관련 내용을 찾아 답변합니다.
        """
    )

    with gr.Tab("💬 대화"):
        chatbot = gr.Chatbot(
            height=500,
            show_label=False,
            avatar_images=(None, "🤖")
        )

        with gr.Row():
            msg = gr.Textbox(
                placeholder="문서에 대해 질문하세요... (예: 2024년 매출액은 얼마인가요?)",
                scale=4,
                show_label=False,
                container=False
            )
            submit = gr.Button("전송", scale=1, variant="primary")

        with gr.Row():
            clear = gr.Button("대화 초기화")

        gr.Examples(
            examples=[
                "2024년 총 매출액은 얼마인가요?",
                "영업이익이 전년 대비 얼마나 증가했나요?",
                "회사의 주요 성과를 알려주세요",
                "재무제표를 요약해주세요"
            ],
            inputs=msg
        )

    with gr.Tab("📄 문서 관리"):
        gr.Markdown("### 문서 업로드")
        gr.Markdown("PDF 파일을 업로드하여 시스템에 추가하세요.")

        with gr.Row():
            file_upload = gr.File(
                label="PDF 파일 선택",
                file_types=[".pdf"]
            )
            upload_btn = gr.Button("업로드", variant="primary")

        upload_output = gr.Textbox(
            label="업로드 결과",
            lines=3
        )

        gr.Markdown("### 시스템 정보")
        stats_text = gr.Textbox(
            label="통계",
            value=f"저장된 문서 청크: {indexer.vector_store.count()}개\n"
                  f"GPU: {indexer.embedder.get_model_info()['active_provider']}\n"
                  f"LLM: qwen2.5:7b",
            lines=5
        )

    with gr.Tab("ℹ️ 사용 방법"):
        gr.Markdown(
            """
            ## 사용 방법

            ### 1. 대화 탭
            - 문서에 대해 자유롭게 질문하세요
            - 시스템이 관련 문서를 검색하고 LLM이 답변을 생성합니다
            - 출처 정보도 함께 제공됩니다

            ### 2. 문서 관리 탭
            - PDF 파일을 업로드하여 시스템에 추가할 수 있습니다
            - 현재 시스템 상태를 확인할 수 있습니다

            ### 3. 주요 기능
            - **GPU 가속 검색**: RTX 5070 GPU로 빠른 임베딩 및 검색
            - **한국어 최적화**: ko-sroberta 모델 사용
            - **시맨틱 검색**: 키워드가 아닌 의미 기반 검색
            - **컨텍스트 기반 답변**: 검색된 문서를 바탕으로 정확한 답변

            ### 4. 예제 질문
            - "2024년 매출액은 얼마인가요?"
            - "주요 성과를 알려주세요"
            - "재무 현황을 요약해주세요"

            ---

            **기술 스택**
            - 임베딩: jhgan/ko-sroberta-multitask (ONNX GPU)
            - 벡터 DB: ChromaDB
            - LLM: Qwen2.5:7b (Ollama)
            - GPU: RTX 5070 12GB
            """
        )

    # 이벤트 핸들러
    submit.click(
        fn=chat,
        inputs=[msg, chatbot],
        outputs=chatbot
    ).then(
        lambda: "", None, msg
    )

    msg.submit(
        fn=chat,
        inputs=[msg, chatbot],
        outputs=chatbot
    ).then(
        lambda: "", None, msg
    )

    clear.click(
        fn=clear_conversation,
        outputs=chatbot
    )

    upload_btn.click(
        fn=index_pdf,
        inputs=file_upload,
        outputs=upload_output
    )


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print(" RAG 문서 검색 시스템 시작")
    print("=" * 70)
    print(f"\nGPU: {indexer.embedder.get_model_info()['active_provider']}")
    print(f"저장된 청크: {indexer.vector_store.count()}개")
    print(f"LLM 모델: qwen2.5:7b")
    print("\n브라우저에서 http://localhost:7860 을 여세요")
    print("=" * 70 + "\n")

    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
