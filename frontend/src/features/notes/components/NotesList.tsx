import React from 'react';
import { Box, Typography } from '@mui/material';
import { NoteCard } from './NoteCard';
import type { Note } from '../types';

interface NotesListProps {
  notes: Note[];
  title?: string;
  onVote: (noteId: number, voteType: 'upvote' | 'downvote') => void;
  onRemoveVote: (noteId: number) => void;
  onEditNote?: (note: Note) => void;
  onDeleteNote?: (noteId: number) => void;
  onCommentNote?: (note: Note) => void;
  onCreateActionItem?: (note: Note) => void;
  emptyMessage?: string;
}

export const NotesList: React.FC<NotesListProps> = ({
  notes,
  title,
  onVote,
  onRemoveVote,
  onEditNote,
  onDeleteNote,
  onCommentNote,
  onCreateActionItem,
  emptyMessage = 'No notes yet',
}) => {
  if (notes.length === 0) {
    return (
      <Box className="text-center py-8">
        {title && (
          <Typography variant="h6" className="mb-4">
            {title}
          </Typography>
        )}
        <Typography variant="body2" color="text.secondary">
          {emptyMessage}
        </Typography>
      </Box>
    );
  }

  return (
    <Box>
      {title && (
        <Typography variant="h6" className="mb-4">
          {title}
        </Typography>
      )}
      
      <Box className="grid gap-3">
        {notes.map((note) => (
          <NoteCard
            key={note.id}
            note={note}
            onVote={onVote}
            onRemoveVote={onRemoveVote}
            onEdit={onEditNote}
            onDelete={onDeleteNote}
            onComment={onCommentNote}
            onCreateActionItem={onCreateActionItem}
          />
        ))}
      </Box>
    </Box>
  );
};