from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import (
    Note, NoteGroup, Vote, Comment, ActionItem, NoteAttachment,
    IcebreakerQuestion, IcebreakerResponse, ROTIRating
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']


class VoteSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Vote
        fields = ['id', 'vote_type', 'created_at', 'weight', 'user']
        read_only_fields = ['created_at', 'user']


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    replies = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = [
            'id', 'content', 'author', 'is_anonymous', 'created_at', 
            'updated_at', 'parent', 'replies'
        ]
        read_only_fields = ['created_at', 'updated_at', 'author']
    
    def get_replies(self, obj):
        if obj.replies.filter(is_deleted=False).exists():
            return CommentSerializer(
                obj.replies.filter(is_deleted=False),
                many=True,
                context=self.context
            ).data
        return []
    
    def create(self, validated_data):
        user = self.context['request'].user
        note = self.context['note']
        
        # Handle anonymous comments
        if validated_data.get('is_anonymous'):
            validated_data['author'] = None
        else:
            validated_data['author'] = user
            
        return Comment.objects.create(
            note=note,
            **validated_data
        )


class NoteAttachmentSerializer(serializers.ModelSerializer):
    uploaded_by = UserSerializer(read_only=True)
    
    class Meta:
        model = NoteAttachment
        fields = [
            'id', 'file', 'original_filename', 'file_size', 
            'content_type', 'uploaded_by', 'uploaded_at'
        ]
        read_only_fields = ['uploaded_by', 'uploaded_at', 'file_size', 'content_type']


class ActionItemSerializer(serializers.ModelSerializer):
    assignee = UserSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    assignee_id = serializers.IntegerField(write_only=True)
    is_overdue = serializers.ReadOnlyField()
    
    class Meta:
        model = ActionItem
        fields = [
            'id', 'description', 'assignee', 'assignee_id', 'status', 
            'priority', 'due_date', 'created_at', 'updated_at', 
            'created_by', 'jira_issue_key', 'trello_card_id',
            'estimated_hours', 'actual_hours', 'tags', 'is_overdue'
        ]
        read_only_fields = ['created_at', 'updated_at', 'created_by']
    
    def create(self, validated_data):
        assignee_id = validated_data.pop('assignee_id')
        assignee = User.objects.get(id=assignee_id)
        
        return ActionItem.objects.create(
            assignee=assignee,
            created_by=self.context['request'].user,
            **validated_data
        )


class NoteGroupSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    note_count = serializers.SerializerMethodField()
    
    class Meta:
        model = NoteGroup
        fields = [
            'id', 'name', 'color', 'created_at', 'created_by',
            'position_x', 'position_y', 'note_count'
        ]
        read_only_fields = ['created_at', 'created_by']
    
    def get_note_count(self, obj):
        return obj.notes.filter(is_deleted=False).count()
    
    def create(self, validated_data):
        board = self.context['board']
        user = self.context['request'].user
        
        return NoteGroup.objects.create(
            board=board,
            created_by=user,
            **validated_data
        )


class NoteSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    votes = VoteSerializer(many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    attachments = NoteAttachmentSerializer(many=True, read_only=True)
    action_items = ActionItemSerializer(many=True, read_only=True)
    group = NoteGroupSerializer(read_only=True)
    vote_score = serializers.ReadOnlyField()
    user_vote = serializers.SerializerMethodField()
    comment_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Note
        fields = [
            'id', 'content', 'author', 'is_anonymous', 'created_at', 
            'updated_at', 'position_x', 'position_y', 'color', 'tags',
            'group', 'votes', 'comments', 'attachments', 'action_items',
            'vote_score', 'user_vote', 'comment_count'
        ]
        read_only_fields = ['created_at', 'updated_at', 'author']
    
    def get_user_vote(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            vote = obj.votes.filter(user=request.user).first()
            return VoteSerializer(vote).data if vote else None
        return None
    
    def get_comment_count(self, obj):
        return obj.comments.filter(is_deleted=False).count()
    
    def create(self, validated_data):
        board = self.context['board']
        column = self.context['column']
        user = self.context['request'].user
        
        # Handle anonymous notes
        if validated_data.get('is_anonymous'):
            if not board.is_anonymous_allowed:
                raise serializers.ValidationError("Anonymous notes are not allowed on this board.")
            validated_data['author'] = None
        else:
            validated_data['author'] = user
            
        return Note.objects.create(
            board=board,
            column=column,
            **validated_data
        )


class CreateNoteSerializer(serializers.ModelSerializer):
    """Simplified serializer for creating notes"""
    class Meta:
        model = Note
        fields = ['content', 'is_anonymous', 'color', 'tags', 'position_x', 'position_y']
    
    def create(self, validated_data):
        board = self.context['board']
        column = self.context['column']
        user = self.context['request'].user
        
        # Handle anonymous notes
        if validated_data.get('is_anonymous'):
            if not board.is_anonymous_allowed:
                raise serializers.ValidationError("Anonymous notes are not allowed on this board.")
            validated_data['author'] = None
        else:
            validated_data['author'] = user
            
        return Note.objects.create(
            board=board,
            column=column,
            **validated_data
        )


class MoveNoteSerializer(serializers.Serializer):
    column_id = serializers.IntegerField()
    position_x = serializers.FloatField(required=False)
    position_y = serializers.FloatField(required=False)
    
    def validate_column_id(self, value):
        note = self.context['note']
        try:
            from boards.models import Column
            column = Column.objects.get(
                id=value,
                board=note.board,
                is_active=True
            )
            return column
        except Column.DoesNotExist:
            raise serializers.ValidationError("Invalid column.")


class GroupNotesSerializer(serializers.Serializer):
    note_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=2
    )
    group_name = serializers.CharField(max_length=255)
    group_color = serializers.CharField(max_length=7, default='#e0e0e0')


class VoteCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ['vote_type']
    
    def create(self, validated_data):
        note = self.context['note']
        user = self.context['request'].user
        
        # Check if board allows voting
        if not note.board.is_voting_enabled:
            raise serializers.ValidationError("Voting is not enabled on this board.")
        
        # Remove existing vote if any
        Vote.objects.filter(note=note, user=user).delete()
        
        return Vote.objects.create(
            note=note,
            user=user,
            **validated_data
        )


class IcebreakerQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = IcebreakerQuestion
        fields = ['id', 'question', 'category', 'difficulty', 'usage_count']


class IcebreakerResponseSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    question = IcebreakerQuestionSerializer(read_only=True)
    
    class Meta:
        model = IcebreakerResponse
        fields = ['id', 'question', 'user', 'response', 'created_at']
        read_only_fields = ['created_at', 'user']


class ROTIRatingSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = ROTIRating
        fields = ['id', 'rating', 'comment', 'user', 'created_at']
        read_only_fields = ['created_at', 'user']
    
    def create(self, validated_data):
        board = self.context['board']
        user = self.context['request'].user
        
        # Update existing rating or create new one
        rating, created = ROTIRating.objects.update_or_create(
            board=board,
            user=user,
            defaults=validated_data
        )
        return rating


class BoardNotesSerializer(serializers.Serializer):
    """Serializer for bulk note operations"""
    notes = NoteSerializer(many=True, read_only=True)
    total_notes = serializers.IntegerField(read_only=True)
    notes_by_column = serializers.DictField(read_only=True)