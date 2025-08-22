# Retrospective Board Application - Comprehensive Course Guide

## Overview

This document provides a comprehensive guide for building a professional retrospective board application similar to Jira for company sprint planning. The application will facilitate Agile retrospectives with features like customizable boards, real-time collaboration, anonymous feedback, voting systems, and integrations with popular tools.

The application aims to help teams reflect on their work, identify areas for improvement, and track action items to ensure continuous growth and development.

## System Architecture

```mermaid
graph TD
    A[React Frontend] --> B[API Gateway]
    B --> C[Django REST Framework]
    C --> D[(PostgreSQL Database)]
    C --> E[Django Channels - WebSockets]
    E --> F[Real-time Updates]
    G[Jira Integration] --> B
    H[Slack Integration] --> B
    I[Authentication Service] --> B
    J[Analytics Service] --> D
```

### Technology Stack

- **Frontend**: React with TypeScript
- **Backend**: Django with Django REST Framework and Django Channels
- **Database**: PostgreSQL with JSONB for flexible schemas
- **Authentication**: OAuth 2.0 (django-allauth) with JWT tokens
- **Real-time**: Django Channels with WebSockets
- **Styling**: CSS-in-JS with Emotion (consistent with existing design system)
- **Deployment**: Docker containers with Docker Compose

## Feature Breakdown

### Core Features

#### 1. Customizable Retrospective Boards
- Predefined templates (Start/Stop/Continue, Mad/Sad/Glad, Sailboat, 4L Retrospective)
- Custom column creation with drag-and-drop sticky notes
- Board sharing with team members

#### 2. Real-time Collaboration
- WebSocket-based real-time updates using Django Channels
- Concurrent editing with conflict resolution
- Presence indicators for active users

#### 3. Anonymous Feedback
- AES-256 encryption for sensitive anonymous data
- Toggle between anonymous and attributed feedback
- Moderation tools for team leads

#### 4. Voting System
- Upvote/downvote for prioritizing discussion points
- Weighted voting for team leads
- Visual indicators for popular items

#### 5. Action Item Tracking
- Convert retrospective items to actionable tasks
- Export to Jira/Trello with integration APIs
- Progress tracking and completion status

#### 6. Icebreaker Activities
- Predefined icebreaker questions
- ROTI (Return on Time Invested) surveys
- Timer functionality for activities

#### 7. Team Health Checks
- Analytics dashboard for long-term improvement tracking
- Trend analysis and visualization
- Customizable metrics and KPIs

#### 8. Integrations
- Slack notifications for new boards and action items
- Jira synchronization for action item tracking
- Webhook support for custom integrations

## Database Schema Design

### Core Entities

#### User
- id (Primary Key)
- username
- email
- first_name
- last_name
- is_active
- date_joined
- last_login
- profile_data (JSONB for custom fields)

#### Team
- id (Primary Key)
- name
- description
- created_at
- created_by (Foreign Key to User)
- members (Many-to-Many with User)

#### Board
- id (Primary Key)
- name
- description
- template_type
- is_template
- created_at
- updated_at
- created_by (Foreign Key to User)
- team (Foreign Key to Team, nullable for personal boards)
- settings (JSONB for custom board settings)
- is_anonymous_allowed
- is_voting_enabled

#### Column
- id (Primary Key)
- board (Foreign Key to Board)
- name
- order
- color
- settings (JSONB for custom column settings)

#### Note
- id (Primary Key)
- board (Foreign Key to Board)
- column (Foreign Key to Column)
- content
- author (Foreign Key to User, nullable for anonymous)
- is_anonymous
- created_at
- updated_at
- position_x
- position_y
- color
- tags (JSONB array)

#### Vote
- id (Primary Key)
- note (Foreign Key to Note)
- user (Foreign Key to User)
- vote_type (upvote/downvote)
- created_at

#### ActionItem
- id (Primary Key)
- board (Foreign Key to Board)
- note (Foreign Key to Note, nullable)
- description
- assignee (Foreign Key to User)
- status (todo/in_progress/done)
- priority
- due_date
- created_at
- updated_at
- jira_issue_key (for Jira integration)

#### Comment
- id (Primary Key)
- note (Foreign Key to Note)
- author (Foreign Key to User, nullable for anonymous)
- content
- is_anonymous
- created_at
- updated_at

#### Analytics
- id (Primary Key)
- team (Foreign Key to Team)
- metric_type
- value
- recorded_at
- metadata (JSONB for additional data)

