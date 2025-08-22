from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from datetime import timedelta
import uuid

from .models import Team, TeamMembership, TeamInvitation
from .serializers import (
    TeamSerializer, TeamMembershipSerializer, TeamInvitationSerializer,
    InviteUserSerializer
)

User = get_user_model()


class TeamListCreateView(generics.ListCreateAPIView):
    serializer_class = TeamSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Return teams where user is a member
        return Team.objects.filter(
            teammembership__user=self.request.user,
            teammembership__is_active=True,
            is_active=True
        ).distinct()


class TeamDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TeamSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Team.objects.filter(
            teammembership__user=self.request.user,
            teammembership__is_active=True,
            is_active=True
        ).distinct()
    
    def perform_destroy(self, instance):
        # Check if user is admin
        membership = get_object_or_404(
            TeamMembership,
            team=instance,
            user=self.request.user,
            role='admin',
            is_active=True
        )
        # Soft delete
        instance.is_active = False
        instance.save()


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def invite_user(request, team_id):
    team = get_object_or_404(Team, id=team_id, is_active=True)
    
    # Check if user has admin privileges
    membership = get_object_or_404(
        TeamMembership,
        team=team,
        user=request.user,
        is_active=True
    )
    
    if membership.role not in ['admin']:
        return Response(
            {'error': 'You do not have permission to invite users to this team.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    serializer = InviteUserSerializer(
        data=request.data,
        context={'team': team}
    )
    
    if serializer.is_valid():
        email = serializer.validated_data['email']
        
        # Check if there's already a pending invitation
        existing_invitation = TeamInvitation.objects.filter(
            team=team,
            email=email,
            status='pending',
            expires_at__gt=timezone.now()
        ).first()
        
        if existing_invitation:
            return Response(
                {'error': 'An invitation has already been sent to this email.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create invitation
        invitation = TeamInvitation.objects.create(
            team=team,
            email=email,
            invited_by=request.user,
            expires_at=timezone.now() + timedelta(days=7),
            token=uuid.uuid4()
        )
        
        # TODO: Send email notification
        
        return Response(
            TeamInvitationSerializer(invitation).data,
            status=status.HTTP_201_CREATED
        )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def accept_invitation(request, token):
    invitation = get_object_or_404(
        TeamInvitation,
        token=token,
        status='pending',
        expires_at__gt=timezone.now()
    )
    
    # Check if the current user's email matches the invitation
    if request.user.email != invitation.email:
        return Response(
            {'error': 'This invitation is not for your email address.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Check if user is already a member
    existing_membership = TeamMembership.objects.filter(
        team=invitation.team,
        user=request.user
    ).first()
    
    if existing_membership:
        if existing_membership.is_active:
            return Response(
                {'error': 'You are already a member of this team.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        else:
            # Reactivate membership
            existing_membership.is_active = True
            existing_membership.joined_at = timezone.now()
            existing_membership.save()
    else:
        # Create new membership
        TeamMembership.objects.create(
            team=invitation.team,
            user=request.user,
            role='member'
        )
    
    # Update invitation status
    invitation.status = 'accepted'
    invitation.save()
    
    return Response({
        'message': 'Successfully joined the team.',
        'team': TeamSerializer(invitation.team).data
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def team_members(request, team_id):
    team = get_object_or_404(Team, id=team_id, is_active=True)
    
    # Check if user is a member
    get_object_or_404(
        TeamMembership,
        team=team,
        user=request.user,
        is_active=True
    )
    
    members = TeamMembership.objects.filter(
        team=team,
        is_active=True
    ).select_related('user')
    
    serializer = TeamMembershipSerializer(members, many=True)
    return Response(serializer.data)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def remove_member(request, team_id, user_id):
    team = get_object_or_404(Team, id=team_id, is_active=True)
    
    # Check if requesting user is admin
    requester_membership = get_object_or_404(
        TeamMembership,
        team=team,
        user=request.user,
        role='admin',
        is_active=True
    )
    
    # Get the member to remove
    member_to_remove = get_object_or_404(
        TeamMembership,
        team=team,
        user_id=user_id,
        is_active=True
    )
    
    # Don't allow removing the team creator
    if team.created_by == member_to_remove.user:
        return Response(
            {'error': 'Cannot remove the team creator.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Remove the member
    member_to_remove.is_active = False
    member_to_remove.save()
    
    return Response({'message': 'Member removed successfully.'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def leave_team(request, team_id):
    team = get_object_or_404(Team, id=team_id, is_active=True)
    
    membership = get_object_or_404(
        TeamMembership,
        team=team,
        user=request.user,
        is_active=True
    )
    
    # Don't allow team creator to leave
    if team.created_by == request.user:
        return Response(
            {'error': 'Team creator cannot leave the team. Transfer ownership first.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    membership.is_active = False
    membership.save()
    
    return Response({'message': 'Successfully left the team.'})