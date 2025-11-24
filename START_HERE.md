# 🚀 NH 농협은행 스타일 RAG 시스템 - 빠른 시작 가이드

## 실행 전 확인사항

✅ **필수 요구사항:**
- Python 3.11 (venv311 가상환경)
- Node.js 18+ (React 프론트엔드용)
- Ollama (LLM 서버)

## 1단계: 백엔드 시작

**배치 파일을 더블클릭하거나 명령 프롬프트에서 실행:**
```bash
start_backend.bat
```

**백엔드가 정상 실행되면 표시됩니다:**
```
========================================
[SUCCESS] Backend is starting!
========================================

  Backend API: http://localhost:8000
  API Docs:    http://localhost:8000/docs
```

✅ **자동으로 처리됩니다:**
- Ollama 자동 시작 및 확인
- qwen2.5:7b 모델 자동 다운로드
- FastAPI 의존성 자동 설치
- venv311 Python 환경 자동 사용

## 2단계: 프론트엔드 시작

**배치 파일을 더블클릭하거나 명령 프롬프트에서 실행:**
```bash
start_frontend.bat
```

✅ **자동으로 처리됩니다:**
- Node.js 설치 확인
- npm 패키지 자동 설치 (처음 실행 시)
- React 개발 서버 시작
- 브라우저 자동으로 열림 (http://localhost:3000)

## 간편 실행 (추천)

**두 서버를 한 번에 시작:**
```bash
start_all.bat
```

이 명령은 백엔드와 프론트엔드를 별도 창에서 동시에 시작합니다.

---

## 접속 정보

| 서비스 | URL | 설명 |
|--------|-----|------|
| **프론트엔드** | http://localhost:3000 | React 웹 인터페이스 |
| **백엔드 API** | http://localhost:8000 | FastAPI 서버 |
| **API 문서** | http://localhost:8000/docs | Swagger UI (자동 생성) |

---

## 사용 방법

### 1. 문서 업로드
1. 프론트엔드 접속: http://localhost:3000
2. 사이드바에서 "문서 관리" 클릭
3. "PDF 업로드" 버튼 클릭
4. PDF 파일 선택 → 자동 인덱싱

### 2. 질문하기
1. 사이드바에서 "대화" 클릭
2. 하단 입력창에 질문 입력
3. 전송 버튼 클릭 또는 Enter
4. AI가 문서 기반으로 답변 생성

### 3. 시스템 모니터링
1. 사이드바에서 "시스템 현황" 클릭
2. 문서 수, 캐시 통계 확인

---

## 문제 해결

### 백엔드가 시작되지 않는 경우

**증상:** `start_backend.bat` 실행 시 창이 바로 닫힘

**해결방법:**

1. **Ollama 확인**
   ```bash
   ollama list
   ```
   Ollama가 실행 중이 아니면 먼저 시작하세요.

2. **venv311 확인**
   - `C:\Users\hyeon\Desktop\projrct\251105\venv311` 폴더가 있는지 확인
   - 없으면 Python 3.11로 가상환경 생성:
     ```bash
     python -m venv venv311
     ```

3. **수동 실행으로 에러 확인**
   ```bash
   cd C:\Users\hyeon\Desktop\projrct\251105
   venv311\Scripts\python.exe backend_api.py
   ```
   에러 메시지를 확인하세요.

### 프론트엔드가 시작되지 않는 경우

**증상:** `start_frontend.bat` 실행 시 에러

**해결방법:**

1. **Node.js 확인**
   ```bash
   node --version
   npm --version
   ```
   Node.js 18 이상이 필요합니다.

2. **의존성 재설치**
   ```bash
   cd frontend
   rm -rf node_modules package-lock.json
   npm install
   ```

3. **포트 충돌**
   - 다른 프로그램이 3000번 포트를 사용 중일 수 있습니다
   - 포트 변경: `frontend/.env` 파일 생성 → `PORT=3001` 추가

### 백엔드는 되는데 프론트엔드에서 연결 안 되는 경우

**증상:** "서버에 연결할 수 없습니다" 에러

**해결방법:**

1. 백엔드가 실제로 실행 중인지 확인
   - 브라우저에서 http://localhost:8000/docs 접속
   - API 문서가 보이면 정상

2. CORS 문제 확인
   - `backend_api.py` 파일에서 CORS 설정 확인
   - 이미 설정되어 있으므로 문제 없음

---

## 기존 Gradio UI와 비교

| 기능 | Gradio (v2.0) | React (v3.0) | 실행 방법 |
|------|--------------|-------------|-----------|
| UI 스타일 | 기본 | NH농협은행 | - |
| 백엔드 | Gradio 내장 | FastAPI | `start_backend.bat` |
| 프론트엔드 | Gradio | React | `start_frontend.bat` |
| 포트 | 7860 | 3000 (프론트), 8000 (백엔드) | - |
| 시작 스크립트 | `start_rag.bat` | `start_all.bat` | 새로 만듦 |

**기존 Gradio UI는 여전히 사용 가능합니다:**
```bash
start_rag.bat
```

---

## 개발 모드

### 백엔드 개발
```bash
cd C:\Users\hyeon\Desktop\projrct\251105
venv311\Scripts\python.exe backend_api.py
```
- 파일 수정 시 자동 재시작 (`reload=True`)

### 프론트엔드 개발
```bash
cd frontend
npm start
```
- 파일 수정 시 자동 새로고침

---

## 프로덕션 빌드

### React 빌드
```bash
cd frontend
npm run build
```
- `frontend/build/` 폴더에 빌드 파일 생성

### 프로덕션 배포
자세한 내용은 `UPGRADE_GUIDE.md` 참고

---

## 추가 정보

- **상세 가이드:** `UPGRADE_GUIDE.md`
- **프론트엔드 README:** `frontend/README.md`
- **API 문서:** http://localhost:8000/docs (서버 실행 후)

---

## 요약

**1분 빠른 시작:**
```bash
# 1. 백엔드 시작 (별도 터미널)
start_backend.bat

# 2. 프론트엔드 시작 (별도 터미널)
start_frontend.bat

# 3. 브라우저에서 접속
http://localhost:3000
```

**또는 한 번에:**
```bash
start_all.bat
```

---

문제가 발생하면 에러 메시지를 복사해서 문의하세요! 🚀
