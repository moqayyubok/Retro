import React from 'react';
import {
  Box,
  Container,
  Typography,
  Link,
  Grid,
  Divider,
} from '@mui/material';

export const Footer: React.FC = () => {
  return (
    <Box className="bg-gray-50 border-t mt-auto">
      <Container maxWidth="lg" className="py-8">
        <Grid container spacing={4}>
          {/* Company Info */}
          <Grid item xs={12} md={4}>
            <Typography
              variant="h6"
              className="font-bold text-blue-600 mb-4"
            >
              Retrospective
            </Typography>
            <Typography variant="body2" color="text.secondary" className="mb-4">
              Empowering teams to reflect, improve, and grow through effective
              retrospective practices and collaborative feedback.
            </Typography>
          </Grid>

          {/* Quick Links */}
          <Grid item xs={12} md={2}>
            <Typography variant="h6" className="font-semibold mb-4">
              Product
            </Typography>
            <Box className="space-y-2">
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Features
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Templates
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Integrations
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Pricing
              </Link>
            </Box>
          </Grid>

          {/* Support */}
          <Grid item xs={12} md={2}>
            <Typography variant="h6" className="font-semibold mb-4">
              Support
            </Typography>
            <Box className="space-y-2">
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Help Center
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Documentation
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Contact Us
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Status
              </Link>
            </Box>
          </Grid>

          {/* Company */}
          <Grid item xs={12} md={2}>
            <Typography variant="h6" className="font-semibold mb-4">
              Company
            </Typography>
            <Box className="space-y-2">
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                About
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Blog
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Careers
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Press
              </Link>
            </Box>
          </Grid>

          {/* Legal */}
          <Grid item xs={12} md={2}>
            <Typography variant="h6" className="font-semibold mb-4">
              Legal
            </Typography>
            <Box className="space-y-2">
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Privacy
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Terms
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Security
              </Link>
              <Link href="#" className="block text-gray-600 hover:text-blue-600">
                Cookies
              </Link>
            </Box>
          </Grid>
        </Grid>

        <Divider className="my-6" />

        {/* Bottom Section */}
        <Box className="flex flex-col md:flex-row justify-between items-center">
          <Typography variant="body2" color="text.secondary">
            © 2024 Retrospective. All rights reserved.
          </Typography>
          <Box className="flex space-x-4 mt-4 md:mt-0">
            <Link href="#" className="text-gray-600 hover:text-blue-600">
              Twitter
            </Link>
            <Link href="#" className="text-gray-600 hover:text-blue-600">
              LinkedIn
            </Link>
            <Link href="#" className="text-gray-600 hover:text-blue-600">
              GitHub
            </Link>
          </Box>
        </Box>
      </Container>
    </Box>
  );
};
