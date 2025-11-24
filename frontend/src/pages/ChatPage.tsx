/**
 * 채팅 페이지
 * RAG 문서 검색 및 대화 인터페이스
 */

import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  Paper,
  TextField,
  Button,
  Typography,
  IconButton,
  Chip,
  Card,
  CardContent,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Checkbox,
  FormControlLabel,
  Slider,
  CircularProgress,
  Alert,
} from '@mui/material';
import {
  Send as SendIcon,
  Delete as DeleteIcon,
  ExpandMore as ExpandMoreIcon,
  Person as PersonIcon,
  SmartToy as BotIcon,
  Description as DocumentIcon,
} from '@mui/icons-material';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { chatAPI } from '../services/api';
import { ChatMessage, SearchOptions, DocumentSource } from '../types';
import { nhColors } from '../theme/nhTheme';

const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 검색 옵션
  const [searchOptions, setSearchOptions] = useState<SearchOptions>({
    searchType: 'hybrid',
    useCache: true,
    topK: 3,
  });

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // 자동 스크롤
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // 메시지 전송
  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      role: 'user',
      content: inputMessage,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);
    setError(null);

    try {
      const response = await chatAPI.sendMessage({
        message: inputMessage,
        search_type: searchOptions.searchType,
        use_cache: searchOptions.useCache,
        top_k: searchOptions.topK,
      });

      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.answer,
        timestamp: new Date(),
        sources: response.sources,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err: any) {
      setError(err.message || '오류가 발생했습니다');
    } finally {
      setIsLoading(false);
    }
  };

  // 대화 초기화
  const handleClearHistory = async () => {
    try {
      await chatAPI.clearHistory();
      setMessages([]);
      setError(null);
    } catch (err: any) {
      setError(err.message || '초기화 실패');
    }
  };

  // Enter 키로 전송
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <Box sx={{ maxWidth: 1400, mx: 'auto' }}>
      <Typography variant="h4" gutterBottom sx={{ fontWeight: 700, mb: 3 }}>
        💬 문서 검색 대화
      </Typography>

      {/* 검색 옵션 */}
      <Accordion sx={{ mb: 2 }}>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Typography variant="h6">🔧 검색 옵션</Typography>
        </AccordionSummary>
        <AccordionDetails>
          <Box sx={{ display: 'flex', gap: 3, flexWrap: 'wrap' }}>
            <FormControl sx={{ minWidth: 200 }}>
              <InputLabel>검색 방식</InputLabel>
              <Select
                value={searchOptions.searchType}
                label="검색 방식"
                onChange={(e) =>
                  setSearchOptions({
                    ...searchOptions,
                    searchType: e.target.value as any,
                  })
                }
              >
                <MenuItem value="vector">벡터 검색</MenuItem>
                <MenuItem value="hybrid">하이브리드 검색 (추천)</MenuItem>
                <MenuItem value="bm25">BM25 검색</MenuItem>
              </Select>
            </FormControl>

            <Box sx={{ minWidth: 250 }}>
              <Typography gutterBottom>검색 결과 개수 (Top-K): {searchOptions.topK}</Typography>
              <Slider
                value={searchOptions.topK}
                onChange={(_, value) =>
                  setSearchOptions({ ...searchOptions, topK: value as number })
                }
                min={1}
                max={10}
                marks
                valueLabelDisplay="auto"
              />
            </Box>

            <FormControlLabel
              control={
                <Checkbox
                  checked={searchOptions.useCache}
                  onChange={(e) =>
                    setSearchOptions({ ...searchOptions, useCache: e.target.checked })
                  }
                />
              }
              label="캐시 사용"
            />
          </Box>
        </AccordionDetails>
      </Accordion>

      {/* 에러 표시 */}
      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {/* 채팅 영역 */}
      <Paper
        elevation={2}
        sx={{
          height: 600,
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
        }}
      >
        {/* 메시지 리스트 */}
        <Box
          sx={{
            flexGrow: 1,
            overflow: 'auto',
            p: 3,
            bgcolor: nhColors.backgroundGrey,
          }}
        >
          {messages.length === 0 ? (
            <Box
              sx={{
                height: '100%',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'text.secondary',
              }}
            >
              <BotIcon sx={{ fontSize: 64, mb: 2, opacity: 0.5 }} />
              <Typography variant="h6" gutterBottom>
                문서에 대해 질문하세요
              </Typography>
              <Typography variant="body2">
                업로드된 문서를 기반으로 답변을 생성합니다
              </Typography>
            </Box>
          ) : (
            <>
              {messages.map((message, index) => (
                <MessageBubble key={index} message={message} />
              ))}
              {isLoading && (
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
                  <CircularProgress size={20} />
                  <Typography variant="body2" color="text.secondary">
                    답변 생성 중...
                  </Typography>
                </Box>
              )}
              <div ref={messagesEndRef} />
            </>
          )}
        </Box>

        {/* 입력 영역 */}
        <Box sx={{ p: 2, bgcolor: 'background.paper', borderTop: 1, borderColor: 'divider' }}>
          <Box sx={{ display: 'flex', gap: 1, mb: 1 }}>
            <TextField
              fullWidth
              multiline
              maxRows={4}
              placeholder="문서에 대해 질문하세요... (예: 2024년 매출액은 얼마인가요?)"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={isLoading}
              sx={{ bgcolor: 'background.default' }}
            />
            <Button
              variant="contained"
              onClick={handleSendMessage}
              disabled={!inputMessage.trim() || isLoading}
              sx={{ minWidth: 100 }}
              endIcon={<SendIcon />}
            >
              전송
            </Button>
          </Box>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Box sx={{ display: 'flex', gap: 1 }}>
              <Chip
                label={`${searchOptions.searchType.toUpperCase()} 검색`}
                size="small"
                color="primary"
                variant="outlined"
              />
              <Chip
                label={`Top-${searchOptions.topK}`}
                size="small"
                variant="outlined"
              />
              {searchOptions.useCache && (
                <Chip label="캐시 활성화" size="small" variant="outlined" />
              )}
            </Box>
            <IconButton onClick={handleClearHistory} size="small" color="error">
              <DeleteIcon />
            </IconButton>
          </Box>
        </Box>
      </Paper>

      {/* 예제 질문 */}
      <Box sx={{ mt: 3 }}>
        <Typography variant="subtitle2" gutterBottom color="text.secondary">
          예제 질문:
        </Typography>
        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
          {[
            '2024년 총 매출액은 얼마인가요?',
            '영업이익이 전년 대비 얼마나 증가했나요?',
            '회사의 주요 성과를 알려주세요',
            '재무제표를 요약해주세요',
          ].map((example, index) => (
            <Chip
              key={index}
              label={example}
              onClick={() => setInputMessage(example)}
              sx={{ cursor: 'pointer' }}
            />
          ))}
        </Box>
      </Box>
    </Box>
  );
};

