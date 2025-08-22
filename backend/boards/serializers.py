from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.db import models
from .models import Board, Column, BoardParticipant, BoardTemplate

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']


class ColumnSerializer(serializers.ModelSerializer):
    note_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Column
        fields = ['id', 'name', 'order', 'color', 'settings', 'is_active', 'note_count']
        
    def get_note_count(self, obj):
        return obj.notes.filter(is_deleted=False).count() if hasattr(obj, 'notes') else 0


class BoardParticipantSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = BoardParticipant
        fields = ['id', 'user', 'joined_at', 'last_seen', 'is_active', 'cursor_position']


class BoardSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    columns = ColumnSerializer(many=True, read_only=True)
    participants = BoardParticipantSerializer(many=True, read_only=True)
    active_participants_count = serializers.SerializerMethodField()
    note_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Board
        fields = [
            'id', 'name', 'description', 'template_type', 'is_template',
            'created_at', 'updated_at', 'created_by', 'team', 'team_name',
            'settings', 'is_anonymous_allowed', 'is_voting_enabled', 'is_archived',
            'timer_duration', 'timer_started_at', 'timer_is_active',
            'columns', 'participants', 'active_participants_count', 'note_count'
        ]
        read_only_fields = ['created_at', 'updated_at', 'created_by']
    
    def get_active_participants_count(self, obj):
        return obj.participants.filter(is_active=True).count()
    
    def get_note_count(self, obj):
        return sum(column.notes.filter(is_deleted=False).count() 
                  for column in obj.columns.all() if hasattr(column, 'notes'))
    
    def create(self, validated_data):
        user = self.context['request'].user
        board = Board.objects.create(created_by=user, **validated_data)
        
        # Create default columns based on template
        template_columns = board.get_template_columns()
        for col_data in template_columns:
            Column.objects.create(
                board=board,
                name=col_data['name'],
                color=col_data['color'],
                order=col_data['order']
            )
        
        return board


class BoardListSerializer(serializers.ModelSerializer):
    """Simplified serializer for board lists"""
    created_by = UserSerializer(read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    column_count = serializers.SerializerMethodField()
    note_count = serializers.SerializerMethodField()
    last_activity = serializers.SerializerMethodField()
    
    class Meta:
        model = Board
        fields = [
            'id', 'name', 'description', 'template_type', 'created_at', 
            'updated_at', 'created_by', 'team', 'team_name', 'is_archived',
            'column_count', 'note_count', 'last_activity'
        ]
    
    def get_column_count(self, obj):
        return obj.columns.filter(is_active=True).count()
    
    def get_note_count(self, obj):
        return sum(column.notes.filter(is_deleted=False).count() 
                  for column in obj.columns.all() if hasattr(column, 'notes'))
    
    def get_last_activity(self, obj):
        # This would typically come from the last note/comment update
        return obj.updated_at


class CreateColumnSerializer(serializers.ModelSerializer):
    class Meta:
        model = Column
        fields = ['name', 'color', 'settings']
    
    def create(self, validated_data):
        board = self.context['board']
        
        # Get the next order number
        max_order = board.columns.aggregate(
            max_order=models.Max('order')
        )['max_order'] or -1
        
        return Column.objects.create(
            board=board,
            order=max_order + 1,
            **validated_data
        )


class BoardTemplateSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    
    class Meta:
        model = BoardTemplate
        fields = [
            'id', 'name', 'description', 'template_data', 'is_public',
            'created_by', 'created_at', 'usage_count'
        ]
        read_only_fields = ['created_at', 'created_by', 'usage_count']
    
    def create(self, validated_data):
        user = self.context['request'].user
        return BoardTemplate.objects.create(created_by=user, **validated_data)


class DuplicateBoardSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    team = serializers.IntegerField(required=False, allow_null=True)
    include_notes = serializers.BooleanField(default=False)
    
    def validate_team(self, value):
        if value is not None:
            request = self.context.get('request')
            if request and request.user:
                from teams.models import Team
                try:
                    team = Team.objects.get(
                        id=value,
                        teammembership__user=request.user,
                        teammembership__is_active=True,
                        is_active=True
                    )
                    return team
                except Team.DoesNotExist:
                    raise serializers.ValidationError("Team not found or you don't have access to it.")
        return None


class TimerControlSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['start', 'pause', 'reset'])
    duration = serializers.IntegerField(required=False, min_value=1, max_value=180)  # Max 3 hours