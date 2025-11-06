"""
샘플 PDF 생성 스크립트
한국어 내용이 포함된 테스트용 PDF 파일을 생성합니다.
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import os

def create_sample_pdf():
    """한국어 샘플 PDF 생성"""

    # 출력 경로
    output_path = Path("data/raw/sample.pdf")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # PDF 문서 생성
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )

    # 스타일 설정
    styles = getSampleStyleSheet()

    # 한국어 폰트 등록 시도 (시스템 폰트 사용)
    try:
        # Windows 기본 한글 폰트
        font_paths = [
            "C:/Windows/Fonts/malgun.ttf",  # 맑은 고딕
            "C:/Windows/Fonts/gulim.ttc",    # 굴림
        ]

        for font_path in font_paths:
            if os.path.exists(font_path):
                pdfmetrics.registerFont(TTFont('Korean', font_path))
                korean_style = ParagraphStyle(
                    'Korean',
                    parent=styles['Normal'],
                    fontName='Korean',
                    fontSize=10,
                    leading=14,
                )
                title_style = ParagraphStyle(
                    'KoreanTitle',
                    parent=styles['Title'],
                    fontName='Korean',
                    fontSize=16,
                    leading=20,
                )
                break
    except:
        # 폰트 등록 실패 시 기본 스타일 사용
        korean_style = styles['Normal']
        title_style = styles['Title']

    # 컨텐츠 생성
    story = []

    # 제목
    title = Paragraph("2024년 회사 연간 보고서", title_style)
    story.append(title)
    story.append(Spacer(1, 0.3*inch))

    # 본문 내용 (한국어)
    content_sections = [
        {
            "title": "1. 회사 개요",
            "content": """
            우리 회사는 2024년 한 해 동안 괄목할 만한 성장을 이루었습니다.
            총 직원 수는 전년 대비 25% 증가한 150명을 기록했으며,
            신규 사업부를 3개 설립하여 사업 영역을 확장했습니다.
            """
        },
        {
            "title": "2. 재무 실적",
            "content": """
            2024년 총 매출액은 50억원으로 전년 대비 20% 성장했습니다.
            영업이익은 8억원으로 전년도 5억원 대비 60% 증가했습니다.
            순이익은 6억원을 기록하여 목표치인 5억원을 초과 달성했습니다.

            주요 성장 동력은 다음과 같습니다:
            - AI 솔루션 부문: 20억원 (전체 매출의 40%)
            - 클라우드 서비스: 15억원 (30%)
            - 컨설팅 서비스: 10억원 (20%)
            - 기타: 5억원 (10%)
            """
        },
        {
            "title": "3. 주요 성과",
            "content": """
            올해 우리 회사는 여러 중요한 이정표를 달성했습니다.

            3.1 기술 혁신
            - GPU 기반 RAG 시스템 개발 완료
            - 한국어 자연어처리 엔진 성능 30% 향상
            - 특허 출원 5건 완료

            3.2 시장 확대
            - 신규 고객사 50개 유치
            - 해외 진출: 일본, 싱가포르 지사 설립
            - 파트너사 네트워크 20개사로 확대

            3.3 품질 인증
            - ISO 27001 정보보호 인증 획득
            - 클라우드 보안 인증 (CSA STAR) 취득
            - 고객 만족도 조사 결과: 4.5/5.0
            """
        },
        {
            "title": "4. 2025년 계획",
            "content": """
            2025년 우리의 목표는 다음과 같습니다:

            - 매출 목표: 70억원 (40% 성장)
            - 직원 증원: 200명까지 확대
            - 신사업: 생성형 AI 컨설팅 서비스 출시
            - 글로벌 확장: 미국 서부 지사 설립 추진
            - 연구개발 투자: 매출의 15% 이상

            이를 위해 3분기까지 시리즈 A 투자 유치를 목표로 하고 있으며,
            예상 투자 규모는 100억원입니다.
            """
        }
    ]

    # 각 섹션 추가
    for section in content_sections:
        # 섹션 제목
        section_title = Paragraph(f"<b>{section['title']}</b>", korean_style)
        story.append(section_title)
        story.append(Spacer(1, 0.1*inch))

        # 섹션 내용
        lines = [line.strip() for line in section['content'].strip().split('\n') if line.strip()]
        for line in lines:
            para = Paragraph(line, korean_style)
            story.append(para)
            story.append(Spacer(1, 0.05*inch))

        story.append(Spacer(1, 0.2*inch))

    # 페이지 구분
    story.append(PageBreak())

    # 추가 페이지: 부록
    appendix_title = Paragraph("부록: 재무제표 상세", title_style)
    story.append(appendix_title)
    story.append(Spacer(1, 0.2*inch))

    financial_detail = """
    [손익계산서 요약]

    매출액: 5,000,000,000원
    매출원가: 3,000,000,000원
    매출총이익: 2,000,000,000원

    판매관리비: 1,200,000,000원
    - 급여: 600,000,000원
    - 임차료: 200,000,000원
    - 광고선전비: 150,000,000원
    - 기타: 250,000,000원

    영업이익: 800,000,000원
    영업외수익: 50,000,000원
    영업외비용: 30,000,000원
    법인세비용차감전순이익: 820,000,000원
    법인세비용: 220,000,000원
    당기순이익: 600,000,000원

    [대차대조표 요약]

    자산총계: 10,000,000,000원
    - 유동자산: 4,000,000,000원
    - 비유동자산: 6,000,000,000원

    부채총계: 4,000,000,000원
    - 유동부채: 2,000,000,000원
    - 비유동부채: 2,000,000,000원

    자본총계: 6,000,000,000원
    - 자본금: 1,000,000,000원
    - 이익잉여금: 5,000,000,000원
    """

    for line in financial_detail.strip().split('\n'):
        if line.strip():
            para = Paragraph(line.strip(), korean_style)
            story.append(para)
            story.append(Spacer(1, 0.05*inch))

    # PDF 생성
    try:
        doc.build(story)
        print(f"[OK] Sample PDF created: {output_path}")
        print(f"     File size: {output_path.stat().st_size / 1024:.1f} KB")
        return str(output_path)
    except Exception as e:
        print(f"[ERROR] PDF creation failed: {e}")
        raise


if __name__ == "__main__":
    create_sample_pdf()
