from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import models, transaction
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from datetime import timedelta
import copy

from teams.models import Team, TeamMembership
from .models import Board, Column, BoardParticipant, BoardTemplate
from .serializers import (
    BoardSerializer, BoardListSerializer, ColumnSerializer,
    CreateColumnSerializer, BoardTemplateSerializer, DuplicateBoardSerializer,
    TimerControlSerializer
)

User = get_user_model()


class BoardListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return BoardListSerializer
        return BoardSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = Board.objects.filter(
            models.Q(created_by=user) |
            models.Q(team__teammembership__user=user, team__teammembership__is_active=True)
        ).distinct()
        
        # Filter parameters
        team_id = self.request.query_params.get('team')
        is_archived = self.request.query_params.get('archived', 'false').lower() == 'true'
        template_type = self.request.query_params.get('template')
        
        if team_id:
            queryset = queryset.filter(team_id=team_id)
        
        queryset = queryset.filter(is_archived=is_archived)
        
        if template_type:
            queryset = queryset.filter(template_type=template_type)
        
        return queryset


class BoardDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BoardSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return Board.objects.filter(
            models.Q(created_by=user) |
            models.Q(team__teammembership__user=user, team__teammembership__is_active=True)
        ).distinct()
    
    def retrieve(self, request, *args, **kwargs):
        board = self.get_object()
        
        # Track user as participant
        participant, created = BoardParticipant.objects.get_or_create(
            board=board,
            user=request.user,
            defaults={'is_active': True}
        )
        
        if not created:
            participant.is_active = True
            participant.last_seen = timezone.now()
            participant.save()
        
        return super().retrieve(request, *args, **kwargs)
    
    def perform_destroy(self, instance):
        # Archive instead of delete
        instance.is_archived = True
        instance.save()


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def duplicate_board(request, board_id):
    original_board = get_object_or_404(
        Board.objects.filter(
            models.Q(created_by=request.user) |
            models.Q(team__teammembership__user=request.user, team__teammembership__is_active=True)
        ),
        id=board_id
    )
    
    serializer = DuplicateBoardSerializer(data=request.data, context={'request': request})
    
    if serializer.is_valid():
        with transaction.atomic():
            # Create new board
            new_board = Board.objects.create(
                name=serializer.validated_data['name'],
                description=original_board.description,
                template_type=original_board.template_type,
                created_by=request.user,
                team=serializer.validated_data.get('team'),
                settings=copy.deepcopy(original_board.settings),
                is_anonymous_allowed=original_board.is_anonymous_allowed,
                is_voting_enabled=original_board.is_voting_enabled
            )
            
            # Duplicate columns
            column_mapping = {}
            for column in original_board.columns.filter(is_active=True):
                new_column = Column.objects.create(
                    board=new_board,
                    name=column.name,
                    order=column.order,
                    color=column.color,
                    settings=copy.deepcopy(column.settings)
                )
                column_mapping[column.id] = new_column
            
            # Optionally duplicate notes
            if serializer.validated_data.get('include_notes'):
                for column in original_board.columns.filter(is_active=True):
                    new_column = column_mapping[column.id]
                    for note in column.notes.filter(is_deleted=False):
                        # Import Note model when needed
                        from notes.models import Note
                        Note.objects.create(
                            board=new_board,
                            column=new_column,
                            content=note.content,
                            author=request.user,  # Change ownership to duplicator
                            color=note.color,
                            tags=copy.deepcopy(note.tags),
                            position_x=note.position_x,
                            position_y=note.position_y
                        )
        
        return Response(
            BoardSerializer(new_board, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ColumnListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CreateColumnSerializer
        return ColumnSerializer
    
    def get_queryset(self):
        board_id = self.kwargs['board_id']
        board = get_object_or_404(
            Board.objects.filter(
                models.Q(created_by=self.request.user) |
                models.Q(team__teammembership__user=self.request.user, team__teammembership__is_active=True)
            ),
            id=board_id
        )
        return board.columns.filter(is_active=True)
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        board_id = self.kwargs['board_id']
        context['board'] = get_object_or_404(Board, id=board_id)
        return context


class ColumnDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ColumnSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Column.objects.filter(
            board__created_by=self.request.user,
            is_active=True
        ) | Column.objects.filter(
            board__team__teammembership__user=self.request.user,
            board__team__teammembership__is_active=True,
            is_active=True
        )
    
    def perform_destroy(self, instance):
        # Soft delete
        instance.is_active = False
        instance.save()


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def reorder_columns(request, board_id):
    board = get_object_or_404(
        Board.objects.filter(
            models.Q(created_by=request.user) |
            models.Q(team__teammembership__user=request.user, team__teammembership__is_active=True)
        ),
        id=board_id
    )
    
    column_orders = request.data.get('column_orders', [])
    
    if not isinstance(column_orders, list):
        return Response(
            {'error': 'column_orders must be a list'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    with transaction.atomic():
        for item in column_orders:
            if 'id' in item and 'order' in item:
                try:
                    column = board.columns.get(id=item['id'], is_active=True)
                    column.order = item['order']
                    column.save()
                except Column.DoesNotExist:
                    pass
    
    return Response({'message': 'Column order updated successfully'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def control_timer(request, board_id):
    board = get_object_or_404(
        Board.objects.filter(
            models.Q(created_by=request.user) |
            models.Q(team__teammembership__user=request.user, team__teammembership__is_active=True)
        ),
        id=board_id
    )
    
    serializer = TimerControlSerializer(data=request.data)
    
    if serializer.is_valid():
        action = serializer.validated_data['action']
        
        if action == 'start':
            duration = serializer.validated_data.get('duration', 15)  # Default 15 minutes
            board.timer_duration = duration
            board.timer_started_at = timezone.now()
            board.timer_is_active = True
            
        elif action == 'pause':
            board.timer_is_active = False
            
        elif action == 'reset':
            board.timer_started_at = None
            board.timer_is_active = False
            board.timer_duration = None
        
        board.save()
        
        return Response({
            'timer_duration': board.timer_duration,
            'timer_started_at': board.timer_started_at,
            'timer_is_active': board.timer_is_active
        })
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BoardTemplateListCreateView(generics.ListCreateAPIView):
    serializer_class = BoardTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Return public templates and user's own templates
        return BoardTemplate.objects.filter(
            models.Q(is_public=True) |
            models.Q(created_by=self.request.user)
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_board_from_template(request, template_id):
    template = get_object_or_404(
        BoardTemplate.objects.filter(
            models.Q(is_public=True) |
            models.Q(created_by=request.user)
        ),
        id=template_id
    )
    
    board_data = request.data.copy()
    board_data['template_type'] = 'custom'
    
    serializer = BoardSerializer(data=board_data, context={'request': request})
    
    if serializer.is_valid():
        with transaction.atomic():
            board = serializer.save()
            
            # Create columns from template data
            for column_data in template.template_data.get('columns', []):
                Column.objects.create(
                    board=board,
                    name=column_data['name'],
                    color=column_data.get('color', '#3498db'),
                    order=column_data['order'],
                    settings=column_data.get('settings', {})
                )
            
            # Increment usage count
            template.usage_count += 1
            template.save()
        
        return Response(
            BoardSerializer(board, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def leave_board(request, board_id):
    """Remove user from board participants"""
    board = get_object_or_404(Board, id=board_id)
    
    try:
        participant = BoardParticipant.objects.get(
            board=board,
            user=request.user
        )
        participant.is_active = False
        participant.save()
    except BoardParticipant.DoesNotExist:
        pass
    
    return Response({'message': 'Left board successfully'})