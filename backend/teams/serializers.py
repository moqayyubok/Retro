from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Team, TeamMembership, TeamInvitation

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']


class TeamMembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = TeamMembership
        fields = ['id', 'user', 'role', 'joined_at', 'is_active']


class TeamSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    members_detail = TeamMembershipSerializer(source='teammembership_set', many=True, read_only=True)
    member_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Team
        fields = [
            'id', 'name', 'description', 'created_at', 'created_by', 
            'members_detail', 'member_count', 'is_active'
        ]
        read_only_fields = ['created_at', 'created_by']
    
    def get_member_count(self, obj):
        return obj.teammembership_set.filter(is_active=True).count()
    
    def create(self, validated_data):
        user = self.context['request'].user
        team = Team.objects.create(created_by=user, **validated_data)
        
        # Add creator as admin
        TeamMembership.objects.create(
            team=team,
            user=user,
            role='admin'
        )
        
        return team


class TeamInvitationSerializer(serializers.ModelSerializer):
    team = TeamSerializer(read_only=True)
    invited_by = UserSerializer(read_only=True)
    
    class Meta:
        model = TeamInvitation
        fields = [
            'id', 'team', 'email', 'invited_by', 'status', 
            'created_at', 'expires_at', 'token'
        ]
        read_only_fields = ['created_at', 'invited_by', 'token']


class InviteUserSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role = serializers.ChoiceField(choices=TeamMembership.ROLE_CHOICES, default='member')
    
    def validate_email(self, value):
        # Check if user already exists in the team
        team = self.context.get('team')
        if team and team.members.filter(email=value).exists():
            raise serializers.ValidationError("User is already a member of this team.")
        
        return value