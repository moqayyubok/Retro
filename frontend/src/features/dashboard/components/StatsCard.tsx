import React from 'react';
import { Card, CardContent, Typography, Box } from '@mui/material';

interface StatsCardProps {
  title: string;
  value: number | string;
  icon: React.ReactElement;
  color: string;
  subtitle?: string;
}

export const StatsCard: React.FC<StatsCardProps> = ({
  title,
  value,
  icon,
  color,
  subtitle,
}) => {
  return (
    <Card className="h-full shadow-md hover:shadow-lg transition-shadow duration-200">
      <CardContent className="p-6">
        <Box className="flex items-center justify-between">
          <Box>
            <Typography
              variant="h4"
              component="div"
              className="font-bold text-gray-800"
            >
              {value}
            </Typography>
            <Typography
              variant="body2"
              color="text.secondary"
              className="text-sm font-medium"
            >
              {title}
            </Typography>
            {subtitle && (
              <Typography
                variant="caption"
                color="text.secondary"
                className="text-xs"
              >
                {subtitle}
              </Typography>
            )}
          </Box>
          <Box
            className={`p-3 rounded-full ${color}`}
            sx={{ color: 'white' }}
          >
            {icon}
          </Box>
        </Box>
      </CardContent>
    </Card>
  );
};
