"""
FastAPI Backend for RAG Document Search System
NH농협은행 스타일 프론트엔드를 위한 RESTful API

Author: RAG Document Search System
Date: 2025-11-24
Version: 3.0 (React Frontend)
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime
import sys
import time
import shutil

# src 경로 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.document_indexer import DocumentIndexer
from src.search_engine import SearchEngine
from src.hybrid_search import HybridSearch
from src.llm_client import LLMClient
from src.rag_system import RAGSystem
from src.cache_manager import CacheManager

# FastAPI 앱 생성
app = FastAPI(
    title="RAG Document Search API",
    description="NH농협은행 스타일 문서 검색 시스템 API",
    version="3.0"
)

# CORS 설정 (React 프론트엔드 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React 개발 서버
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 전역 변수
rag_system: Optional[RAGSystem] = None
indexer_global: Optional[DocumentIndexer] = None
search_engine_vector: Optional[SearchEngine] = None
search_engine_hybrid: Optional[HybridSearch] = None
cache_manager: Optional[CacheManager] = None


# Pydantic 모델 정의
class ChatRequest(BaseModel):
    message: str
    search_type: str = "hybrid"  # "vector", "hybrid", "bm25"
    use_cache: bool = True
    top_k: int = 3


class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    search_time: float
    cache_hit: bool
    search_type: str


class DocumentInfo(BaseModel):
    file_name: str
    chunk_count: int
    upload_time: str


class SystemStats(BaseModel):
    document_count: int
    chunk_count: int
    gpu_provider: str
    llm_model: str
    embedding_model: str
    vector_db: str
    hybrid_search: bool


class CacheStats(BaseModel):
    total_requests: int
    hits: int
    misses: int
    hit_rate: float
    current_size: int
    max_size: int
    evictions: int
    expired: int


@app.on_event("startup")
async def startup_event():
    """서버 시작 시 RAG 시스템 초기화"""
    global rag_system, indexer_global, search_engine_vector, search_engine_hybrid, cache_manager

    print("=" * 70)
    print(" FastAPI 백엔드 서버 시작 (React Frontend)")
    print("=" * 70)

    # 1. 인덱서 생성
    print("\n[1/5] 인덱서 생성...")
    indexer = DocumentIndexer(
        collection_name="rag_documents",
        persist_directory="data/vector_db",
        use_gpu=True
    )
    print(f"  Stored chunks: {indexer.vector_store.count()}")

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

    # 5. RAG 시스템 생성
    print("\n[5/5] RAG 시스템 생성...")
    rag_system = RAGSystem(
        search_engine=search_engine_hybrid,  # 기본은 하이브리드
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
    print(" RAG System Initialized!")
    print(" FastAPI Server: http://localhost:8000")
    print(" API Docs: http://localhost:8000/docs")
    print("=" * 70)


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "RAG Document Search API",
        "version": "3.0",
        "docs": "/docs"
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """채팅 질의 처리"""
    if rag_system is None:
        raise HTTPException(status_code=503, detail="시스템이 초기화되지 않았습니다")

    try:
        start_time = time.time()
        cache_hit = False

        # 1. 캐시 확인
        if request.use_cache:
            cached_result = cache_manager.get(request.message)
            if cached_result is not None:
                elapsed = time.time() - start_time
                return ChatResponse(
                    answer=cached_result.get('formatted_answer', cached_result['answer']),
                    sources=cached_result.get('sources', []),
                    search_time=elapsed,
                    cache_hit=True,
                    search_type=request.search_type
                )

        # 2. 검색 엔진 선택
        if request.search_type == "hybrid":
            rag_system.search_engine = search_engine_hybrid
        elif request.search_type == "vector":
            rag_system.search_engine = search_engine_vector
        elif request.search_type == "bm25":
            rag_system.search_engine = HybridSearch(
                vector_store=indexer_global.vector_store,
                embedder=indexer_global.embedder,
                vector_weight=0.0,
                bm25_weight=1.0,
                default_top_k=request.top_k
            )

        # 3. top_k 설정
        rag_system.top_k = request.top_k

        # 4. RAG 쿼리 실행
        result = rag_system.query(request.message, use_history=True, stream=False)

        elapsed = time.time() - start_time

        # 5. 캐시에 저장
        if request.use_cache:
            cache_manager.set(request.message, result)

        return ChatResponse(
            answer=result.get('formatted_answer', result['answer']),
            sources=result.get('sources', []),
            search_time=elapsed,
            cache_hit=cache_hit,
            search_type=request.search_type
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"쿼리 처리 중 오류: {str(e)}")


@app.get("/api/documents", response_model=List[DocumentInfo])
async def get_documents():
    """업로드된 문서 목록 조회"""
    if indexer_global is None:
        raise HTTPException(status_code=503, detail="시스템이 초기화되지 않았습니다")

    try:
        all_docs = indexer_global.vector_store.collection.get()

        if not all_docs or not all_docs['metadatas']:
            return []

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

        # 리스트로 변환
        result = []
        for file_name, info in doc_info.items():
            result.append(DocumentInfo(
                file_name=file_name,
                chunk_count=info['count'],
                upload_time=info['timestamp']
            ))

        return sorted(result, key=lambda x: x.chunk_count, reverse=True)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"문서 목록 조회 실패: {str(e)}")


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """PDF 문서 업로드 및 인덱싱"""
    if indexer_global is None:
        raise HTTPException(status_code=503, detail="시스템이 초기화되지 않았습니다")

    # PDF 파일 검증
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="PDF 파일만 업로드 가능합니다")

    try:
        # 임시 파일로 저장
        temp_dir = Path("data/temp")
        temp_dir.mkdir(parents=True, exist_ok=True)
        temp_file_path = temp_dir / file.filename

        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 인덱싱
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        before_count = indexer_global.vector_store.count()

        result = indexer_global.index_pdf(
            str(temp_file_path),
            metadata={
                "source": "upload",
                "uploaded_file": file.filename,
                "timestamp": timestamp
            }
        )

        after_count = indexer_global.vector_store.count()

        # 하이브리드 검색 엔진 BM25 인덱스 재생성
        if search_engine_hybrid:
            search_engine_hybrid.rebuild_index()

        # 임시 파일 삭제
        temp_file_path.unlink()

        return {
            "success": True,
            "file_name": file.filename,
            "chunks_added": result['chunks_added'],
            "time_taken": result['time_taken'],
            "embedding_time": result['embedding_time'],
            "before_count": before_count,
            "after_count": after_count,
            "timestamp": timestamp
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"업로드 실패: {str(e)}")


@app.delete("/api/documents/{doc_name}")
async def delete_document(doc_name: str):
    """문서 삭제"""
    if indexer_global is None:
        raise HTTPException(status_code=503, detail="시스템이 초기화되지 않았습니다")

    try:
        # 해당 문서의 모든 청크 찾기
        all_docs = indexer_global.vector_store.collection.get()

        doc_ids_to_delete = []
        for i, metadata in enumerate(all_docs['metadatas']):
            if metadata.get('file_name') == doc_name:
                doc_ids_to_delete.append(all_docs['ids'][i])

        if not doc_ids_to_delete:
            raise HTTPException(status_code=404, detail=f"문서 '{doc_name}'을 찾을 수 없습니다")

        # 삭제
        indexer_global.vector_store.collection.delete(ids=doc_ids_to_delete)

        # 하이브리드 검색 엔진 BM25 인덱스 재생성
        if search_engine_hybrid:
            search_engine_hybrid.rebuild_index()

        return {
            "success": True,
            "doc_name": doc_name,
            "chunks_deleted": len(doc_ids_to_delete)
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"삭제 실패: {str(e)}")


@app.get("/api/cache/stats", response_model=CacheStats)
async def get_cache_stats():
    """캐시 통계 조회"""
    if cache_manager is None:
        raise HTTPException(status_code=503, detail="캐시 매니저가 초기화되지 않았습니다")

    stats = cache_manager.get_stats()
    return CacheStats(**stats)


@app.delete("/api/cache/clear")
async def clear_cache():
    """캐시 전체 삭제"""
    if cache_manager is None:
        raise HTTPException(status_code=503, detail="캐시 매니저가 초기화되지 않았습니다")

    cache_manager.clear()
    cache_manager.reset_stats()

    return {"success": True, "message": "캐시가 삭제되었습니다"}


@app.get("/api/system/stats", response_model=SystemStats)
async def get_system_stats():
    """시스템 통계 조회"""
    if indexer_global is None:
        raise HTTPException(status_code=503, detail="시스템이 초기화되지 않았습니다")

    try:
        chunk_count = indexer_global.vector_store.count()
        gpu_provider = indexer_global.embedder.get_model_info()['active_provider']

        # 문서 수 계산
        all_docs = indexer_global.vector_store.collection.get()
        doc_names = set()
        if all_docs and all_docs['metadatas']:
            for metadata in all_docs['metadatas']:
                doc_names.add(metadata.get('file_name', 'Unknown'))

        return SystemStats(
            document_count=len(doc_names),
            chunk_count=chunk_count,
            gpu_provider=gpu_provider,
            llm_model="qwen2.5:7b",
            embedding_model="ko-sroberta (ONNX)",
            vector_db="ChromaDB",
            hybrid_search=True
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"통계 조회 실패: {str(e)}")


@app.post("/api/chat/clear")
async def clear_conversation():
    """대화 히스토리 초기화"""
    if rag_system is None:
        raise HTTPException(status_code=503, detail="시스템이 초기화되지 않았습니다")

    rag_system.clear_history()
    return {"success": True, "message": "대화 히스토리가 초기화되었습니다"}


if __name__ == "__main__":
    import uvicorn

    print("\n" + "=" * 70)
    print(" RAG Document Search API Server Starting")
    print("=" * 70)
    print("\nBackend: http://localhost:8000")
    print("API Docs: http://localhost:8000/docs")
    print("React Frontend: http://localhost:3000")
    print("\n" + "=" * 70 + "\n")

    uvicorn.run(
        "backend_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
