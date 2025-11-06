"""
System Monitoring Dashboard
RAG 시스템 실시간 모니터링 대시보드

Author: RAG Document Search System
Date: 2025-11-06
"""

import sys
import time
import os
from pathlib import Path
from datetime import datetime
from collections import deque
import psutil
import GPUtil
import gradio as gr

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))


class SystemMonitor:
    """RAG 시스템 모니터"""

    def __init__(self, max_log_size=100):
        """
        SystemMonitor 초기화

        Args:
            max_log_size (int): 최대 로그 저장 개수
        """
        self.query_log = deque(maxlen=max_log_size)
        self.performance_history = deque(maxlen=50)

        # 시작 시간
        self.start_time = time.time()

        # 총 쿼리 수
        self.total_queries = 0

    def add_query_log(self, query: str, response_time: float, cache_hit: bool = False):
        """
        쿼리 로그 추가

        Args:
            query (str): 쿼리 문자열
            response_time (float): 응답 시간 (초)
            cache_hit (bool): 캐시 히트 여부
        """
        self.query_log.append({
            'timestamp': datetime.now().strftime("%H:%M:%S"),
            'query': query[:50] + "..." if len(query) > 50 else query,
            'response_time': round(response_time, 3),
            'cache': "HIT" if cache_hit else "MISS"
        })

        self.performance_history.append({
            'time': datetime.now().strftime("%H:%M:%S"),
            'response_time': response_time
        })

        self.total_queries += 1

    def get_system_status(self):
        """
        실시간 시스템 상태 반환

        Returns:
            dict: 시스템 상태 정보
        """
        # CPU & 메모리
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_used_gb = memory.used / (1024 ** 3)
        memory_total_gb = memory.total / (1024 ** 3)

        # GPU
        gpu_info = {"GPU 사용률": "N/A", "GPU 메모리": "N/A", "GPU 온도": "N/A"}
        try:
            gpus = GPUtil.getGPUs()
            if gpus:
                gpu = gpus[0]
                gpu_info = {
                    "GPU 사용률": f"{gpu.load * 100:.1f}%",
                    "GPU 메모리": f"{gpu.memoryUsed:.0f} / {gpu.memoryTotal:.0f} MB ({gpu.memoryUtil * 100:.0f}%)",
                    "GPU 온도": f"{gpu.temperature}°C"
                }
        except Exception as e:
            gpu_info = {"GPU 오류": str(e)}

        # ChromaDB 크기
        db_size = self._get_db_size()

        # 가동 시간
        uptime_seconds = time.time() - self.start_time
        uptime_str = self._format_uptime(uptime_seconds)

        status = {
            "CPU 사용률": f"{cpu_percent:.1f}%",
            "메모리 사용": f"{memory_used_gb:.1f} / {memory_total_gb:.1f} GB ({memory_percent:.1f}%)",
            **gpu_info,
            "벡터 DB 크기": f"{db_size:.1f} MB",
            "총 쿼리 수": self.total_queries,
            "가동 시간": uptime_str
        }

        return status

    def _get_db_size(self):
        """ChromaDB 저장소 크기 반환 (MB)"""
        try:
            db_path = Path("data/vector_db")
            if db_path.exists():
                total_size = sum(
                    f.stat().st_size
                    for f in db_path.rglob('*')
                    if f.is_file()
                )
                return total_size / (1024 ** 2)  # MB
            return 0.0
        except Exception:
            return 0.0

    def _format_uptime(self, seconds):
        """초를 시:분:초 형식으로 변환"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours}시간 {minutes}분 {secs}초"

    def get_query_log_df(self):
        """쿼리 로그를 DataFrame 형식으로 반환"""
        if not self.query_log:
            return [["시간", "쿼리", "응답시간(s)", "캐시"]]

        # 최신 로그를 먼저 표시
        log_data = [
            [entry['timestamp'], entry['query'], entry['response_time'], entry['cache']]
            for entry in reversed(list(self.query_log))
        ]

        # 헤더 추가
        return [["시간", "쿼리", "응답시간(s)", "캐시"]] + log_data

    def get_performance_chart(self):
        """응답 시간 추이 차트 데이터 반환"""
        if not self.performance_history:
            return None

        times = [entry['time'] for entry in self.performance_history]
        response_times = [entry['response_time'] for entry in self.performance_history]

        return {
            'x': times,
            'y': response_times
        }


# 전역 모니터
monitor = SystemMonitor()


def create_monitoring_dashboard():
    """모니터링 대시보드 Gradio UI 생성"""

    with gr.Blocks(title="RAG 시스템 모니터", theme=gr.themes.Soft()) as demo:
        gr.Markdown(
            """
            # 📊 RAG 시스템 모니터링 대시보드

            실시간 시스템 상태 및 성능 모니터링
            """
        )

        with gr.Tab("📈 실시간 상태"):
            gr.Markdown("### 시스템 리소스")

            status_json = gr.JSON(
                value=monitor.get_system_status(),
                label="시스템 상태"
            )

            refresh_btn = gr.Button("🔄 새로고침", variant="primary")

            gr.Markdown("### 프로세스 정보")

            with gr.Row():
                with gr.Column():
                    process_cpu = gr.Textbox(
                        label="Python 프로세스 CPU",
                        value=f"{psutil.Process(os.getpid()).cpu_percent()}%",
                        interactive=False
                    )

                with gr.Column():
                    process_memory = gr.Textbox(
                        label="Python 프로세스 메모리",
                        value=f"{psutil.Process(os.getpid()).memory_info().rss / (1024**2):.1f} MB",
                        interactive=False
                    )

        with gr.Tab("📝 쿼리 로그"):
            gr.Markdown("### 최근 쿼리 로그 (최대 100개)")

            log_table = gr.Dataframe(
                value=monitor.get_query_log_df(),
                label="쿼리 로그",
                headers=["시간", "쿼리", "응답시간(s)", "캐시"],
                interactive=False
            )

            refresh_log_btn = gr.Button("🔄 로그 새로고침")

            gr.Markdown("### 테스트 쿼리 추가")

            with gr.Row():
                test_query_input = gr.Textbox(
                    label="쿼리",
                    placeholder="예: 2024년 매출액은?"
                )
                test_time_input = gr.Number(
                    label="응답 시간 (초)",
                    value=1.5
                )
                test_cache_checkbox = gr.Checkbox(
                    label="캐시 HIT",
                    value=False
                )

            add_test_log_btn = gr.Button("➕ 테스트 로그 추가", variant="secondary")

        with gr.Tab("ℹ️ 사용 방법"):
            gr.Markdown(
                """
                ## 모니터링 대시보드 사용 방법

                ### 📈 실시간 상태
                - **시스템 리소스**: CPU, 메모리, GPU 사용률 표시
                - **벡터 DB 크기**: ChromaDB 저장소 크기
                - **총 쿼리 수**: 시작 이후 처리한 쿼리 개수
                - **가동 시간**: 모니터 실행 시간

                ### 📝 쿼리 로그
                - **최근 100개 쿼리** 표시
                - **응답 시간** 및 **캐시 상태** 확인
                - **테스트 로그 추가** 기능으로 시뮬레이션 가능

                ### 💡 활용 팁
                - RAG 시스템과 별도로 실행하여 모니터링
                - GPU 사용률이 높으면 임베딩 작업 진행 중
                - 캐시 HIT율이 높으면 성능 최적화됨

                ### 🚀 실행 방법
                ```bash
                # 별도 터미널에서 실행
                python monitor.py
                ```

                그러면 별도 포트(7861)에서 대시보드가 열립니다.

                ---

                **기술 정보**
                - psutil: 시스템 리소스 모니터링
                - GPUtil: GPU 사용률 모니터링
                - Gradio: 실시간 대시보드
                """
            )

        # 이벤트 핸들러
        def update_status():
            """상태 업데이트"""
            return monitor.get_system_status()

        def update_log():
            """로그 업데이트"""
            return monitor.get_query_log_df()

        def add_test_log(query, response_time, cache_hit):
            """테스트 로그 추가"""
            monitor.add_query_log(query, response_time, cache_hit)
            return monitor.get_query_log_df(), ""

        refresh_btn.click(
            fn=update_status,
            outputs=status_json
        )

        refresh_log_btn.click(
            fn=update_log,
            outputs=log_table
        )

        add_test_log_btn.click(
            fn=add_test_log,
            inputs=[test_query_input, test_time_input, test_cache_checkbox],
            outputs=[log_table, test_query_input]
        )

        # 자동 새로고침 (2초마다)
        demo.load(
            fn=update_status,
            outputs=status_json,
            every=2
        )

    return demo


if __name__ == "__main__":
    print("=" * 70)
    print(" RAG 시스템 모니터링 대시보드 시작")
    print("=" * 70)
    print("\n시스템 정보:")

    # 초기 상태 출력
    status = monitor.get_system_status()
    for key, value in status.items():
        print(f"  {key}: {value}")

    print("\n브라우저에서 http://localhost:7861 을 여세요")
    print("=" * 70 + "\n")

    # 대시보드 실행
    dashboard = create_monitoring_dashboard()

    dashboard.launch(
        server_name="0.0.0.0",
        server_port=7861,  # RAG 시스템(7860)과 다른 포트
        share=False
    )
