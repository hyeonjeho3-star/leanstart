/**
 * 메인 App 컴포넌트
 * 라우팅 및 테마 설정
 */

import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider, CssBaseline } from '@mui/material';
import nhTheme from './theme/nhTheme';
import MainLayout from './components/Layout/MainLayout';
import ChatPage from './pages/ChatPage';
import DocumentPage from './pages/DocumentPage';
import DashboardPage from './pages/DashboardPage';
import HelpPage from './pages/HelpPage';

const App: React.FC = () => {
  return (
    <ThemeProvider theme={nhTheme}>
      <CssBaseline />
      <Router>
        <MainLayout>
          <Routes>
            <Route path="/" element={<ChatPage />} />
            <Route path="/documents" element={<DocumentPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/help" element={<HelpPage />} />
          </Routes>
        </MainLayout>
      </Router>
    </ThemeProvider>
  );
};

export default App;