## API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `POST /api/auth/refresh/` - Token refresh

### Users
- `GET /api/users/profile/` - Get current user profile
- `PUT /api/users/profile/` - Update user profile
- `GET /api/users/{id}/` - Get user details

### Teams
- `GET /api/teams/` - List user's teams
- `POST /api/teams/` - Create new team
- `GET /api/teams/{id}/` - Get team details
- `PUT /api/teams/{id}/` - Update team
- `DELETE /api/teams/{id}/` - Delete team
- `POST /api/teams/{id}/invite/` - Invite user to team

### Boards
- `GET /api/boards/` - List user's boards
- `POST /api/boards/` - Create new board
- `GET /api/boards/{id}/` - Get board details
- `PUT /api/boards/{id}/` - Update board
- `DELETE /api/boards/{id}/` - Delete board
- `POST /api/boards/{id}/duplicate/` - Duplicate board

### Columns
- `GET /api/boards/{board_id}/columns/` - List board columns
- `POST /api/boards/{board_id}/columns/` - Create column
- `PUT /api/columns/{id}/` - Update column
- `DELETE /api/columns/{id}/` - Delete column

### Notes
- `GET /api/boards/{board_id}/notes/` - List board notes
- `POST /api/boards/{board_id}/notes/` - Create note
- `PUT /api/notes/{id}/` - Update note
- `DELETE /api/notes/{id}/` - Delete note
- `POST /api/notes/{id}/move/` - Move note to different column

### Votes
- `POST /api/notes/{note_id}/vote/` - Vote on note
- `DELETE /api/votes/{id}/` - Remove vote

### Action Items
- `GET /api/boards/{board_id}/action-items/` - List action items
- `POST /api/boards/{board_id}/action-items/` - Create action item
- `PUT /api/action-items/{id}/` - Update action item
- `DELETE /api/action-items/{id}/` - Delete action item

### Comments
- `GET /api/notes/{note_id}/comments/` - List note comments
- `POST /api/notes/{note_id}/comments/` - Create comment
- `PUT /api/comments/{id}/` - Update comment
- `DELETE /api/comments/{id}/` - Delete comment

### Analytics
- `GET /api/teams/{team_id}/analytics/` - Get team analytics
- `POST /api/analytics/` - Record analytics data

## Implementation Plan

| Task | Description | Owner | Timeline |
|------|-------------|-------|----------|
| Setup Django Project | Create new Django project with PostgreSQL | Backend Developer | 2 days |
| Configure Django Channels | Set up WebSocket support for real-time features | Backend Developer | 3 days |
| Implement Authentication | OAuth 2.0 with Google and JWT tokens | Backend Developer | 3 days |
| Design Database Schema | Create PostgreSQL tables and relationships | Backend Developer | 2 days |
| Build Board API | CRUD operations for boards and columns | Backend Developer | 4 days |
| Implement Note System | Sticky notes with drag-and-drop functionality | Backend Developer | 4 days |
| Create Voting System | Upvote/downvote functionality with analytics | Backend Developer | 3 days |
| Develop Action Items | Task tracking with Jira/Trello integration | Backend Developer | 5 days |
| Setup React Project | Create new React app with TypeScript | Frontend Developer | 2 days |
| Implement Board UI | Drag-and-drop board with customizable columns | Frontend Developer | 5 days |
| Create Note Components | Sticky notes with editing and voting features | Frontend Developer | 4 days |
| Build Real-time Features | WebSocket integration for live updates | Full Stack Developer | 4 days |
| Develop Analytics Dashboard | Visualization of team health metrics | Frontend Developer | 5 days |
| Implement Integrations | Slack notifications and Jira synchronization | Backend Developer | 4 days |
| Add Security Features | AES-256 encryption and CSRF protection | Security Engineer | 3 days |
| Write Unit Tests | Test coverage for backend and frontend | QA Engineer | 5 days |
| Perform Integration Testing | End-to-end testing of all features | QA Engineer | 3 days |
| Deploy to Production | Docker deployment with CI/CD pipeline | DevOps Engineer | 3 days |

## File Structure

