import { useQuery } from '@tanstack/react-query';
import { dashboardService } from '../services/dashboardService';

export const useDashboard = () => {
  const {
    data: stats,
    isLoading: statsLoading,
    error: statsError,
  } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: dashboardService.getDashboardStats,
  });

  const {
    data: recentBoards,
    isLoading: boardsLoading,
    error: boardsError,
  } = useQuery({
    queryKey: ['recent-boards'],
    queryFn: dashboardService.getRecentBoards,
  });

  const {
    data: actionItems,
    isLoading: actionItemsLoading,
    error: actionItemsError,
  } = useQuery({
    queryKey: ['pending-action-items'],
    queryFn: dashboardService.getPendingActionItems,
  });

  const {
    data: teamMembers,
    isLoading: teamLoading,
    error: teamError,
  } = useQuery({
    queryKey: ['team-members'],
    queryFn: dashboardService.getTeamMembers,
  });

  return {
    stats,
    recentBoards,
    actionItems,
    teamMembers,
    isLoading: statsLoading || boardsLoading || actionItemsLoading || teamLoading,
    errors: {
      stats: statsError,
      boards: boardsError,
      actionItems: actionItemsError,
      team: teamError,
    },
  };
};
