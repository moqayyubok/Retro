import axios from 'axios';
import { DashboardStats, RecentBoard, ActionItem, TeamMember } from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const dashboardService = {
  // Get dashboard statistics
  getDashboardStats: async (): Promise<DashboardStats> => {
    const response = await api.get('/api/dashboard/stats/');
    return response.data;
  },

  // Get recent boards
  getRecentBoards: async (): Promise<RecentBoard[]> => {
    const response = await api.get('/api/dashboard/recent-boards/');
    return response.data;
  },

  // Get pending action items
  getPendingActionItems: async (): Promise<ActionItem[]> => {
    const response = await api.get('/api/dashboard/pending-action-items/');
    return response.data;
  },

  // Get team members
  getTeamMembers: async (): Promise<TeamMember[]> => {
    const response = await api.get('/api/dashboard/team-members/');
    return response.data;
  },

  // Create new board
  createBoard: async (boardData: Partial<RecentBoard>): Promise<RecentBoard> => {
    const response = await api.post('/api/boards/', boardData);
    return response.data;
  },
};