// 메시지 버블 컴포넌트
const MessageBubble: React.FC<{ message: ChatMessage }> = ({ message }) => {
  const isUser = message.role === 'user';

  return (
    <Box
      sx={{
        display: 'flex',
        justifyContent: isUser ? 'flex-end' : 'flex-start',
        mb: 2,
      }}
    >
      <Box sx={{ maxWidth: '80%' }}>
        {!isUser && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
            <BotIcon sx={{ fontSize: 20, color: nhColors.primaryMain }} />
            <Typography variant="caption" color="text.secondary">
              AI 어시스턴트
            </Typography>
          </Box>
        )}

        <Paper
          elevation={1}
          sx={{
            p: 2,
            bgcolor: isUser ? nhColors.primaryMain : 'white',
            color: isUser ? 'white' : 'text.primary',
          }}
        >
          {isUser ? (
            <Typography variant="body1">{message.content}</Typography>
          ) : (
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
          )}
        </Paper>

        {/* 출처 표시 */}
        {!isUser && message.sources && message.sources.length > 0 && (
          <Box sx={{ mt: 1.5 }}>
            <Typography variant="caption" color="text.secondary" gutterBottom sx={{ fontSize: '0.7rem' }}>
              출처 ({message.sources.length}개)
            </Typography>
            {message.sources.map((source, idx) => (
              <SourceCard key={idx} source={source} />
            ))}
          </Box>
        )}

        {isUser && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 0.5, justifyContent: 'flex-end' }}>
            <Typography variant="caption" color="text.secondary">
              사용자
            </Typography>
            <PersonIcon sx={{ fontSize: 20, color: 'text.secondary' }} />
          </Box>
        )}
      </Box>
    </Box>
  );
};

// 출처 카드 컴포넌트
const SourceCard: React.FC<{ source: DocumentSource }> = ({ source }) => {
  const displayText = source.text || '';
  const truncatedText = displayText.length > 100
    ? displayText.substring(0, 100) + '...'
    : displayText;

  return (
    <Card sx={{ mt: 0.5, bgcolor: nhColors.backgroundGrey, boxShadow: 'none' }}>
      <CardContent sx={{ p: 1, '&:last-child': { pb: 1 } }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5, mb: 0.3 }}>
          <DocumentIcon sx={{ fontSize: 12, color: nhColors.primaryMain }} />
          <Typography variant="caption" sx={{ fontWeight: 500, fontSize: '0.7rem' }}>
            {source.file_name || 'Unknown'} (p.{source.page_number || 0})
          </Typography>
          <Chip
            label={`${((source.score || 0) * 100).toFixed(0)}%`}
            size="small"
            sx={{ height: 16, fontSize: '0.65rem' }}
          />
        </Box>
        <Typography
          variant="caption"
          color="text.secondary"
          sx={{
            display: 'block',
            fontSize: '0.65rem',
            lineHeight: 1.3,
            opacity: 0.8
          }}
        >
          {truncatedText || '텍스트 없음'}
        </Typography>
      </CardContent>
    </Card>
  );
};

export default ChatPage;
