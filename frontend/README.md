# RAG Document Search System - Frontend

NH농협은행 스타일의 React 기반 프론트엔드

## 기술 스택

### 프론트엔드
- **React 18** - UI 라이브러리
- **TypeScript** - 타입 안전성
- **Material-UI (MUI) v5** - UI 컴포넌트 라이브러리
- **React Router v6** - 라우팅
- **Axios** - HTTP 클라이언트
- **Recoil** - 상태 관리
- **Recharts** - 차트 라이브러리
- **React Markdown** - 마크다운 렌더링

### 백엔드
- **FastAPI** - Python 백엔드 프레임워워크
- **Uvicorn** - ASGI 서버

## 디자인 시스템 (NH농협은행 스타일)

### 색상 팔레트
```
Primary Blue: #0066B3   (메인 파란색)
Secondary Green: #00853E (농협 그린)
Accent Gold: #D4AF37    (강조 골드)
Background: #F5F7FA     (연한 회색 배경)
Text: #1A1A1A           (거의 검정)
Border: #E0E0E0         (테두리)
```

### 타이포그래피
- 한글: Noto Sans KR
- 영문/숫자: Roboto

### 디자인 원칙
- 신뢰감과 전문성
- 깔끔하고 명확한 계층 구조
- 넓은 여백과 카드 기반 레이아웃
- 일관된 아이콘 사용

## 프로젝트 구조

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/          # 재사용 가능한 컴포넌트
│   │   ├── Layout/
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── Footer.tsx
│   │   ├── Common/
│   │   │   ├── Button.tsx
│   │   │   ├── Card.tsx
│   │   │   └── Input.tsx
│   │   └── Chat/
│   │       ├── ChatMessage.tsx
│   │       ├── ChatInput.tsx
│   │       └── SourceCard.tsx
│   ├── pages/               # 페이지 컴포넌트
│   │   ├── ChatPage.tsx
│   │   ├── DocumentPage.tsx
│   │   ├── MonitorPage.tsx
│   │   └── SettingsPage.tsx
│   ├── services/            # API 서비스
│   │   └── api.ts
│   ├── state/               # Recoil 상태 관리
│   │   └── atoms.ts
│   ├── theme/               # MUI 테마 설정
│   │   └── nhTheme.ts
│   ├── types/               # TypeScript 타입
│   │   └── index.ts
│   ├── App.tsx
│   └── index.tsx
├── package.json
└── tsconfig.json
```

## 시작하기

### 설치
```bash
cd frontend
npm install
```

### 개발 서버 실행
```bash
npm start
```

### 빌드
```bash
npm run build
```

## API 엔드포인트

백엔드 FastAPI 서버: `http://localhost:8000`

- `POST /api/chat` - 채팅 질의
- `GET /api/documents` - 문서 목록 조회
- `POST /api/documents/upload` - 문서 업로드
- `DELETE /api/documents/{doc_id}` - 문서 삭제
- `GET /api/cache/stats` - 캐시 통계
- `DELETE /api/cache/clear` - 캐시 삭제
- `GET /api/system/stats` - 시스템 통계
