export interface DashboardStats {
  totalBoards: number;
  activeBoards: number;
  completedRetrospectives: number;
  pendingActionItems: number;
  teamMembers: number;
}

export interface RecentBoard {
  id: number;
  name: string;
  templateType: string;
  lastModified: string;
  participantCount: number;
}

export interface ActionItem {
  id: number;
  description: string;
  assignee: string;
  status: 'todo' | 'in_progress' | 'done';
  priority: 'low' | 'medium' | 'high';
  dueDate: string;
}

export interface TeamMember {
  id: number;
  name: string;
  email: string;
  role: string;
  avatar?: string;
}
