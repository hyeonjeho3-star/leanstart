"""
Gradio UI for RAG Document Search System (Advanced Version)
고도화된 웹 기반 대화형 문서 검색 시스템

Author: RAG Document Search System
Date: 2025-11-06
Version: 2.0 (Advanced)
"""

import gradio as gr
import sys
import time
from pathlib import Path
from datetime import datetime
import pandas as pd

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_indexer import DocumentIndexer
from src.search_engine import SearchEngine
from src.hybrid_search import HybridSearch
from src.llm_client import LLMClient
from src.rag_system import RAGSystem
from src.cache_manager import CacheManager


# 전역 변수
rag_system = None
indexer_global = None
search_engine_vector = None
search_engine_hybrid = None
cache_manager = None


def initialize_system():
    """RAG 시스템 초기화 (고도화 버전)"""
    global rag_system, indexer_global, search_engine_vector, search_engine_hybrid, cache_manager

    print("=" * 70)
    print(" RAG 시스템 초기화 중 (Advanced Version)...")
    print("=" * 70)

    # 1. 인덱서 생성
    print("\n[1/5] 인덱서 생성...")
    indexer = DocumentIndexer(
        collection_name="rag_documents",
        persist_directory="data/vector_db",
        use_gpu=True
    )
    print(f"  ✅ 저장된 청크: {indexer.vector_store.count()}개")

    # 2. 벡터 검색 엔진
    print("\n[2/5] 벡터 검색 엔진 생성...")
    search_engine_vector = SearchEngine(
        vector_store=indexer.vector_store,
        embedder=indexer.embedder,
        default_top_k=3
    )

    # 3. 하이브리드 검색 엔진
    print("\n[3/5] 하이브리드 검색 엔진 생성...")
    search_engine_hybrid = HybridSearch(
        vector_store=indexer.vector_store,
        embedder=indexer.embedder,
        vector_weight=0.7,
        bm25_weight=0.3,
        default_top_k=3
    )

    # 4. LLM 클라이언트 생성
    print("\n[4/5] LLM 클라이언트 생성...")
    llm_client = LLMClient(
        model_name="qwen2.5:7b",
        temperature=0.7
    )

    # 5. RAG 시스템 생성 (기본은 벡터 검색)
    print("\n[5/5] RAG 시스템 생성...")
    rag_system = RAGSystem(
        search_engine=search_engine_vector,
        llm_client=llm_client,
        top_k=3,
        min_score=0.3
    )

    # 캐시 매니저 생성
    cache_manager = CacheManager(
        max_size=100,
        ttl=3600
    )

    indexer_global = indexer

    print("\n" + "=" * 70)
    print(" ✅ RAG 시스템 초기화 완료!")
    print("=" * 70)

    return indexer


def chat_with_options(message, history, search_type, use_cache, top_k):
    """
    고급 옵션이 포함된 챗봇 응답 생성

    Args:
        message (str): 사용자 메시지
        history (List): 대화 히스토리 [(user, bot), ...]
        search_type (str): 검색 방식 ("벡터", "하이브리드", "BM25")
        use_cache (bool): 캐시 사용 여부
        top_k (int): 검색 결과 개수

    Returns:
        List: 업데이트된 대화 히스토리
        str: 캐시 상태 메시지
    """
    if rag_system is None:
        return (
            history + [(message, "시스템이 초기화되지 않았습니다. 잠시 후 다시 시도해주세요.")],
            "❌ 시스템 미초기화"
        )

    try:
        start_time = time.time()

        # 1. 캐시 확인
        cache_status = "🔍 검색 실행"
        if use_cache:
            cached_result = cache_manager.get(message)
            if cached_result is not None:
                elapsed = time.time() - start_time
                cache_status = f"⚡ 캐시 HIT ({elapsed*1000:.1f}ms)"

                response = cached_result.get('formatted_answer', cached_result['answer'])
                return (
                    history + [(message, response)],
                    cache_status
                )
            else:
                cache_status = "🔍 캐시 MISS → 검색 실행"

        # 2. 검색 엔진 선택
        if search_type == "하이브리드":
            rag_system.search_engine = search_engine_hybrid
        elif search_type == "벡터":
            rag_system.search_engine = search_engine_vector
        elif search_type == "BM25":
            # BM25만 사용 (가중치 조정)
            rag_system.search_engine = HybridSearch(
                vector_store=indexer_global.vector_store,
                embedder=indexer_global.embedder,
                vector_weight=0.0,
                bm25_weight=1.0,
                default_top_k=top_k
            )

        # 3. top_k 설정
        rag_system.top_k = top_k

        # 4. RAG 쿼리 실행
        result = rag_system.query(message, use_history=True, stream=False)

        elapsed = time.time() - start_time

        # 5. 캐시에 저장
        if use_cache:
            cache_manager.set(message, result)
            cache_status = f"💾 캐시 저장 ({elapsed:.2f}s)"
        else:
            cache_status = f"⏱️ 실행 완료 ({elapsed:.2f}s)"

        # 6. 출처가 포함된 포맷팅된 답변 사용
        response = result.get('formatted_answer', result['answer'])

        # 검색 방식 표시 추가
        search_info = f"\n\n---\n🔍 **검색 방식**: {search_type} | 📊 **검색 결과**: {len(result.get('sources', []))}개 | ⏱️ **응답 시간**: {elapsed:.2f}초"
        response += search_info

        # 대화 히스토리에 새 메시지 추가
        return (
            history + [(message, response)],
            cache_status
        )

    except Exception as e:
        import traceback
        error_msg = f"오류가 발생했습니다: {str(e)}\n\n{traceback.format_exc()}"
        return (
            history + [(message, error_msg)],
            f"❌ 오류 발생"
        )


