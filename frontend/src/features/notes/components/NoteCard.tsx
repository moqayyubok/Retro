import React, { useState } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  IconButton,
  Button,
  Chip,
  Menu,
  MenuItem,
} from '@mui/material';
import {
  ThumbUp as ThumbUpIcon,
  ThumbDown as ThumbDownIcon,
  Comment as CommentIcon,
  MoreVert as MoreVertIcon,
  Person as PersonIcon,
  VisibilityOff as AnonymousIcon,
} from '@mui/icons-material';
import type { Note } from '../types';

interface NoteCardProps {
  note: Note;
  onVote: (noteId: number, voteType: 'upvote' | 'downvote') => void;
  onRemoveVote: (noteId: number) => void;
  onEdit?: (note: Note) => void;
  onDelete?: (noteId: number) => void;
  onComment?: (note: Note) => void;
  onCreateActionItem?: (note: Note) => void;
  isDragging?: boolean;
}

export const NoteCard: React.FC<NoteCardProps> = ({
  note,
  onVote,
  onRemoveVote,
  onEdit,
  onDelete,
  onComment,
  onCreateActionItem,
  isDragging = false,
}) => {
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);

  const handleMenuOpen = (event: React.MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const handleVote = (voteType: 'upvote' | 'downvote') => {
    if (note.user_vote?.vote_type === voteType) {
      onRemoveVote(note.id);
    } else {
      onVote(note.id, voteType);
    }
  };

  const getVoteColor = (voteType: 'upvote' | 'downvote') => {
    return note.user_vote?.vote_type === voteType ? 'primary' : 'default';
  };

  return (
    <Card
      className={`note-card ${isDragging ? 'dragging' : ''}`}
      sx={{
        backgroundColor: note.color,
        minHeight: 120,
        cursor: 'grab',
        opacity: isDragging ? 0.5 : 1,
        transform: isDragging ? 'rotate(5deg)' : 'none',
        transition: 'transform 0.2s ease-in-out',
        '&:hover': {
          boxShadow: 3,
        },
      }}
    >
      <CardContent className="p-3">
        {/* Note Header */}
        <Box className="flex justify-between items-start mb-2">
          <Box className="flex items-center space-x-1">
            {note.is_anonymous ? (
              <AnonymousIcon className="w-4 h-4 text-gray-600" />
            ) : (
              <PersonIcon className="w-4 h-4 text-gray-600" />
            )}
            <Typography variant="caption" className="text-gray-600">
              {note.is_anonymous ? 'Anonymous' : note.author?.username || 'Unknown'}
            </Typography>
          </Box>
          
          <IconButton
            size="small"
            onClick={handleMenuOpen}
            className="opacity-70 hover:opacity-100"
          >
            <MoreVertIcon className="w-4 h-4" />
          </IconButton>
        </Box>

        {/* Note Content */}
        <Typography variant="body2" className="mb-3 whitespace-pre-wrap">
          {note.content}
        </Typography>

        {/* Tags */}
        {note.tags && note.tags.length > 0 && (
          <Box className="flex flex-wrap gap-1 mb-2">
            {note.tags.map((tag, index) => (
              <Chip
                key={index}
                label={tag}
                size="small"
                variant="outlined"
                className="text-xs"
              />
            ))}
          </Box>
        )}

        {/* Note Footer */}
        <Box className="flex justify-between items-center">
          {/* Voting */}
          <Box className="flex items-center space-x-1">
            <IconButton
              size="small"
              onClick={() => handleVote('upvote')}
              color={getVoteColor('upvote')}
            >
              <ThumbUpIcon className="w-4 h-4" />
            </IconButton>
            <Typography variant="caption" className="mx-1 font-medium">
              {note.vote_score}
            </Typography>
            <IconButton
              size="small"
              onClick={() => handleVote('downvote')}
              color={getVoteColor('downvote')}
            >
              <ThumbDownIcon className="w-4 h-4" />
            </IconButton>
          </Box>

          {/* Comments */}
          <Button
            size="small"
            startIcon={<CommentIcon className="w-4 h-4" />}
            onClick={() => onComment?.(note)}
            className="text-xs"
          >
            {note.comment_count}
          </Button>
        </Box>
      </CardContent>

      {/* Context Menu */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleMenuClose}
      >
        {onEdit && (
          <MenuItem onClick={() => { onEdit(note); handleMenuClose(); }}>
            Edit Note
          </MenuItem>
        )}
        {onComment && (
          <MenuItem onClick={() => { onComment(note); handleMenuClose(); }}>
            Add Comment
          </MenuItem>
        )}
        {onCreateActionItem && (
          <MenuItem onClick={() => { onCreateActionItem(note); handleMenuClose(); }}>
            Create Action Item
          </MenuItem>
        )}
        {onDelete && (
          <MenuItem onClick={() => { onDelete(note.id); handleMenuClose(); }}>
            Delete Note
          </MenuItem>
        )}
      </Menu>
    </Card>
  );
};