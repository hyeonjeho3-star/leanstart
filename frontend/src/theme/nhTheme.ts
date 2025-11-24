/**
 * NH농협은행 스타일 MUI 테마
 * 브랜드 컬러와 디자인 시스템 정의
 */

import { createTheme } from '@mui/material/styles';

// NH농협은행 브랜드 컬러
const nhColors = {
  // Primary - 파란색 계열
  primaryMain: '#0066B3',
  primaryLight: '#3385C4',
  primaryDark: '#004A85',

  // Secondary - 농협 그린
  secondaryMain: '#00853E',
  secondaryLight: '#33A066',
  secondaryDark: '#00602C',

  // Accent - 골드
  accentGold: '#D4AF37',
  accentOrange: '#FF8C00',

  // Background
  backgroundDefault: '#F5F7FA',
  backgroundPaper: '#FFFFFF',
  backgroundGrey: '#FAFBFC',

  // Text
  textPrimary: '#1A1A1A',
  textSecondary: '#666666',
  textDisabled: '#AAAAAA',

  // Border
  border: '#E0E0E0',
  borderLight: '#F0F0F0',

  // Status
  success: '#4CAF50',
  warning: '#FF9800',
  error: '#F44336',
  info: '#2196F3',
};

// MUI 테마 생성
const nhTheme = createTheme({
  palette: {
    primary: {
      main: nhColors.primaryMain,
      light: nhColors.primaryLight,
      dark: nhColors.primaryDark,
      contrastText: '#FFFFFF',
    },
    secondary: {
      main: nhColors.secondaryMain,
      light: nhColors.secondaryLight,
      dark: nhColors.secondaryDark,
      contrastText: '#FFFFFF',
    },
    background: {
      default: nhColors.backgroundDefault,
      paper: nhColors.backgroundPaper,
    },
    text: {
      primary: nhColors.textPrimary,
      secondary: nhColors.textSecondary,
      disabled: nhColors.textDisabled,
    },
    success: {
      main: nhColors.success,
    },
    warning: {
      main: nhColors.warning,
    },
    error: {
      main: nhColors.error,
    },
    info: {
      main: nhColors.info,
    },
    divider: nhColors.border,
  },

  typography: {
    fontFamily: [
      'Noto Sans KR',
      'Roboto',
      '-apple-system',
      'BlinkMacSystemFont',
      '"Segoe UI"',
      'Arial',
      'sans-serif',
    ].join(','),
    h1: {
      fontSize: '2.5rem',
      fontWeight: 700,
      color: nhColors.textPrimary,
    },
    h2: {
      fontSize: '2rem',
      fontWeight: 700,
      color: nhColors.textPrimary,
    },
    h3: {
      fontSize: '1.75rem',
      fontWeight: 600,
      color: nhColors.textPrimary,
    },
    h4: {
      fontSize: '1.5rem',
      fontWeight: 600,
      color: nhColors.textPrimary,
    },
    h5: {
      fontSize: '1.25rem',
      fontWeight: 500,
      color: nhColors.textPrimary,
    },
    h6: {
      fontSize: '1rem',
      fontWeight: 500,
      color: nhColors.textPrimary,
    },
    body1: {
      fontSize: '1rem',
      color: nhColors.textPrimary,
    },
    body2: {
      fontSize: '0.875rem',
      color: nhColors.textSecondary,
    },
    button: {
      textTransform: 'none',
      fontWeight: 500,
    },
  },

  shape: {
    borderRadius: 8,
  },

  shadows: [
    'none',
    '0px 2px 4px rgba(0, 0, 0, 0.05)',
    '0px 4px 8px rgba(0, 0, 0, 0.08)',
    '0px 8px 16px rgba(0, 0, 0, 0.10)',
    '0px 12px 24px rgba(0, 0, 0, 0.12)',
    '0px 16px 32px rgba(0, 0, 0, 0.14)',
    '0px 20px 40px rgba(0, 0, 0, 0.16)',
    ...Array(18).fill('none'),
  ] as any,

  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          padding: '10px 24px',
          fontSize: '1rem',
          fontWeight: 500,
          boxShadow: 'none',
          '&:hover': {
            boxShadow: '0px 4px 8px rgba(0, 0, 0, 0.12)',
          },
        },
        contained: {
          '&:hover': {
            boxShadow: '0px 4px 8px rgba(0, 0, 0, 0.15)',
          },
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          boxShadow: '0px 2px 8px rgba(0, 0, 0, 0.08)',
          border: `1px solid ${nhColors.borderLight}`,
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
        },
        elevation1: {
          boxShadow: '0px 2px 4px rgba(0, 0, 0, 0.05)',
        },
        elevation2: {
          boxShadow: '0px 4px 8px rgba(0, 0, 0, 0.08)',
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            borderRadius: 8,
            '&:hover fieldset': {
              borderColor: nhColors.primaryLight,
            },
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 6,
          fontWeight: 500,
        },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        root: {
          boxShadow: '0px 2px 8px rgba(0, 0, 0, 0.08)',
        },
      },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: {
          borderRight: `1px solid ${nhColors.borderLight}`,
          boxShadow: 'none',
        },
      },
    },
  },
});

export default nhTheme;
export { nhColors };
