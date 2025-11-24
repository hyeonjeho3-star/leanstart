/**
 * API 서비스
 * FastAPI 백엔드와 통신
 */

import axios from 'axios';
import {
  ChatRequest,
  ChatResponse,
  DocumentInfo,
  SystemStats,
  CacheStats,
  UploadResponse,
} from '../types';

// Axios 인스턴스 생성
const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// 채팅 API
export const chatAPI = {
  // 질문 전송
  sendMessage: async (request: ChatRequest): Promise<ChatResponse> => {
    const response = await api.post<ChatResponse>('/chat', request);
    return response.data;
  },

  // 대화 히스토리 삭제
  clearHistory: async (): Promise<void> => {
    await api.post('/chat/clear');
  },
};

// 문서 API
export const documentAPI = {
  // 문서 목록 조회
  getDocuments: async (): Promise<DocumentInfo[]> => {
    const response = await api.get<DocumentInfo[]>('/documents');
    return response.data;
  },

  // 문서 업로드
  uploadDocument: async (file: File): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await api.post<UploadResponse>('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // 문서 삭제
  deleteDocument: async (docName: string): Promise<void> => {
    await api.delete(`/documents/${encodeURIComponent(docName)}`);
  },
};

// 캐시 API
export const cacheAPI = {
  // 캐시 통계 조회
  getStats: async (): Promise<CacheStats> => {
    const response = await api.get<CacheStats>('/cache/stats');
    return response.data;
  },

  // 캐시 전체 삭제
  clearCache: async (): Promise<void> => {
    await api.delete('/cache/clear');
  },
};

// 시스템 API
export const systemAPI = {
  // 시스템 통계 조회
  getStats: async (): Promise<SystemStats> => {
    const response = await api.get<SystemStats>('/system/stats');
    return response.data;
  },
};

// 에러 핸들링
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      // 서버 응답 에러
      console.error('API Error:', error.response.data);
      throw new Error(error.response.data.detail || '서버 오류가 발생했습니다');
    } else if (error.request) {
      // 요청 전송 실패
      console.error('Network Error:', error.request);
      throw new Error('서버에 연결할 수 없습니다');
    } else {
      // 기타 에러
      console.error('Error:', error.message);
      throw new Error(error.message);
    }
  }
);

export default api;