def get_cache_stats():
    """캐시 통계 반환"""
    if cache_manager is None:
        return {
            "status": "캐시 매니저 미초기화",
            "total_requests": 0,
            "hits": 0,
            "misses": 0,
            "hit_rate": 0.0,
            "current_size": 0,
            "max_size": 0
        }

    stats = cache_manager.get_stats()
    return {
        "총 요청": stats['total_requests'],
        "캐시 히트": stats['hits'],
        "캐시 미스": stats['misses'],
        "히트율": f"{stats['hit_rate']:.1%}",
        "현재 캐시 크기": f"{stats['current_size']}/{stats['max_size']}",
        "제거됨": stats['evictions'],
        "만료됨": stats['expired']
    }


def clear_cache():
    """캐시 전체 삭제"""
    if cache_manager:
        cache_manager.clear()
        cache_manager.reset_stats()
        return "✅ 캐시가 삭제되었습니다."
    return "❌ 캐시 매니저가 초기화되지 않았습니다."


def get_document_list():
    """업로드된 문서 목록 반환"""
    if indexer_global is None:
        return pd.DataFrame(columns=["문서명", "청크 수", "업로드 시간"])

    try:
        # ChromaDB에서 모든 문서 메타데이터 가져오기
        all_docs = indexer_global.vector_store.collection.get()

        if not all_docs or not all_docs['metadatas']:
            return pd.DataFrame(columns=["문서명", "청크 수", "업로드 시간"])

        # 문서별로 그룹화
        doc_info = {}
        for metadata in all_docs['metadatas']:
            file_name = metadata.get('file_name', 'Unknown')

            if file_name not in doc_info:
                doc_info[file_name] = {
                    'count': 0,
                    'timestamp': metadata.get('timestamp', 'N/A')
                }

            doc_info[file_name]['count'] += 1

        # DataFrame 생성
        df_data = []
        for file_name, info in doc_info.items():
            df_data.append({
                "문서명": file_name,
                "청크 수": info['count'],
                "업로드 시간": info['timestamp']
            })

        df = pd.DataFrame(df_data)
        return df.sort_values("청크 수", ascending=False)

    except Exception as e:
        print(f"문서 목록 조회 실패: {e}")
        return pd.DataFrame(columns=["문서명", "청크 수", "업로드 시간"])


def index_pdf_with_timestamp(file):
    """PDF 인덱싱 (타임스탬프 포함)"""
    if indexer_global is None:
        return "❌ 시스템이 초기화되지 않았습니다.", get_document_list()

    try:
        file_path = file.name
        file_name = Path(file_path).name
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        before_count = indexer_global.vector_store.count()

        # 인덱싱 (타임스탬프 메타데이터 추가)
        result = indexer_global.index_pdf(
            file_path,
            metadata={
                "source": "upload",
                "uploaded_file": file_name,
                "timestamp": timestamp
            }
        )

        after_count = indexer_global.vector_store.count()
        chunks_added = result['chunks_added']

        # 하이브리드 검색 엔진 BM25 인덱스 재생성
        if search_engine_hybrid:
            search_engine_hybrid.rebuild_index()

        upload_msg = f"""✅ 파일 '{file_name}' 인덱싱 완료!

📊 인덱싱 결과:
  - 추가된 청크: {chunks_added}개
  - 소요 시간: {result['time_taken']:.2f}초
  - 임베딩 시간: {result['embedding_time']:.2f}초

📚 현재 시스템:
  - 인덱싱 전: {before_count}개
  - 인덱싱 후: {after_count}개
  - 총 증가: {after_count - before_count}개

🕐 업로드 시간: {timestamp}"""

        return upload_msg, get_document_list()

    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        error_msg = f"❌ 인덱싱 중 오류 발생:\n{str(e)}\n\n상세:\n{error_detail}"
        return error_msg, get_document_list()


