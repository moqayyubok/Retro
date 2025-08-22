import React from 'react';
import {
  Container,
  Grid,
  Typography,
  Box,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Avatar,
  Button,
} from '@mui/material';
import {
  Dashboard as DashboardIcon,
  ViewKanban as BoardIcon,
  CheckCircle as CheckCircleIcon,
  Assignment as AssignmentIcon,
  Group as GroupIcon,
  Add as AddIcon,
} from '@mui/icons-material';
import { useDashboard } from '../hooks/useDashboard';
import { StatsCard } from './StatsCard';
import { formatDate, getStatusColor, getPriorityColor } from '../utils/formatters';

export const Dashboard: React.FC = () => {
  const { stats, recentBoards, actionItems, teamMembers, isLoading, errors } =
    useDashboard();

  if (isLoading) {
    return (
      <Container maxWidth="lg" className="py-8">
        <Typography variant="h4" className="text-center">
          Loading Dashboard...
        </Typography>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" className="py-8">
      {/* Header */}
      <Box className="mb-8">
        <Typography variant="h3" className="font-bold text-gray-800 mb-2">
          Dashboard
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Welcome back! Here's what's happening with your retrospectives.
        </Typography>
      </Box>

      {/* Stats Cards */}
      <Grid container spacing={3} className="mb-8">
        <Grid item xs={12} sm={6} md={3}>
          <StatsCard
            title="Total Boards"
            value={stats?.totalBoards || 0}
            icon={<BoardIcon />}
            color="bg-blue-500"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatsCard
            title="Active Boards"
            value={stats?.activeBoards || 0}
            icon={<DashboardIcon />}
            color="bg-green-500"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatsCard
            title="Completed"
            value={stats?.completedRetrospectives || 0}
            icon={<CheckCircleIcon />}
            color="bg-purple-500"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatsCard
            title="Pending Actions"
            value={stats?.pendingActionItems || 0}
            icon={<AssignmentIcon />}
            color="bg-orange-500"
          />
        </Grid>
      </Grid>

      {/* Recent Boards and Action Items */}
      <Grid container spacing={3} className="mb-8">
        {/* Recent Boards */}
        <Grid item xs={12} md={6}>
          <Paper className="p-6">
            <Box className="flex items-center justify-between mb-4">
              <Typography variant="h6" className="font-semibold">
                Recent Boards
              </Typography>
              <Button
                variant="contained"
                startIcon={<AddIcon />}
                size="small"
                className="bg-blue-600 hover:bg-blue-700"
              >
                New Board
              </Button>
            </Box>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Name</TableCell>
                    <TableCell>Type</TableCell>
                    <TableCell>Modified</TableCell>
                    <TableCell>Participants</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {recentBoards?.slice(0, 5).map((board) => (
                    <TableRow key={board.id} hover>
                      <TableCell className="font-medium">
                        {board.name}
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={board.templateType}
                          size="small"
                          className="bg-gray-100 text-gray-700"
                        />
                      </TableCell>
                      <TableCell>{formatDate(board.lastModified)}</TableCell>
                      <TableCell>{board.participantCount}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Grid>

        {/* Action Items */}
        <Grid item xs={12} md={6}>
          <Paper className="p-6">
            <Typography variant="h6" className="font-semibold mb-4">
              Pending Action Items
            </Typography>
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Description</TableCell>
                    <TableCell>Assignee</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Priority</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {actionItems?.slice(0, 5).map((item) => (
                    <TableRow key={item.id} hover>
                      <TableCell className="font-medium">
                        {item.description}
                      </TableCell>
                      <TableCell>{item.assignee}</TableCell>
                      <TableCell>
                        <Chip
                          label={item.status}
                          size="small"
                          className={getStatusColor(item.status)}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={item.priority}
                          size="small"
                          className={getPriorityColor(item.priority)}
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Paper>
        </Grid>
      </Grid>

      {/* Team Members */}
      <Paper className="p-6">
        <Typography variant="h6" className="font-semibold mb-4">
          Team Members
        </Typography>
        <Grid container spacing={2}>
          {teamMembers?.map((member) => (
            <Grid item xs={12} sm={6} md={4} key={member.id}>
              <Box className="flex items-center space-x-3 p-3 border rounded-lg hover:bg-gray-50 transition-colors">
                <Avatar className="bg-blue-500">
                  {member.name.charAt(0)}
                </Avatar>
                <Box>
                  <Typography variant="body1" className="font-medium">
                    {member.name}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {member.role}
                  </Typography>
                </Box>
              </Box>
            </Grid>
          ))}
        </Grid>
      </Paper>
    </Container>
  );
};
