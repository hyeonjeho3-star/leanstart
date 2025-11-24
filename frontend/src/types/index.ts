/**
 * TypeScript 타입 정의
 */

// 채팅 메시지
export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: DocumentSource[];
}

// 문서 출처
export interface DocumentSource {
  file_name: string;
  page_number: number;
  text: string;
  score: number;
  chunk_id: string;
}

// 채팅 요청
export interface ChatRequest {
  message: string;
  search_type: 'vector' | 'hybrid' | 'bm25';
  use_cache: boolean;
  top_k: number;
}

// 채팅 응답
export interface ChatResponse {
  answer: string;
  sources: DocumentSource[];
  search_time: number;
  cache_hit: boolean;
  search_type: string;
}

// 문서 정보
export interface DocumentInfo {
  file_name: string;
  chunk_count: number;
  upload_time: string;
}

// 시스템 통계
export interface SystemStats {
  document_count: number;
  chunk_count: number;
  gpu_provider: string;
  llm_model: string;
  embedding_model: string;
  vector_db: string;
  hybrid_search: boolean;
}

// 캐시 통계
export interface CacheStats {
  total_requests: number;
  hits: number;
  misses: number;
  hit_rate: number;
  current_size: number;
  max_size: number;
  evictions: number;
  expired: number;
}

// 검색 옵션
export interface SearchOptions {
  searchType: 'vector' | 'hybrid' | 'bm25';
  useCache: boolean;
  topK: number;
}

// 업로드 응답
export interface UploadResponse {
  success: boolean;
  file_name: string;
  chunks_added: number;
  time_taken: number;
  embedding_time: number;
  before_count: number;
  after_count: number;
  timestamp: string;
}
