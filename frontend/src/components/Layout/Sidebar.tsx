/**
 * 사이드바 컴포넌트
 * NH농협은행 스타일의 네비게이션 사이드바
 */

import React from 'react';
import {
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Toolbar,
  Divider,
  Box,
  Typography,
} from '@mui/material';
import {
  Chat as ChatIcon,
  Description as DocumentIcon,
  Dashboard as DashboardIcon,
  Info as InfoIcon,
} from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';
import { nhColors } from '../../theme/nhTheme';

const DRAWER_WIDTH = 260;

interface MenuItem {
  text: string;
  icon: React.ReactNode;
  path: string;
}

const menuItems: MenuItem[] = [
  { text: '대화', icon: <ChatIcon />, path: '/' },
  { text: '문서 관리', icon: <DocumentIcon />, path: '/documents' },
  { text: '시스템 현황', icon: <DashboardIcon />, path: '/dashboard' },
  { text: '사용 안내', icon: <InfoIcon />, path: '/help' },
];

interface SidebarProps {
  open: boolean;
  onClose: () => void;
}

const Sidebar: React.FC<SidebarProps> = ({ open, onClose }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const handleNavigate = (path: string) => {
    navigate(path);
    onClose();
  };

  return (
    <Drawer
      variant="temporary"
      open={open}
      onClose={onClose}
      sx={{
        width: DRAWER_WIDTH,
        flexShrink: 0,
        '& .MuiDrawer-paper': {
          width: DRAWER_WIDTH,
          boxSizing: 'border-box',
        },
      }}
    >
      <Toolbar />

      <Box sx={{ p: 3, bgcolor: nhColors.backgroundGrey }}>
        <Typography variant="body2" color="text.secondary" gutterBottom>
          RAG 문서 검색 시스템
        </Typography>
        <Typography variant="h6" sx={{ fontWeight: 600, color: nhColors.primaryMain }}>
          Advanced v3.0
        </Typography>
      </Box>

      <Divider />

      <List sx={{ pt: 2 }}>
        {menuItems.map((item) => (
          <ListItem key={item.text} disablePadding>
            <ListItemButton
              onClick={() => handleNavigate(item.path)}
              selected={location.pathname === item.path}
              sx={{
                mx: 1,
                mb: 0.5,
                borderRadius: 2,
                '&.Mui-selected': {
                  bgcolor: `${nhColors.primaryMain}15`,
                  '&:hover': {
                    bgcolor: `${nhColors.primaryMain}25`,
                  },
                },
              }}
            >
              <ListItemIcon
                sx={{
                  color: location.pathname === item.path ? nhColors.primaryMain : 'inherit',
                  minWidth: 40,
                }}
              >
                {item.icon}
              </ListItemIcon>
              <ListItemText
                primary={item.text}
                primaryTypographyProps={{
                  fontWeight: location.pathname === item.path ? 600 : 400,
                  color: location.pathname === item.path ? nhColors.primaryMain : 'inherit',
                }}
              />
            </ListItemButton>
          </ListItem>
        ))}
      </List>

      <Box sx={{ flexGrow: 1 }} />

      <Divider />

      <Box sx={{ p: 2 }}>
        <Typography variant="caption" color="text.secondary">
          © 2025 NH농협은행
        </Typography>
      </Box>
    </Drawer>
  );
};

export default Sidebar;
export { DRAWER_WIDTH };
