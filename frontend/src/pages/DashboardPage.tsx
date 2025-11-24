/**
 * 시스템 현황 대시보드
 * 시스템 통계 및 캐시 정보
 */

import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Button,
  Chip,
  Paper,
  Divider,
  Alert,
  CircularProgress,
} from '@mui/material';
import {
  Refresh as RefreshIcon,
  Delete as DeleteIcon,
  Storage as StorageIcon,
  Memory as MemoryIcon,
  Speed as SpeedIcon,
  CheckCircle as CheckIcon,
} from '@mui/icons-material';
import { systemAPI, cacheAPI } from '../services/api';
import { SystemStats, CacheStats } from '../types';
import { nhColors } from '../theme/nhTheme';

const DashboardPage: React.FC = () => {
  const [systemStats, setSystemStats] = useState<SystemStats | null>(null);
  const [cacheStats, setCacheStats] = useState<CacheStats | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // 데이터 로드
  const loadStats = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const [sys, cache] = await Promise.all([
        systemAPI.getStats(),
        cacheAPI.getStats(),
      ]);
      setSystemStats(sys);
      setCacheStats(cache);
    } catch (err: any) {
      setError(err.message || '통계 조회 실패');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadStats();
    const interval = setInterval(loadStats, 30000); // 30초마다 자동 새로고침
    return () => clearInterval(interval);
  }, []);

  // 캐시 삭제
  const handleClearCache = async () => {
    if (!window.confirm('정말로 캐시를 전체 삭제하시겠습니까?')) {
      return;
    }

    try {
      await cacheAPI.clearCache();
      setSuccess('✅ 캐시가 삭제되었습니다');
      await loadStats();
    } catch (err: any) {
      setError(err.message || '캐시 삭제 실패');
    }
  };

  if (isLoading && !systemStats) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: 400 }}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box sx={{ maxWidth: 1400, mx: 'auto' }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" sx={{ fontWeight: 700 }}>
          📊 시스템 현황
        </Typography>
        <Button variant="outlined" startIcon={<RefreshIcon />} onClick={loadStats}>
          새로고침
        </Button>
      </Box>

      {/* 알림 */}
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

      {/* 시스템 통계 */}
      {systemStats && (
        <>
          <Typography variant="h6" gutterBottom sx={{ mt: 3, mb: 2 }}>
            💻 시스템 정보
          </Typography>
          <Grid container spacing={2} sx={{ mb: 4 }}>
            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <StorageIcon sx={{ mr: 1, color: nhColors.primaryMain }} />
                    <Typography color="text.secondary" variant="body2">
                      저장된 문서
                    </Typography>
                  </Box>
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>
                    {systemStats.document_count}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <MemoryIcon sx={{ mr: 1, color: nhColors.secondaryMain }} />
                    <Typography color="text.secondary" variant="body2">
                      총 청크 수
                    </Typography>
                  </Box>
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>
                    {systemStats.chunk_count.toLocaleString()}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <SpeedIcon sx={{ mr: 1, color: nhColors.accentGold }} />
                    <Typography color="text.secondary" variant="body2">
                      GPU 가속
                    </Typography>
                  </Box>
                  <Typography variant="h6" sx={{ fontWeight: 600 }}>
                    {systemStats.gpu_provider}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={3}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <CheckIcon sx={{ mr: 1, color: nhColors.success }} />
                    <Typography color="text.secondary" variant="body2">
                      하이브리드 검색
                    </Typography>
                  </Box>
                  <Chip
                    label={systemStats.hybrid_search ? '활성화' : '비활성화'}
                    color={systemStats.hybrid_search ? 'success' : 'default'}
                    sx={{ mt: 1 }}
                  />
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          <Paper sx={{ p: 3, mb: 4 }}>
            <Typography variant="h6" gutterBottom>
              🔧 기술 스택
            </Typography>
            <Grid container spacing={2} sx={{ mt: 1 }}>
              <Grid item xs={12} sm={6}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', py: 1 }}>
                  <Typography color="text.secondary">LLM 모델:</Typography>
                  <Typography fontWeight={500}>{systemStats.llm_model}</Typography>
                </Box>
                <Divider />
                <Box sx={{ display: 'flex', justifyContent: 'space-between', py: 1 }}>
                  <Typography color="text.secondary">임베딩 모델:</Typography>
                  <Typography fontWeight={500}>{systemStats.embedding_model}</Typography>
                </Box>
                <Divider />
              </Grid>
              <Grid item xs={12} sm={6}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', py: 1 }}>
                  <Typography color="text.secondary">벡터 DB:</Typography>
                  <Typography fontWeight={500}>{systemStats.vector_db}</Typography>
                </Box>
                <Divider />
                <Box sx={{ display: 'flex', justifyContent: 'space-between', py: 1 }}>
                  <Typography color="text.secondary">GPU:</Typography>
                  <Typography fontWeight={500}>{systemStats.gpu_provider}</Typography>
                </Box>
              </Grid>
            </Grid>
          </Paper>
        </>
      )}

      {/* 캐시 통계 */}
      {cacheStats && (
        <>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="h6">💾 캐시 통계</Typography>
            <Button
              variant="outlined"
              color="error"
              startIcon={<DeleteIcon />}
              onClick={handleClearCache}
            >
              캐시 삭제
            </Button>
          </Box>

          <Grid container spacing={2}>
            <Grid item xs={12} sm={6} md={4}>
              <Card>
                <CardContent>
                  <Typography color="text.secondary" gutterBottom>
                    총 요청 수
                  </Typography>
                  <Typography variant="h5" sx={{ fontWeight: 700 }}>
                    {cacheStats.total_requests.toLocaleString()}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={4}>
              <Card>
                <CardContent>
                  <Typography color="text.secondary" gutterBottom>
                    캐시 히트율
                  </Typography>
                  <Typography
                    variant="h5"
                    sx={{ fontWeight: 700, color: nhColors.success }}
                  >
                    {(cacheStats.hit_rate * 100).toFixed(1)}%
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    {cacheStats.hits} / {cacheStats.total_requests}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={4}>
              <Card>
                <CardContent>
                  <Typography color="text.secondary" gutterBottom>
                    현재 캐시 크기
                  </Typography>
                  <Typography variant="h5" sx={{ fontWeight: 700 }}>
                    {cacheStats.current_size} / {cacheStats.max_size}
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    제거됨: {cacheStats.evictions}, 만료됨: {cacheStats.expired}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </>
      )}
    </Box>
  );
};

export default DashboardPage;
