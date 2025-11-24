/**
 * 문서 관리 페이지
 * PDF 업로드, 목록 조회, 삭제 기능
 */

import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Button,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  IconButton,
  Alert,
  CircularProgress,
  Chip,
  Card,
  CardContent,
  LinearProgress,
} from '@mui/material';
import {
  CloudUpload as UploadIcon,
  Delete as DeleteIcon,
  Refresh as RefreshIcon,
  Description as DocumentIcon,
} from '@mui/icons-material';
import { documentAPI } from '../services/api';
import { DocumentInfo } from '../types';
import { nhColors } from '../theme/nhTheme';

const DocumentPage: React.FC = () => {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // 문서 목록 로드
  const loadDocuments = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const docs = await documentAPI.getDocuments();
      setDocuments(docs);
    } catch (err: any) {
      setError(err.message || '문서 목록 조회 실패');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadDocuments();
  }, []);

  // 파일 업로드
  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (!file.name.endsWith('.pdf')) {
      setError('PDF 파일만 업로드 가능합니다');
      return;
    }

    setIsUploading(true);
    setError(null);
    setSuccess(null);

    try {
      const result = await documentAPI.uploadDocument(file);
      setSuccess(
        `✅ ${result.file_name} 업로드 완료! (${result.chunks_added}개 청크, ${result.time_taken.toFixed(2)}초)`
      );
      await loadDocuments();
    } catch (err: any) {
      setError(err.message || '업로드 실패');
    } finally {
      setIsUploading(false);
      event.target.value = ''; // 입력 초기화
    }
  };

  // 문서 삭제
  const handleDelete = async (docName: string) => {
    if (!window.confirm(`정말로 "${docName}"을(를) 삭제하시겠습니까?`)) {
      return;
    }

    setError(null);
    setSuccess(null);

    try {
      await documentAPI.deleteDocument(docName);
      setSuccess(`✅ ${docName} 삭제 완료`);
      await loadDocuments();
    } catch (err: any) {
      setError(err.message || '삭제 실패');
    }
  };

  const totalChunks = documents.reduce((sum, doc) => sum + doc.chunk_count, 0);

  return (
    <Box sx={{ maxWidth: 1400, mx: 'auto' }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" sx={{ fontWeight: 700 }}>
          📁 문서 관리
        </Typography>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={loadDocuments}
            disabled={isLoading}
          >
            새로고침
          </Button>
          <Button
            variant="contained"
            component="label"
            startIcon={<UploadIcon />}
            disabled={isUploading}
          >
            PDF 업로드
            <input type="file" hidden accept=".pdf" onChange={handleFileUpload} />
          </Button>
        </Box>
      </Box>

      {/* 통계 카드 */}
      <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 2, mb: 3 }}>
        <Card>
          <CardContent>
            <Typography color="text.secondary" gutterBottom>
              총 문서 수
            </Typography>
            <Typography variant="h4" sx={{ fontWeight: 700, color: nhColors.primaryMain }}>
              {documents.length}
            </Typography>
          </CardContent>
        </Card>
        <Card>
          <CardContent>
            <Typography color="text.secondary" gutterBottom>
              총 청크 수
            </Typography>
            <Typography variant="h4" sx={{ fontWeight: 700, color: nhColors.secondaryMain }}>
              {totalChunks.toLocaleString()}
            </Typography>
          </CardContent>
        </Card>
      </Box>

      {/* 알림 메시지 */}
      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}
      {success && (
        <Alert severity="success" sx={{ mb: 2 }} onClose={() => setSuccess(null)}>
          {success}
        </Alert>
      )}
      {isUploading && (
        <Box sx={{ mb: 2 }}>
          <Alert severity="info" icon={<CircularProgress size={20} />}>
            업로드 중... 잠시만 기다려주세요.
          </Alert>
          <LinearProgress sx={{ mt: 1 }} />
        </Box>
      )}

      {/* 문서 목록 테이블 */}
      <TableContainer component={Paper} elevation={2}>
        <Table>
          <TableHead>
            <TableRow sx={{ bgcolor: nhColors.backgroundGrey }}>
              <TableCell sx={{ fontWeight: 600 }}>문서명</TableCell>
              <TableCell align="center" sx={{ fontWeight: 600 }}>
                청크 수
              </TableCell>
              <TableCell align="center" sx={{ fontWeight: 600 }}>
                업로드 시간
              </TableCell>
              <TableCell align="center" sx={{ fontWeight: 600 }}>
                작업
              </TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {isLoading ? (
              <TableRow>
                <TableCell colSpan={4} align="center" sx={{ py: 5 }}>
                  <CircularProgress />
                </TableCell>
              </TableRow>
            ) : documents.length === 0 ? (
              <TableRow>
                <TableCell colSpan={4} align="center" sx={{ py: 5 }}>
                  <DocumentIcon sx={{ fontSize: 48, color: 'text.disabled', mb: 1 }} />
                  <Typography color="text.secondary">업로드된 문서가 없습니다</Typography>
                  <Typography variant="caption" color="text.secondary">
                    PDF 파일을 업로드하여 시작하세요
                  </Typography>
                </TableCell>
              </TableRow>
            ) : (
              documents.map((doc, index) => (
                <TableRow
                  key={index}
                  sx={{
                    '&:hover': { bgcolor: nhColors.backgroundGrey },
                  }}
                >
                  <TableCell>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <DocumentIcon sx={{ color: nhColors.primaryMain }} />
                      <Typography variant="body2">{doc.file_name}</Typography>
                    </Box>
                  </TableCell>
                  <TableCell align="center">
                    <Chip label={doc.chunk_count.toLocaleString()} size="small" />
                  </TableCell>
                  <TableCell align="center">
                    <Typography variant="caption">{doc.upload_time}</Typography>
                  </TableCell>
                  <TableCell align="center">
                    <IconButton
                      color="error"
                      onClick={() => handleDelete(doc.file_name)}
                      size="small"
                    >
                      <DeleteIcon />
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );
};

export default DocumentPage;