def delete_document(doc_name):
    """문서 삭제"""
    if indexer_global is None:
        return "❌ 시스템이 초기화되지 않았습니다.", get_document_list()

    if not doc_name:
        return "⚠️ 삭제할 문서명을 입력하세요.", get_document_list()

    try:
        # ChromaDB에서 해당 문서의 모든 청크 찾기
        all_docs = indexer_global.vector_store.collection.get()

        doc_ids_to_delete = []
        for i, metadata in enumerate(all_docs['metadatas']):
            if metadata.get('file_name') == doc_name:
                doc_ids_to_delete.append(all_docs['ids'][i])

        if not doc_ids_to_delete:
            return f"⚠️ 문서 '{doc_name}'을 찾을 수 없습니다.", get_document_list()

        # 삭제
        indexer_global.vector_store.collection.delete(ids=doc_ids_to_delete)

        # 하이브리드 검색 엔진 BM25 인덱스 재생성
        if search_engine_hybrid:
            search_engine_hybrid.rebuild_index()

        return f"✅ 문서 '{doc_name}' 삭제 완료 ({len(doc_ids_to_delete)}개 청크)", get_document_list()

    except Exception as e:
        return f"❌ 삭제 실패: {str(e)}", get_document_list()


def clear_conversation():
    """대화 히스토리 초기화"""
    if rag_system:
        rag_system.clear_history()
    return []


def refresh_stats():
    """시스템 통계 새로고침"""
    if indexer_global is None:
        return "❌ 시스템이 초기화되지 않았습니다."

    try:
        chunk_count = indexer_global.vector_store.count()
        gpu_provider = indexer_global.embedder.get_model_info()['active_provider']

        # 문서 수
        doc_list = get_document_list()
        doc_count = len(doc_list)

        return f"""📊 시스템 통계:
  - 저장된 문서: {doc_count}개
  - 저장된 청크: {chunk_count}개
  - GPU: {gpu_provider}
  - LLM: qwen2.5:7b
  - 임베딩 모델: ko-sroberta (ONNX)
  - 벡터 DB: ChromaDB
  - 하이브리드 검색: 활성화 (BM25 + Vector)"""
    except Exception as e:
        return f"❌ 통계 조회 실패: {str(e)}"


# RAG 시스템 초기화
indexer = initialize_system()

