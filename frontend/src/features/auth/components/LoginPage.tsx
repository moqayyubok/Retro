import React, { useState } from 'react';
import {
  Container,
  Paper,
  Typography,
  TextField,
  Button,
  Box,
  Link,
  Alert,
  CircularProgress,
} from '@mui/material';
import { useForm } from 'react-hook-form';
import { useAuth } from '../';
import { LoginCredentials } from '../types';

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const [error, setError] = useState<string>('');
  const [isLoading, setIsLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginCredentials>();

  const onSubmit = async (data: LoginCredentials) => {
    try {
      setIsLoading(true);
      setError('');
      await login(data);
      // Redirect will be handled by auth context
    } catch (error: any) {
      setError(error.response?.data?.message || 'Login failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Container maxWidth="sm" className="py-16">
      <Paper className="p-8 shadow-lg">
        <Box className="text-center mb-8">
          <Typography variant="h4" className="font-bold text-gray-800 mb-2">
            Welcome Back
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Sign in to your Retrospective account
          </Typography>
        </Box>

        {error && (
          <Alert severity="error" className="mb-4">
            {error}
          </Alert>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          <TextField
            {...register('username', {
              required: 'Username is required',
            })}
            label="Username"
            variant="outlined"
            fullWidth
            error={!!errors.username}
            helperText={errors.username?.message}
            disabled={isLoading}
          />

          <TextField
            {...register('password', {
              required: 'Password is required',
              minLength: {
                value: 8,
                message: 'Password must be at least 8 characters',
              },
            })}
            label="Password"
            type="password"
            variant="outlined"
            fullWidth
            error={!!errors.password}
            helperText={errors.password?.message}
            disabled={isLoading}
          />

          <Button
            type="submit"
            variant="contained"
            fullWidth
            size="large"
            className="bg-blue-600 hover:bg-blue-700 py-3"
            disabled={isLoading}
          >
            {isLoading ? (
              <CircularProgress size={24} color="inherit" />
            ) : (
              'Sign In'
            )}
          </Button>
        </form>

        <Box className="text-center mt-6">
          <Typography variant="body2" color="text.secondary">
            Don't have an account?{' '}
            <Link href="/register" className="text-blue-600 hover:text-blue-700">
              Sign up
            </Link>
          </Typography>
        </Box>

        <Box className="text-center mt-4">
          <Link href="/forgot-password" className="text-sm text-gray-600 hover:text-gray-700">
            Forgot your password?
          </Link>
        </Box>
      </Paper>
    </Container>
  );
};