```
retrospective-app/
├── backend/
│   ├── Dockerfile
│   ├── manage.py
│   ├── requirements.txt
│   ├── retrospective/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── boards/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   └── consumers.py
│   ├── notes/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── urls.py
│   ├── teams/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── urls.py
│   ├── authentication/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── urls.py
│   ├── analytics/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── urls.py
│   └── integrations/
│       ├── __init__.py
│       ├── jira.py
│       ├── slack.py
│       └── webhook.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Board/
│   │   │   ├── Note/
│   │   │   ├── Column/
│   │   │   ├── Analytics/
│   │   │   └── UI/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── contexts/
│   │   ├── utils/
│   │   ├── assets/
│   │   └── App.tsx
│   ├── package.json
│   └── tsconfig.json
├── docker-compose.yml
└── README.md
```

## Code Snippets

### Django Models

```python
# boards/models.py
from django.db import models
from django.contrib.auth.models import User
import json

class Board(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    template_type = models.CharField(max_length=50, default='start_stop_continue')
    is_template = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    team = models.ForeignKey('Team', on_delete=models.CASCADE, null=True, blank=True)
    settings = models.JSONField(default=dict)
    is_anonymous_allowed = models.BooleanField(default=False)
    is_voting_enabled = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Column(models.Model):
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name='columns')
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField()
    color = models.CharField(max_length=7, default='#3498db')
    settings = models.JSONField(default=dict)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.board.name} - {self.name}"

class Note(models.Model):
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name='notes')
    column = models.ForeignKey(Column, on_delete=models.CASCADE, related_name='notes')
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    position_x = models.FloatField(default=0)
    position_y = models.FloatField(default=0)
    color = models.CharField(max_length=7, default='#f1c40f')
    tags = models.JSONField(default=list)

    def __str__(self):
        return f"Note in {self.board.name}: {self.content[:50]}..."
```

### Django API Views

```python
# boards/views.py
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.shortcuts import get_object_or_404
from .models import Board, Column, Note
from .serializers import BoardSerializer, ColumnSerializer, NoteSerializer

class BoardListCreateView(generics.ListCreateAPIView):
    serializer_class = BoardSerializer

    def get_queryset(self):
        return Board.objects.filter(created_by=self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class BoardDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Board.objects.all()
    serializer_class = BoardSerializer

@api_view(['POST'])
def move_note(request, note_id):
    note = get_object_or_404(Note, id=note_id)
    new_column_id = request.data.get('column_id')
    
    if new_column_id:
        new_column = get_object_or_404(Column, id=new_column_id)
        note.column = new_column
        note.save()
        
        return Response({'message': 'Note moved successfully'}, status=status.HTTP_200_OK)
    
    return Response({'error': 'Column ID required'}, status=status.HTTP_400_BAD_REQUEST)
```

### React Components

```tsx
// frontend/src/components/Board/Board.tsx
import React, { useState, useEffect } from 'react';
import { useDrag, useDrop } from 'react-dnd';
import { Note } from './Note';
import { Column } from './Column';
import { Board as BoardType, Column as ColumnType, Note as NoteType } from '../../types';

interface BoardProps {
  board: BoardType;
}

export const Board: React.FC<BoardProps> = ({ board }) => {
  const [columns, setColumns] = useState<ColumnType[]>([]);
  const [notes, setNotes] = useState<NoteType[]>([]);

  useEffect(() => {
    // Fetch columns and notes for the board
    fetchColumnsAndNotes();
  }, [board.id]);

  const fetchColumnsAndNotes = async () => {
    // API calls to fetch columns and notes
    // Implementation details...
  };

  const moveNote = async (noteId: number, newColumnId: number) => {
    try {
      // API call to move note
      await fetch(`/api/notes/${noteId}/move/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ column_id: newColumnId }),
      });
      
      // Update local state
      setNotes(notes.map(note => 
        note.id === noteId ? { ...note, column: newColumnId } : note
      ));
    } catch (error) {
      console.error('Error moving note:', error);
    }
  };

  return (
    <div className="board-container">
      <div className="board-header">
        <h1>{board.name}</h1>
        <p>{board.description}</p>
      </div>
      <div className="board-content">
        {columns.map(column => (
          <Column 
            key={column.id} 
            column={column} 
            notes={notes.filter(note => note.column === column.id)}
            onNoteMove={moveNote}
          />
        ))}
      </div>
    </div>
  );
};
```

```tsx
// frontend/src/components/Board/Note.tsx
import React, { useState } from 'react';
import { useDrag } from 'react-dnd';
import { Note as NoteType } from '../../types';

interface NoteProps {
  note: NoteType;
  onMove: (noteId: number, newColumnId: number) => void;
}