# Gradio UI 구성 (고도화 버전)
with gr.Blocks(title="RAG 문서 검색 시스템 (Advanced)", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        """
        # 📚 RAG 문서 검색 시스템 (Advanced v2.0)

        **GPU 가속** 하이브리드 검색 + **Qwen2.5:7b** LLM + **캐싱**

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

        # 검색 옵션
        with gr.Accordion("🔧 검색 옵션", open=False):
            with gr.Row():
                search_type = gr.Radio(
                    choices=["벡터", "하이브리드", "BM25"],
                    value="하이브리드",
                    label="검색 방식",
                    info="하이브리드: BM25(키워드) + 벡터(의미) 결합"
                )
                top_k = gr.Slider(
                    minimum=1,
                    maximum=10,
                    value=3,
                    step=1,
                    label="검색 결과 개수 (Top-K)",
                    info="더 많은 문서를 검색할수록 답변이 풍부해지지만 느려질 수 있습니다"
                )

            with gr.Row():
                use_cache = gr.Checkbox(
                    value=True,
                    label="캐시 사용",
                    info="동일한 질문의 경우 캐시된 결과를 빠르게 반환합니다"
                )
                cache_status_display = gr.Textbox(
                    label="캐시 상태",
                    value="대기 중...",
                    interactive=False
                )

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

    with gr.Tab("📁 문서 관리"):
        gr.Markdown("### 📤 문서 업로드")
        with gr.Row():
            file_upload = gr.File(
                label="PDF 파일 선택",
                file_types=[".pdf"]
            )
            upload_btn = gr.Button("업로드", variant="primary")

        upload_output = gr.Textbox(
            label="업로드 결과",
            lines=5
        )

        gr.Markdown("### 📋 업로드된 문서 목록")
        doc_table = gr.Dataframe(
            value=get_document_list(),
            label="문서 목록"
        )

        with gr.Row():
            doc_name_input = gr.Textbox(
                label="삭제할 문서명",
                placeholder="예: sample.pdf"
            )
            delete_btn = gr.Button("문서 삭제", variant="stop")

        delete_output = gr.Textbox(
            label="삭제 결과",
            lines=2
        )

    with gr.Tab("📊 시스템 상태"):
        gr.Markdown("### 💾 캐시 통계")

        cache_stats_json = gr.JSON(
            value=get_cache_stats(),
            label="캐시 상태"
        )

        with gr.Row():
            refresh_cache_btn = gr.Button("새로고침")
            clear_cache_btn = gr.Button("캐시 전체 삭제", variant="stop")

        cache_clear_output = gr.Textbox(
            label="결과",
            lines=1
        )

        gr.Markdown("### 📊 시스템 정보")
        stats_text = gr.Textbox(
            label="시스템 통계",
            value=refresh_stats(),
            lines=10
        )

        refresh_stats_btn = gr.Button("통계 새로고침")

    with gr.Tab("ℹ️ 사용 방법"):
        gr.Markdown(
            """
            ## 사용 방법 (Advanced v2.0)

            ### 1. 💬 대화 탭
            - **질문하기**: 문서에 대해 자유롭게 질문하세요
            - **검색 옵션**:
              - **벡터 검색**: 의미 기반 검색 (기본)
              - **하이브리드 검색**: BM25(키워드) + 벡터(의미) 결합 ✨ 추천
              - **BM25 검색**: 키워드 매칭 중심
            - **Top-K**: 검색 결과 개수 조정 (1-10개)
            - **캐시**: 동일 질문 시 즉시 응답 (1000배+ 빠름)

            ### 2. 📁 문서 관리 탭
            - **PDF 업로드**: 새 문서를 시스템에 추가
            - **문서 목록**: 업로드된 모든 문서 확인
            - **문서 삭제**: 불필요한 문서 제거

            ### 3. 📊 시스템 상태 탭
            - **캐시 통계**: 히트율, 미스율, 캐시 크기
            - **시스템 정보**: GPU, 메모리, 문서 개수

            ### 4. 주요 개선 사항 (v2.0)
            - ✨ **하이브리드 검색**: 키워드 + 의미 검색 결합
            - ⚡ **캐시 시스템**: 중복 질문 1ms 미만 응답
            - 📊 **검색 옵션**: 벡터/하이브리드/BM25 선택
            - 📁 **문서 관리**: 목록 조회 및 삭제
            - 📈 **상태 모니터링**: 실시간 캐시 통계

            ### 5. 예제 질문
            - "2024년 매출액은 얼마인가요?" (키워드 중심)
            - "회사의 재무 상태는 어떤가요?" (의미 중심)
            - "주요 성과를 알려주세요" (의미 중심)

            ---

            **기술 스택 v2.0**
            - 검색: BM25 + ko-sroberta (ONNX GPU)
            - 캐싱: LRU + TTL (1시간)
            - 벡터 DB: ChromaDB
            - LLM: Qwen2.5:7b (Ollama)
            - GPU: RTX 5070 12GB
            """
        )

    # 이벤트 핸들러
    submit.click(
        fn=chat_with_options,
        inputs=[msg, chatbot, search_type, use_cache, top_k],
        outputs=[chatbot, cache_status_display]
    ).then(
        lambda: "", None, msg
    )

    msg.submit(
        fn=chat_with_options,
        inputs=[msg, chatbot, search_type, use_cache, top_k],
        outputs=[chatbot, cache_status_display]
    ).then(
        lambda: "", None, msg
    )

    clear.click(
        fn=clear_conversation,
        outputs=chatbot
    )

    upload_btn.click(
        fn=index_pdf_with_timestamp,
        inputs=file_upload,
        outputs=[upload_output, doc_table]
    )

    delete_btn.click(
        fn=delete_document,
        inputs=doc_name_input,
        outputs=[delete_output, doc_table]
    )

    refresh_cache_btn.click(
        fn=get_cache_stats,
        outputs=cache_stats_json
    )

    clear_cache_btn.click(
        fn=clear_cache,
        outputs=cache_clear_output
    )

    refresh_stats_btn.click(
        fn=refresh_stats,
        outputs=stats_text
    )


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print(" RAG 문서 검색 시스템 시작 (Advanced v2.0)")
    print("=" * 70)
    print(f"\nGPU: {indexer.embedder.get_model_info()['active_provider']}")
    print(f"저장된 청크: {indexer.vector_store.count()}개")
    print(f"LLM 모델: qwen2.5:7b")
    print(f"하이브리드 검색: 활성화")
    print(f"캐시 시스템: 활성화")
    print("\n브라우저에서 http://localhost:7860 을 여세요")
    print("=" * 70 + "\n")

    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
