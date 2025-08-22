import React, { useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  FormControlLabel,
  Checkbox,
  Box,
  Chip,
  IconButton,
  Grid,
} from '@mui/material';
import { Add as AddIcon, Close as CloseIcon } from '@mui/icons-material';
import type { CreateNoteData } from '../types';

interface CreateNoteFormProps {
  open: boolean;
  onClose: () => void;
  onSubmit: (noteData: CreateNoteData) => void;
  allowAnonymous?: boolean;
  isLoading?: boolean;
}

const NOTE_COLORS = [
  '#f1c40f', // Yellow (default)
  '#e74c3c', // Red
  '#3498db', // Blue
  '#2ecc71', // Green
  '#9b59b6', // Purple
  '#f39c12', // Orange
  '#1abc9c', // Turquoise
  '#34495e', // Dark Gray
];

export const CreateNoteForm: React.FC<CreateNoteFormProps> = ({
  open,
  onClose,
  onSubmit,
  allowAnonymous = false,
  isLoading = false,
}) => {
  const [content, setContent] = useState('');
  const [isAnonymous, setIsAnonymous] = useState(false);
  const [selectedColor, setSelectedColor] = useState(NOTE_COLORS[0]);
  const [tags, setTags] = useState<string[]>([]);
  const [newTag, setNewTag] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!content.trim()) return;

    const noteData: CreateNoteData = {
      content: content.trim(),
      is_anonymous: isAnonymous && allowAnonymous,
      color: selectedColor,
      tags: tags,
    };

    onSubmit(noteData);
    handleClose();
  };

  const handleClose = () => {
    setContent('');
    setIsAnonymous(false);
    setSelectedColor(NOTE_COLORS[0]);
    setTags([]);
    setNewTag('');
    onClose();
  };

  const handleAddTag = () => {
    if (newTag.trim() && !tags.includes(newTag.trim())) {
      setTags([...tags, newTag.trim()]);
      setNewTag('');
    }
  };

  const handleRemoveTag = (tagToRemove: string) => {
    setTags(tags.filter(tag => tag !== tagToRemove));
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      if (newTag.trim()) {
        handleAddTag();
      } else {
        handleSubmit(e as any);
      }
    }
  };

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <form onSubmit={handleSubmit}>
        <DialogTitle className="flex justify-between items-center">
          Create New Note
          <IconButton onClick={handleClose}>
            <CloseIcon />
          </IconButton>
        </DialogTitle>

        <DialogContent className="space-y-4">
          {/* Note Content */}
          <TextField
            label="Note Content"
            multiline
            rows={4}
            value={content}
            onChange={(e) => setContent(e.target.value)}
            fullWidth
            required
            variant="outlined"
            placeholder="What would you like to note?"
          />

          {/* Color Selection */}
          <Box>
            <label className="block text-sm font-medium mb-2">Note Color</label>
            <Grid container spacing={1}>
              {NOTE_COLORS.map((color) => (
                <Grid item key={color}>
                  <Box
                    onClick={() => setSelectedColor(color)}
                    className={`w-8 h-8 rounded-full cursor-pointer border-2 ${
                      selectedColor === color ? 'border-gray-800' : 'border-gray-300'
                    }`}
                    sx={{ backgroundColor: color }}
                  />
                </Grid>
              ))}
            </Grid>
          </Box>

          {/* Tags */}
          <Box>
            <label className="block text-sm font-medium mb-2">Tags</label>
            <Box className="flex flex-wrap gap-2 mb-2">
              {tags.map((tag) => (
                <Chip
                  key={tag}
                  label={tag}
                  onDelete={() => handleRemoveTag(tag)}
                  size="small"
                />
              ))}
            </Box>
            <Box className="flex gap-2">
              <TextField
                size="small"
                placeholder="Add a tag"
                value={newTag}
                onChange={(e) => setNewTag(e.target.value)}
                onKeyPress={handleKeyPress}
                className="flex-1"
              />
              <Button
                variant="outlined"
                onClick={handleAddTag}
                disabled={!newTag.trim()}
                startIcon={<AddIcon />}
              >
                Add
              </Button>
            </Box>
          </Box>

          {/* Anonymous Option */}
          {allowAnonymous && (
            <FormControlLabel
              control={
                <Checkbox
                  checked={isAnonymous}
                  onChange={(e) => setIsAnonymous(e.target.checked)}
                />
              }
              label="Post anonymously"
            />
          )}
        </DialogContent>

        <DialogActions>
          <Button onClick={handleClose} disabled={isLoading}>
            Cancel
          </Button>
          <Button 
            type="submit" 
            variant="contained" 
            disabled={!content.trim() || isLoading}
          >
            {isLoading ? 'Creating...' : 'Create Note'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
};