export interface User {
  id: number;
  username: string;
  first_name: string;
  last_name: string;
}

export interface Vote {
  id: number;
  vote_type: 'upvote' | 'downvote';
  created_at: string;
  weight: number;
  user: User;
}

export interface Comment {
  id: number;
  content: string;
  author: User | null;
  is_anonymous: boolean;
  created_at: string;
  updated_at: string;
  parent: number | null;
  replies: Comment[];
}

export interface ActionItem {
  id: number;
  description: string;
  assignee: User;
  status: 'todo' | 'in_progress' | 'done' | 'cancelled';
  priority: 'low' | 'medium' | 'high' | 'urgent';
  due_date: string | null;
  created_at: string;
  updated_at: string;
  created_by: User;
  is_overdue: boolean;
}

export interface NoteGroup {
  id: number;
  name: string;
  color: string;
  created_at: string;
  created_by: User;
  position_x: number;
  position_y: number;
  note_count: number;
}

export interface Note {
  id: number;
  content: string;
  author: User | null;
  is_anonymous: boolean;
  created_at: string;
  updated_at: string;
  position_x: number;
  position_y: number;
  color: string;
  tags: string[];
  group: NoteGroup | null;
  votes: Vote[];
  comments: Comment[];
  action_items: ActionItem[];
  vote_score: number;
  user_vote: Vote | null;
  comment_count: number;
}

export interface CreateNoteData {
  content: string;
  is_anonymous?: boolean;
  color?: string;
  tags?: string[];
  position_x?: number;
  position_y?: number;
}

export interface MoveNoteData {
  column_id: number;
  position_x?: number;
  position_y?: number;
}

export interface VoteData {
  vote_type: 'upvote' | 'downvote';
}

export interface CreateCommentData {
  content: string;
  is_anonymous?: boolean;
  parent?: number;
}

export interface CreateActionItemData {
  description: string;
  assignee_id: number;
  status?: string;
  priority?: string;
  due_date?: string;
}

export interface ROTIRating {
  id: number;
  rating: 1 | 2 | 3 | 4 | 5;
  comment: string;
  user: User;
  created_at: string;
}