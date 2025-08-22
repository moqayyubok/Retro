import axios from 'axios';
import type { 
  Note, 
  CreateNoteData, 
  MoveNoteData, 
  VoteData, 
  CreateCommentData, 
  Comment,
  ActionItem,
  CreateActionItemData,
  ROTIRating
} from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if it exists
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }
  return config;
});

export const notesService = {
  // Notes CRUD
  getBoardNotes: async (boardId: number): Promise<Note[]> => {
    const response = await api.get(`/api/boards/${boardId}/notes/`);
    return response.data;
  },

  getColumnNotes: async (boardId: number, columnId: number): Promise<Note[]> => {
    const response = await api.get(`/api/boards/${boardId}/columns/${columnId}/notes/`);
    return response.data;
  },

  createNote: async (boardId: number, columnId: number, noteData: CreateNoteData): Promise<Note> => {
    const response = await api.post(`/api/boards/${boardId}/columns/${columnId}/notes/`, noteData);
    return response.data;
  },

  updateNote: async (noteId: number, noteData: Partial<CreateNoteData>): Promise<Note> => {
    const response = await api.patch(`/api/notes/${noteId}/`, noteData);
    return response.data;
  },

  deleteNote: async (noteId: number): Promise<void> => {
    await api.delete(`/api/notes/${noteId}/`);
  },

  moveNote: async (noteId: number, moveData: MoveNoteData): Promise<Note> => {
    const response = await api.post(`/api/notes/${noteId}/move/`, moveData);
    return response.data;
  },

  // Voting
  voteNote: async (noteId: number, voteData: VoteData): Promise<void> => {
    await api.post(`/api/notes/${noteId}/vote/`, voteData);
  },

  removeVote: async (noteId: number): Promise<void> => {
    await api.delete(`/api/notes/${noteId}/vote/remove/`);
  },

  // Comments
  getNoteComments: async (noteId: number): Promise<Comment[]> => {
    const response = await api.get(`/api/notes/${noteId}/comments/`);
    return response.data;
  },

  createComment: async (noteId: number, commentData: CreateCommentData): Promise<Comment> => {
    const response = await api.post(`/api/notes/${noteId}/comments/`, commentData);
    return response.data;
  },

  updateComment: async (commentId: number, commentData: Partial<CreateCommentData>): Promise<Comment> => {
    const response = await api.patch(`/api/comments/${commentId}/`, commentData);
    return response.data;
  },

  deleteComment: async (commentId: number): Promise<void> => {
    await api.delete(`/api/comments/${commentId}/`);
  },

  // Action Items
  getBoardActionItems: async (boardId: number): Promise<ActionItem[]> => {
    const response = await api.get(`/api/boards/${boardId}/action-items/`);
    return response.data;
  },

  createActionItem: async (boardId: number, actionItemData: CreateActionItemData): Promise<ActionItem> => {
    const response = await api.post(`/api/boards/${boardId}/action-items/`, actionItemData);
    return response.data;
  },

  updateActionItem: async (actionItemId: number, actionItemData: Partial<CreateActionItemData>): Promise<ActionItem> => {
    const response = await api.patch(`/api/action-items/${actionItemId}/`, actionItemData);
    return response.data;
  },

  deleteActionItem: async (actionItemId: number): Promise<void> => {
    await api.delete(`/api/action-items/${actionItemId}/`);
  },

  // ROTI (Return on Time Invested)
  submitROTIRating: async (boardId: number, rating: number, comment?: string): Promise<ROTIRating> => {
    const response = await api.post(`/api/boards/${boardId}/roti/`, { rating, comment });
    return response.data;
  },

  getROTISummary: async (boardId: number): Promise<any> => {
    const response = await api.get(`/api/boards/${boardId}/roti/summary/`);
    return response.data;
  },

  // Group notes
  groupNotes: async (boardId: number, noteIds: number[], groupName: string, groupColor?: string): Promise<any> => {
    const response = await api.post(`/api/boards/${boardId}/notes/group/`, {
      note_ids: noteIds,
      group_name: groupName,
      group_color: groupColor || '#e0e0e0'
    });
    return response.data;
  },
};

export default notesService;