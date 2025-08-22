import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AppBar,
  Toolbar,
  Typography,
  Button,
  Box,
  Avatar,
  Menu,
  MenuItem,
  IconButton,
  useTheme,
  useMediaQuery,
} from '@mui/material';
import {
  Menu as MenuIcon,
  Dashboard as DashboardIcon,
  Person as PersonIcon,
  Logout as LogoutIcon,
} from '@mui/icons-material';
import { useAuth } from '../../auth';

export const Header: React.FC = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const [mobileMenuAnchor, setMobileMenuAnchor] = useState<null | HTMLElement>(null);

  const handleUserMenuOpen = (event: React.MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };

  const handleUserMenuClose = () => {
    setAnchorEl(null);
  };

  const handleMobileMenuOpen = (event: React.MouseEvent<HTMLElement>) => {
    setMobileMenuAnchor(event.currentTarget);
  };

  const handleMobileMenuClose = () => {
    setMobileMenuAnchor(null);
  };

  const handleLogout = () => {
    logout();
    handleUserMenuClose();
    handleMobileMenuClose();
  };

  return (
    <AppBar position="static" className="bg-white shadow-sm">
      <Toolbar className="px-4">
        {/* Logo/Brand */}
        <Typography
          variant="h6"
          component="div"
          className="flex-1 font-bold text-blue-600 cursor-pointer"
        >
          Retrospective
        </Typography>

        {/* Desktop Navigation */}
        {!isMobile && (
          <Box className="flex items-center space-x-4">
            <Button
              color="inherit"
              className="text-gray-700 hover:text-blue-600"
              startIcon={<DashboardIcon />}
            >
              Dashboard
            </Button>
            <Button
              color="inherit"
              className="text-gray-700 hover:text-blue-600"
            >
              Boards
            </Button>
            <Button
              color="inherit"
              className="text-gray-700 hover:text-blue-600"
            >
              Teams
            </Button>
          </Box>
        )}

        {/* User Menu */}
        {user ? (
          <Box className="flex items-center space-x-2">
            {isMobile && (
              <IconButton
                color="inherit"
                onClick={handleMobileMenuOpen}
                className="text-gray-700"
              >
                <MenuIcon />
              </IconButton>
            )}
            
            <Button
              onClick={handleUserMenuOpen}
              className="text-gray-700 hover:text-blue-600"
              startIcon={
                <Avatar className="w-8 h-8 bg-blue-500 text-sm">
                  {user.first_name.charAt(0)}
                </Avatar>
              }
            >
              {!isMobile && (
                <span className="ml-2">{user.first_name}</span>
              )}
            </Button>

            {/* User Dropdown Menu */}
            <Menu
              anchorEl={anchorEl}
              open={Boolean(anchorEl)}
              onClose={handleUserMenuClose}
              className="mt-2"
            >
              <MenuItem onClick={handleUserMenuClose}>
                <PersonIcon className="mr-2" />
                Profile
              </MenuItem>
              <MenuItem onClick={handleLogout}>
                <LogoutIcon className="mr-2" />
                Logout
              </MenuItem>
            </Menu>

            {/* Mobile Menu */}
            <Menu
              anchorEl={mobileMenuAnchor}
              open={Boolean(mobileMenuAnchor)}
              onClose={handleMobileMenuClose}
              className="mt-2"
            >
              <MenuItem onClick={handleMobileMenuClose}>
                <DashboardIcon className="mr-2" />
                Dashboard
              </MenuItem>
              <MenuItem onClick={handleMobileMenuClose}>
                Boards
              </MenuItem>
              <MenuItem onClick={handleMobileMenuClose}>
                Teams
              </MenuItem>
              <MenuItem onClick={handleLogout}>
                <LogoutIcon className="mr-2" />
                Logout
              </MenuItem>
            </Menu>
          </Box>
        ) : (
          <Box className="flex items-center space-x-2">
            <Button
              variant="outlined"
              color="primary"
              className="border-blue-600 text-blue-600 hover:bg-blue-50"
              onClick={() => navigate('/login')}
            >
              Login
            </Button>
            <Button
              variant="contained"
              color="primary"
              className="bg-blue-600 hover:bg-blue-700"
              onClick={() => navigate('/register')}
            >
              Sign Up
            </Button>
          </Box>
        )}
      </Toolbar>
    </AppBar>
  );
};
