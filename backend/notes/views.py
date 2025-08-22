from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.db import transaction, models
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from boards.models import Board, Column
from .models import Note, NoteGroup, Vote, Comment, ActionItem, IcebreakerQuestion, IcebreakerResponse, ROTIRating
from .serializers import (
    NoteSerializer, CreateNoteSerializer, MoveNoteSerializer, GroupNotesSerializer,
    VoteCreateSerializer, CommentSerializer, ActionItemSerializer, NoteGroupSerializer,
    IcebreakerQuestionSerializer, IcebreakerResponseSerializer, ROTIRatingSerializer
)

User = get_user_model()


class BoardNotesListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CreateNoteSerializer
        return NoteSerializer
    
    def get_queryset(self):
        board_id = self.kwargs['board_id']
        board = get_object_or_404(
            Board.objects.filter(
                models.Q(created_by=self.request.user) |
                models.Q(team__teammembership__user=self.request.user, team__teammembership__is_active=True)
            ),
            id=board_id
        )
        
        queryset = Note.objects.filter(board=board, is_deleted=False)
        
        # Filter by column if specified
        column_id = self.request.query_params.get('column')
        if column_id:
            queryset = queryset.filter(column_id=column_id)
        
        return queryset.select_related('author', 'column', 'group').prefetch_related('votes', 'comments')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        board_id = self.kwargs['board_id']
        column_id = self.kwargs.get('column_id') or self.request.data.get('column_id')
        
        context['board'] = get_object_or_404(Board, id=board_id)
        if column_id:
            context['column'] = get_object_or_404(Column, id=column_id, board_id=board_id)
        
        return context


class ColumnNotesListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CreateNoteSerializer
        return NoteSerializer
    
    def get_queryset(self):
        board_id = self.kwargs['board_id']
        column_id = self.kwargs['column_id']
        
        # Verify access to board
        board = get_object_or_404(
            Board.objects.filter(
                models.Q(created_by=self.request.user) |
                models.Q(team__teammembership__user=self.request.user, team__teammembership__is_active=True)
            ),
            id=board_id
        )
        
        return Note.objects.filter(
            board=board,
            column_id=column_id,
            is_deleted=False
        ).select_related('author', 'column', 'group').prefetch_related('votes', 'comments')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        board_id = self.kwargs['board_id']
        column_id = self.kwargs['column_id']
        
        context['board'] = get_object_or_404(Board, id=board_id)
        context['column'] = get_object_or_404(Column, id=column_id, board_id=board_id)
        
        return context


class NoteDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = NoteSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Note.objects.filter(
            models.Q(board__created_by=self.request.user) |
            models.Q(board__team__teammembership__user=self.request.user, board__team__teammembership__is_active=True),
            is_deleted=False
        )
    
    def perform_destroy(self, instance):
        # Soft delete
        instance.is_deleted = True
        instance.save()


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def move_note(request, note_id):
    note = get_object_or_404(
        Note.objects.filter(
            models.Q(board__created_by=request.user) |
            models.Q(board__team__teammembership__user=request.user, board__team__teammembership__is_active=True),
            is_deleted=False
        ),
        id=note_id
    )
    
    serializer = MoveNoteSerializer(
        data=request.data,
        context={'note': note}
    )
    
    if serializer.is_valid():
        note.column = serializer.validated_data['column_id']
        if 'position_x' in serializer.validated_data:
            note.position_x = serializer.validated_data['position_x']
        if 'position_y' in serializer.validated_data:
            note.position_y = serializer.validated_data['position_y']
        note.save()
        
        return Response(NoteSerializer(note, context={'request': request}).data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def group_notes(request, board_id):
    board = get_object_or_404(
        Board.objects.filter(
            models.Q(created_by=request.user) |
            models.Q(team__teammembership__user=request.user, team__teammembership__is_active=True)
        ),
        id=board_id
    )
    
    serializer = GroupNotesSerializer(data=request.data)
    
    if serializer.is_valid():
        note_ids = serializer.validated_data['note_ids']
        group_name = serializer.validated_data['group_name']
        group_color = serializer.validated_data['group_color']
        
        # Verify all notes belong to the board
        notes = Note.objects.filter(
            id__in=note_ids,
            board=board,
            is_deleted=False
        )
        
        if notes.count() != len(note_ids):
            return Response(
                {'error': 'Some notes not found or not accessible.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        with transaction.atomic():
            # Create note group
            group = NoteGroup.objects.create(
                name=group_name,
                board=board,
                color=group_color,
                created_by=request.user
            )
            
            # Assign notes to group
            notes.update(group=group)
        
        return Response(NoteGroupSerializer(group).data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def vote_note(request, note_id):
    note = get_object_or_404(
        Note.objects.filter(
            models.Q(board__created_by=request.user) |
            models.Q(board__team__teammembership__user=request.user, board__team__teammembership__is_active=True),
            is_deleted=False
        ),
        id=note_id
    )
    
    serializer = VoteCreateSerializer(
        data=request.data,
        context={'note': note, 'request': request}
    )
    
    if serializer.is_valid():
        vote = serializer.save()
        return Response(VoteCreateSerializer(vote).data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def remove_vote(request, note_id):
    note = get_object_or_404(
        Note.objects.filter(
            models.Q(board__created_by=request.user) |
            models.Q(board__team__teammembership__user=request.user, board__team__teammembership__is_active=True),
            is_deleted=False
        ),
        id=note_id
    )
    
    try:
        vote = Vote.objects.get(note=note, user=request.user)
        vote.delete()
        return Response({'message': 'Vote removed successfully'})
    except Vote.DoesNotExist:
        return Response(
            {'error': 'No vote found to remove'},
            status=status.HTTP_404_NOT_FOUND
        )


class NoteCommentsListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        note_id = self.kwargs['note_id']
        note = get_object_or_404(
            Note.objects.filter(
                models.Q(board__created_by=self.request.user) |
                models.Q(board__team__teammembership__user=self.request.user, board__team__teammembership__is_active=True),
                is_deleted=False
            ),
            id=note_id
        )
        
        return Comment.objects.filter(
            note=note,
            is_deleted=False,
            parent__isnull=True  # Only top-level comments
        ).select_related('author')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        note_id = self.kwargs['note_id']
        context['note'] = get_object_or_404(Note, id=note_id)
        return context


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Comment.objects.filter(
            models.Q(note__board__created_by=self.request.user) |
            models.Q(note__board__team__teammembership__user=self.request.user, note__board__team__teammembership__is_active=True),
            is_deleted=False
        )
    
    def perform_destroy(self, instance):
        # Soft delete
        instance.is_deleted = True
        instance.save()


class BoardActionItemsListCreateView(generics.ListCreateAPIView):
    serializer_class = ActionItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        board_id = self.kwargs['board_id']
        board = get_object_or_404(
            Board.objects.filter(
                models.Q(created_by=self.request.user) |
                models.Q(team__teammembership__user=self.request.user, team__teammembership__is_active=True)
            ),
            id=board_id
        )
        
        queryset = ActionItem.objects.filter(board=board)
        
        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by assignee
        assignee_id = self.request.query_params.get('assignee')
        if assignee_id:
            queryset = queryset.filter(assignee_id=assignee_id)
        
        return queryset.select_related('assignee', 'created_by', 'note')
    
    def perform_create(self, serializer):
        board_id = self.kwargs['board_id']
        board = get_object_or_404(Board, id=board_id)
        serializer.save(board=board)


class ActionItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ActionItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ActionItem.objects.filter(
            models.Q(board__created_by=self.request.user) |
            models.Q(board__team__teammembership__user=self.request.user, board__team__teammembership__is_active=True)
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def icebreaker_questions(request):
    questions = IcebreakerQuestion.objects.filter(is_active=True)
    
    category = request.query_params.get('category')
    if category:
        questions = questions.filter(category=category)
    
    difficulty = request.query_params.get('difficulty')
    if difficulty:
        questions = questions.filter(difficulty=difficulty)
    
    # Get random question if requested
    if request.query_params.get('random') == 'true':
        questions = questions.order_by('?')[:1]
    
    serializer = IcebreakerQuestionSerializer(questions, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_roti_rating(request, board_id):
    board = get_object_or_404(
        Board.objects.filter(
            models.Q(created_by=request.user) |
            models.Q(team__teammembership__user=request.user, team__teammembership__is_active=True)
        ),
        id=board_id
    )
    
    serializer = ROTIRatingSerializer(
        data=request.data,
        context={'board': board, 'request': request}
    )
    
    if serializer.is_valid():
        rating = serializer.save()
        return Response(ROTIRatingSerializer(rating).data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def board_roti_summary(request, board_id):
    board = get_object_or_404(
        Board.objects.filter(
            models.Q(created_by=request.user) |
            models.Q(team__teammembership__user=request.user, team__teammembership__is_active=True)
        ),
        id=board_id
    )
    
    ratings = ROTIRating.objects.filter(board=board)
    
    summary = {
        'total_responses': ratings.count(),
        'average_rating': ratings.aggregate(avg=models.Avg('rating'))['avg'] or 0,
        'rating_distribution': {
            str(i): ratings.filter(rating=i).count() 
            for i in range(1, 6)
        },
        'comments': [
            {'rating': r.rating, 'comment': r.comment, 'user': r.user.username}
            for r in ratings.filter(comment__isnull=False).exclude(comment='')
        ]
    }
    
    return Response(summary)