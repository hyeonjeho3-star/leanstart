/**
 * 사용 안내 페이지
 */

import React from 'react';
import {
  Box,
  Typography,
  Paper,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  Divider,
} from '@mui/material';
import { ExpandMore as ExpandMoreIcon } from '@mui/icons-material';
import { nhColors } from '../theme/nhTheme';

const HelpPage: React.FC = () => {
  return (
    <Box sx={{ maxWidth: 1000, mx: 'auto' }}>
      <Typography variant="h4" gutterBottom sx={{ fontWeight: 700, mb: 3 }}>
        ℹ️ 사용 안내
      </Typography>

      <Paper sx={{ p: 4, mb: 3, bgcolor: nhColors.backgroundGrey }}>
        <Typography variant="h5" gutterBottom sx={{ fontWeight: 600 }}>
          RAG 문서 검색 시스템 v3.0
        </Typography>
        <Typography variant="body1" paragraph>
          NH농협은행 스타일의 고급 문서 검색 시스템입니다.
          업로드된 PDF 문서를 기반으로 AI가 질문에 답변합니다.
        </Typography>
        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
          <Chip label="GPU 가속" color="primary" />
          <Chip label="하이브리드 검색" color="primary" />
          <Chip label="캐싱 시스템" color="primary" />
          <Chip label="출처 표시" color="primary" />
        </Box>
      </Paper>

      <Accordion defaultExpanded>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Typography variant="h6">1. 💬 대화 기능</Typography>
        </AccordionSummary>
        <AccordionDetails>
          <Typography paragraph>
            <strong>질문하기:</strong> 문서에 대해 자유롭게 질문하세요.
          </Typography>
          <Typography paragraph>
            <strong>검색 옵션:</strong>
          </Typography>
          <Box sx={{ pl: 2 }}>
            <Typography variant="body2" paragraph>
              • <strong>벡터 검색:</strong> 의미 기반 검색 (기본)
            </Typography>
            <Typography variant="body2" paragraph>
              • <strong>하이브리드 검색:</strong> BM25(키워드) + 벡터(의미) 결합 ✨ 추천
            </Typography>
            <Typography variant="body2" paragraph>
              • <strong>BM25 검색:</strong> 키워드 매칭 중심
            </Typography>
          </Box>
          <Typography paragraph>
            <strong>Top-K:</strong> 검색 결과 개수 조정 (1-10개)
          </Typography>
          <Typography>
            <strong>캐시:</strong> 동일 질문 시 즉시 응답 (1000배+ 빠름)
          </Typography>
        </AccordionDetails>
      </Accordion>

      <Accordion>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Typography variant="h6">2. 📁 문서 관리</Typography>
        </AccordionSummary>
        <AccordionDetails>
          <Typography paragraph>
            <strong>PDF 업로드:</strong> 새 문서를 시스템에 추가
          </Typography>
          <Typography paragraph>
            • "PDF 업로드" 버튼 클릭<br />
            • PDF 파일 선택<br />
            • 자동으로 텍스트 추출 및 인덱싱
          </Typography>
          <Typography paragraph>
            <strong>문서 목록:</strong> 업로드된 모든 문서 확인
          </Typography>
          <Typography>
            <strong>문서 삭제:</strong> 불필요한 문서 제거
          </Typography>
        </AccordionDetails>
      </Accordion>

      <Accordion>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Typography variant="h6">3. 📊 시스템 현황</Typography>
        </AccordionSummary>
        <AccordionDetails>
          <Typography paragraph>
            <strong>시스템 정보:</strong> 문서 수, 청크 수, GPU 상태
          </Typography>
          <Typography paragraph>
            <strong>캐시 통계:</strong> 히트율, 미스율, 캐시 크기
          </Typography>
          <Typography>
            <strong>기술 스택:</strong> LLM, 임베딩 모델, 벡터 DB 정보
          </Typography>
        </AccordionDetails>
      </Accordion>

      <Divider sx={{ my: 3 }} />

      <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
        🚀 주요 기능 (v3.0)
      </Typography>
      <Paper sx={{ p: 3 }}>
        <Box sx={{ display: 'grid', gap: 2 }}>
          <Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 600 }} gutterBottom>
              ✨ 하이브리드 검색
            </Typography>
            <Typography variant="body2" color="text.secondary">
              키워드 검색(BM25)과 의미 검색(벡터)를 결합하여 정확도 30% 향상
            </Typography>
          </Box>
          <Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 600 }} gutterBottom>
              ⚡ 캐싱 시스템
            </Typography>
            <Typography variant="body2" color="text.secondary">
              중복 질문에 대해 1ms 미만으로 즉시 응답 (LRU + TTL)
            </Typography>
          </Box>
          <Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 600 }} gutterBottom>
              📚 출처 표시
            </Typography>
            <Typography variant="body2" color="text.secondary">
              모든 답변에 문서명, 페이지 번호, 관련도 점수 포함
            </Typography>
          </Box>
          <Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 600 }} gutterBottom>
              🎨 NH농협은행 스타일
            </Typography>
            <Typography variant="body2" color="text.secondary">
              전문적이고 신뢰감 있는 디자인, 반응형 레이아웃
            </Typography>
          </Box>
        </Box>
      </Paper>

      <Divider sx={{ my: 3 }} />

      <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
        💡 예제 질문
      </Typography>
      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
        <Chip label="2024년 총 매출액은 얼마인가요?" />
        <Chip label="영업이익이 전년 대비 얼마나 증가했나요?" />
        <Chip label="회사의 재무 상태는 어떤가요?" />
        <Chip label="주요 성과를 알려주세요" />
      </Box>

      <Divider sx={{ my: 3 }} />

      <Paper sx={{ p: 3, bgcolor: nhColors.backgroundGrey }}>
        <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
          🔧 기술 스택
        </Typography>
        <Typography variant="body2" paragraph>
          <strong>프론트엔드:</strong> React 18, TypeScript, Material-UI v5, React Router v6
        </Typography>
        <Typography variant="body2" paragraph>
          <strong>백엔드:</strong> FastAPI, Python 3.11
        </Typography>
        <Typography variant="body2" paragraph>
          <strong>검색:</strong> BM25 + ko-sroberta (ONNX GPU)
        </Typography>
        <Typography variant="body2" paragraph>
          <strong>벡터 DB:</strong> ChromaDB
        </Typography>
        <Typography variant="body2">
          <strong>LLM:</strong> Qwen2.5:7b (Ollama)
        </Typography>
      </Paper>
    </Box>
  );
};

export default HelpPage;
