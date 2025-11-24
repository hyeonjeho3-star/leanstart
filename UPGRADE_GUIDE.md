# NH농협은행 스타일 프론트엔드 업그레이드 가이드

## 개요

기존 Gradio 기반 UI를 **React + FastAPI** 기반의 전문적인 NH농협은행 스타일 UI로 업그레이드했습니다.

---

## 주요 변경사항

### 기술 스택

| 구분 | 기존 (v2.0) | 신규 (v3.0) |
|------|------------|------------|
| 프론트엔드 | Gradio | React 18 + TypeScript + Material-UI |
| 백엔드 | Gradio 내장 | FastAPI (RESTful API) |
| 상태 관리 | - | Recoil |
| 라우팅 | - | React Router v6 |
| 디자인 | Gradio 기본 테마 | NH농협은행 커스텀 테마 |

### 새로운 기능

1. **NH농협은행 브랜드 디자인**
   - 파란색 계열 (#0066B3) 메인 컬러
   - 전문적이고 신뢰감 있는 레이아웃
   - 반응형 디자인 (모바일 대응)

2. **향상된 사용자 경험**
   - 사이드바 네비게이션
   - 실시간 데이터 업데이트
   - 부드러운 애니메이션
   - 직관적인 UI/UX

3. **확장 가능한 아키텍처**
   - RESTful API 분리
   - 컴포넌트 기반 구조
   - TypeScript 타입 안전성

---

## 설치 가이드

### 1. 필수 요구사항

- **Node.js 18+** (프론트엔드)
- **Python 3.11+** (백엔드)
- **Ollama** (LLM 서버)
- **NVIDIA GPU** (선택사항, 성능 향상)

### 2. 프론트엔드 설치

```bash
cd frontend
npm install
```

### 3. 백엔드 의존성 추가

```bash
pip install fastapi uvicorn python-multipart
```

---

## 실행 방법

### 방법 1: 자동 시작 (권장)

```bash
start_all.bat
```

- 백엔드와 프론트엔드를 자동으로 별도 창에서 시작
- 브라우저가 자동으로 열림

### 방법 2: 수동 시작

**백엔드 (터미널 1):**
```bash
start_backend.bat
# 또는
python backend_api.py
```

**프론트엔드 (터미널 2):**
```bash
start_frontend.bat
# 또는
cd frontend && npm start
```

---

## 접속 정보

| 서비스 | URL | 설명 |
|--------|-----|------|
| 프론트엔드 | http://localhost:3000 | React 웹 인터페이스 |
| 백엔드 API | http://localhost:8000 | FastAPI 서버 |
| API 문서 | http://localhost:8000/docs | Swagger UI |

---

## 프로젝트 구조

```
251105/
├── backend_api.py              # FastAPI 백엔드 서버
├── frontend/                   # React 프론트엔드
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/         # 재사용 컴포넌트
│   │   │   └── Layout/
│   │   │       ├── Header.tsx
│   │   │       ├── Sidebar.tsx
│   │   │       └── MainLayout.tsx
│   │   ├── pages/              # 페이지
│   │   │   ├── ChatPage.tsx
│   │   │   ├── DocumentPage.tsx
│   │   │   ├── DashboardPage.tsx
│   │   │   └── HelpPage.tsx
│   │   ├── services/           # API 서비스
│   │   │   └── api.ts
│   │   ├── theme/              # MUI 테마
│   │   │   └── nhTheme.ts
│   │   ├── types/              # TypeScript 타입
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   └── index.tsx
│   ├── package.json
│   └── tsconfig.json
├── src/                        # Python 백엔드 로직
├── start_all.bat              # 전체 시작 스크립트
├── start_backend.bat          # 백엔드 시작
└── start_frontend.bat         # 프론트엔드 시작
```

---

## API 엔드포인트

### 채팅

- `POST /api/chat` - 질문 전송
- `POST /api/chat/clear` - 대화 히스토리 초기화

### 문서

- `GET /api/documents` - 문서 목록 조회
- `POST /api/documents/upload` - 문서 업로드
- `DELETE /api/documents/{doc_name}` - 문서 삭제

### 캐시

- `GET /api/cache/stats` - 캐시 통계
- `DELETE /api/cache/clear` - 캐시 삭제

### 시스템

- `GET /api/system/stats` - 시스템 통계

---

## 디자인 시스템

### 색상 팔레트

```typescript
Primary Blue: #0066B3    // 메인 파란색
Secondary Green: #00853E  // 농협 그린
Accent Gold: #D4AF37      // 강조 골드
Background: #F5F7FA       // 연한 회색 배경
Text: #1A1A1A            // 거의 검정
```

### 타이포그래피

- **한글:** Noto Sans KR
- **영문/숫자:** Roboto

---

## 주요 페이지

### 1. 대화 (/)

- RAG 기반 문서 검색 및 질의응답
- 검색 옵션 조정 (벡터/하이브리드/BM25)
- 출처 표시 및 마크다운 렌더링

### 2. 문서 관리 (/documents)

- PDF 업로드 및 인덱싱
- 문서 목록 조회
- 문서 삭제

### 3. 시스템 현황 (/dashboard)

- 시스템 통계 (문서 수, 청크 수, GPU)
- 캐시 통계 (히트율, 미스율)
- 실시간 모니터링

### 4. 사용 안내 (/help)

- 기능 설명
- 예제 질문
- 기술 스택 정보

---

## 개발 가이드

### 프론트엔드 개발

```bash
cd frontend
npm start           # 개발 서버
npm run build      # 프로덕션 빌드
npm test           # 테스트 실행
```

### 새로운 컴포넌트 추가

```typescript
// src/components/MyComponent.tsx
import React from 'react';
import { Box, Typography } from '@mui/material';
import { nhColors } from '../theme/nhTheme';

const MyComponent: React.FC = () => {
  return (
    <Box sx={{ p: 3, bgcolor: nhColors.backgroundGrey }}>
      <Typography variant="h6">My Component</Typography>
    </Box>
  );
};

export default MyComponent;
```

### API 호출

```typescript
import { chatAPI } from '../services/api';

const response = await chatAPI.sendMessage({
  message: "질문",
  search_type: "hybrid",
  use_cache: true,
  top_k: 3
});
```

---

## 프로덕션 배포

### 1. 프론트엔드 빌드

```bash
cd frontend
npm run build
```

빌드된 파일은 `frontend/build/` 디렉토리에 생성됩니다.

### 2. 백엔드 배포

```bash
# Uvicorn으로 프로덕션 실행
uvicorn backend_api:app --host 0.0.0.0 --port 8000 --workers 4
```

### 3. 정적 파일 서빙

FastAPI에서 React 빌드 파일을 서빙하도록 설정:

```python
from fastapi.staticfiles import StaticFiles

app.mount("/", StaticFiles(directory="frontend/build", html=True), name="static")
```

---

## 문제 해결

### 프론트엔드가 백엔드에 연결되지 않는 경우

1. 백엔드가 실행 중인지 확인: http://localhost:8000
2. `frontend/package.json`의 `proxy` 설정 확인
3. CORS 설정 확인 (`backend_api.py`)

### npm install 실패

```bash
# 캐시 삭제 후 재시도
npm cache clean --force
npm install
```

### 포트 충돌

- 백엔드 포트 변경: `backend_api.py`에서 `port=8000` 수정
- 프론트엔드 포트 변경: `.env` 파일에 `PORT=3001` 추가

---

## 마이그레이션 체크리스트

- [ ] Node.js 18+ 설치
- [ ] `npm install` 실행
- [ ] FastAPI 의존성 설치 (`pip install fastapi uvicorn`)
- [ ] 백엔드 실행 확인 (http://localhost:8000/docs)
- [ ] 프론트엔드 실행 확인 (http://localhost:3000)
- [ ] 기존 Gradio 앱 (`app_advanced.py`) 백업
- [ ] 문서 업로드 테스트
- [ ] 채팅 기능 테스트
- [ ] 캐시 기능 테스트

---

## 기존 Gradio 앱과의 비교

| 기능 | Gradio (v2.0) | React (v3.0) |
|------|--------------|-------------|
| 디자인 | 기본 테마 | NH농협은행 커스텀 |
| 반응형 | 제한적 | 완전 지원 |
| 확장성 | 낮음 | 높음 |
| 성능 | 보통 | 우수 |
| 개발 자유도 | 제한적 | 높음 |
| 배포 용이성 | 높음 | 보통 |

---

## 추가 기능 제안

향후 추가 가능한 기능:

1. **사용자 인증** - JWT 기반 로그인
2. **문서 미리보기** - PDF 뷰어 통합
3. **고급 검색 필터** - 날짜, 카테고리별 필터링
4. **대화 내보내기** - PDF/CSV 내보내기
5. **다크 모드** - 테마 전환 기능
6. **실시간 알림** - WebSocket 기반 알림
7. **다국어 지원** - i18n 적용

---

## 지원

문제가 발생하면 다음을 확인하세요:

1. 콘솔 로그 (브라우저 개발자 도구)
2. 백엔드 로그 (터미널)
3. API 문서 (http://localhost:8000/docs)

---

## 라이선스

© 2025 NH농협은행 스타일 RAG 문서 검색 시스템 v3.0