export const Note: React.FC<NoteProps> = ({ note, onMove }) => {
  const [{ isDragging }, drag] = useDrag(() => ({
    type: 'note',
    item: { id: note.id },
    collect: (monitor) => ({
      isDragging: !!monitor.isDragging(),
    }),
  }));

  return (
    <div 
      ref={drag}
      className="note"
      style={{
        backgroundColor: note.color,
        opacity: isDragging ? 0.5 : 1,
        transform: isDragging ? 'rotate(5deg)' : 'none',
      }}
    >
      <div className="note-content">
        {note.content}
      </div>
      <div className="note-footer">
        {note.is_anonymous ? (
          <span className="anonymous">Anonymous</span>
        ) : (
          <span className="author">{note.author?.username}</span>
        )}
        <div className="note-actions">
          <button className="vote-up">👍</button>
          <span className="vote-count">5</span>
          <button className="vote-down">👎</button>
        </div>
      </div>
    </div>
  );
};
```

## Testing Strategy

### Backend Testing (Django)

```python
# boards/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Board, Column, Note

class BoardModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.board = Board.objects.create(
            name='Test Board',
            created_by=self.user
        )

    def test_board_creation(self):
        self.assertEqual(self.board.name, 'Test Board')
        self.assertEqual(self.board.created_by, self.user)

class BoardAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_create_board(self):
        data = {
            'name': 'New Test Board',
            'description': 'A test board for API testing'
        }
        response = self.client.post('/api/boards/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Board.objects.count(), 1)
        self.assertEqual(Board.objects.get().name, 'New Test Board')
```

### Frontend Testing (Jest/React Testing Library)

```tsx
// frontend/src/__tests__/Board.test.tsx
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { Board } from '../components/Board/Board';
import { Note } from '../components/Board/Note';
import { DndProvider } from 'react-dnd';
import { HTML5Backend } from 'react-dnd-html5-backend';

const mockBoard = {
  id: 1,
  name: 'Test Board',
  description: 'A test board',
  template_type: 'start_stop_continue',
  is_template: false,
  created_at: '2023-01-01T00:00:00Z',
  updated_at: '2023-01-01T00:00:00Z',
  created_by: 1,
};

describe('Board Component', () => {
  it('renders board name and description', () => {
    render(
      <DndProvider backend={HTML5Backend}>
        <Board board={mockBoard} />
      </DndProvider>
    );
    
    expect(screen.getByText('Test Board')).toBeInTheDocument();
    expect(screen.getByText('A test board')).toBeInTheDocument();
  });

  it('renders note component correctly', () => {
    const mockNote = {
      id: 1,
      content: 'Test note content',
      author: { username: 'testuser' },
      is_anonymous: false,
      color: '#f1c40f',
    };

    render(
      <DndProvider backend={HTML5Backend}>
        <Note note={mockNote} onMove={jest.fn()} />
      </DndProvider>
    );

    expect(screen.getByText('Test note content')).toBeInTheDocument();
    expect(screen.getByText('testuser')).toBeInTheDocument();
  });
});
```

### Integration Testing (Cypress)

```javascript
// frontend/cypress/e2e/retrospective.cy.ts
describe('Retrospective Board E2E Tests', () => {
  beforeEach(() => {
    cy.visit('/login');
    cy.get('[data-cy=username]').type('testuser');
    cy.get('[data-cy=password]').type('testpassword');
    cy.get('[data-cy=login-button]').click();
    cy.url().should('include', '/dashboard');
  });

  it('should create a new board and add notes', () => {
    cy.get('[data-cy=create-board-button]').click();
    cy.get('[data-cy=board-name-input]').type('Sprint Retrospective');
    cy.get('[data-cy=board-description-input]').type('Retrospective for sprint 1');
    cy.get('[data-cy=save-board-button]').click();
    
    cy.url().should('include', '/boards/');
    cy.get('[data-cy=board-title]').should('contain', 'Sprint Retrospective');
    
    // Add a note to the first column
    cy.get('[data-cy=column-1] [data-cy=add-note-button]').click();
    cy.get('[data-cy=note-content-input]').type('We should improve our testing coverage');
    cy.get('[data-cy=save-note-button]').click();
    
    cy.get('[data-cy=note-content]').should('contain', 'We should improve our testing coverage');
  });

  it('should allow drag and drop of notes between columns', () => {
    cy.visit('/boards/1');
    
    // Drag note from first column to second column
    cy.get('[data-cy=note-1]').trigger('dragstart');
    cy.get('[data-cy=column-2]').trigger('drop');
    
    // Verify note has moved
    cy.get('[data-cy=column-2] [data-cy=note-1]').should('exist');
  });
});
```

## Deployment

### Docker Configuration

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "retrospective.wsgi:application"]
```

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine as build

WORKDIR /app
COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/retrospective
    depends_on:
      - db
    volumes:
      - ./backend:/app

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: retrospective
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### Hosting Recommendations

1. **Backend (Django)**: 
   - AWS Elastic Beanstalk or Heroku for simple deployment
   - AWS RDS for PostgreSQL database
   - Redis for caching and WebSocket support

2. **Frontend (React)**:
   - Vercel or Netlify for static hosting
   - CDN for asset delivery

3. **Database**:
   - AWS RDS PostgreSQL or Google Cloud SQL
   - Connection pooling with PgBouncer for performance

4. **Real-time Features**:
   - Redis for Django Channels layer
   - Consider dedicated WebSocket hosting for high-traffic scenarios

## Maintenance

### Performance Optimization

1. **Database Indexing**:
   ```python
   # Add database indexes for frequently queried fields
   class Board(models.Model):
       name = models.CharField(max_length=255, db_index=True)
       created_by = models.ForeignKey(User, on_delete=models.CASCADE, db_index=True)
       created_at = models.DateTimeField(auto_now_add=True, db_index=True)
   ```

2. **Caching Strategy**:
   ```python
   # Use Django's cache framework for frequently accessed data
   from django.core.cache import cache
   
   def get_board_analytics(board_id):
       cache_key = f'board_analytics_{board_id}'
       result = cache.get(cache_key)
       
       if not result:
           result = calculate_board_analytics(board_id)
           cache.set(cache_key, result, 300)  # Cache for 5 minutes
       
       return result
   ```

3. **Pagination**:
   ```python
   # Implement pagination for large datasets
   class BoardListView(generics.ListAPIView):
       serializer_class = BoardSerializer
       pagination_class = PageNumberPagination
       
       def get_queryset(self):
           return Board.objects.filter(created_by=self.request.user)
   ```

### Monitoring and Error Tracking

1. **Sentry Integration**:
   ```python
   # settings.py
   import sentry_sdk
   from sentry_sdk.integrations.django import DjangoIntegration
   
   sentry_sdk.init(
       dsn="YOUR_SENTRY_DSN",
       integrations=[DjangoIntegration()],
       traces_sample_rate=1.0,
       send_default_pii=True
   )
   ```

2. **Health Checks**:
   ```python
   # views.py
   from django.http import JsonResponse
   from django.db import connection
   
   def health_check(request):
       try:
           # Check database connection
           connection.ensure_connection()
           db_status = 'healthy'
       except Exception as e:
           db_status = f'unhealthy: {str(e)}'
       
       return JsonResponse({
           'status': 'healthy' if db_status == 'healthy' else 'unhealthy',
           'database': db_status,
       })
   ```

### Security Best Practices

1. **AES-256 Encryption for Anonymous Feedback**:
   ```python
   # encryption.py
   from cryptography.fernet import Fernet
   from django.conf import settings
   
   def encrypt_anonymous_data(data):
       key = settings.ANONYMOUS_ENCRYPTION_KEY
       f = Fernet(key)
       return f.encrypt(data.encode())
   
   def decrypt_anonymous_data(encrypted_data):
       key = settings.ANONYMOUS_ENCRYPTION_KEY
       f = Fernet(key)
       return f.decrypt(encrypted_data).decode()
   ```

2. **Rate Limiting**:
   ```python
   # settings.py
   REST_FRAMEWORK = {
       'DEFAULT_THROTTLE_CLASSES': [
           'rest_framework.throttling.AnonRateThrottle',
           'rest_framework.throttling.UserRateThrottle'
       ],
       'DEFAULT_THROTTLE_RATES': {
           'anon': '100/hour',
           'user': '1000/hour'
       }
   }
   ```

3. **CSRF Protection**:
   ```python
   # settings.py
   MIDDLEWARE = [
       'django.middleware.csrf.CsrfViewMiddleware',
       # ... other middleware
   ]
   
   CSRF_COOKIE_SECURE = True
   CSRF_COOKIE_HTTPONLY = True
   CSRF_COOKIE_SAMESITE = 'Strict'
   ```

This comprehensive guide provides a detailed roadmap for building a professional retrospective board application with all the requested features. The architecture leverages Django's strengths for backend development while using React for a modern, responsive frontend experience.