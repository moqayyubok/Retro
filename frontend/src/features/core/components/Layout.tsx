import React from 'react';
import { Box } from '@mui/material';
import { Header } from './Header';
import { Footer } from './Footer';

interface LayoutProps {
  children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  return (
    <Box className="min-h-screen flex flex-col">
      <Header />
      <Box className="flex-1">
        {children}
      </Box>
      <Footer />
    </Box>
  );
};
