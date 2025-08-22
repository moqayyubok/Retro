from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import json

User = get_user_model()


class Board(models.Model):
    TEMPLATE_CHOICES = [
        ('start_stop_continue', 'Start/Stop/Continue'),
        ('mad_sad_glad', 'Mad/Sad/Glad'),
        ('sailboat', 'Sailboat'),
        ('four_l', '4L Retrospective (Liked/Learned/Lacked/Longed for)'),
        ('custom', 'Custom'),
    ]
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    template_type = models.CharField(max_length=50, choices=TEMPLATE_CHOICES, default='start_stop_continue')
    is_template = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_boards')
    team = models.ForeignKey('teams.Team', on_delete=models.CASCADE, null=True, blank=True, related_name='boards')
    settings = models.JSONField(default=dict)
    is_anonymous_allowed = models.BooleanField(default=False)
    is_voting_enabled = models.BooleanField(default=True)
    is_archived = models.BooleanField(default=False)
    
    # Timer settings for activities
    timer_duration = models.PositiveIntegerField(null=True, blank=True, help_text="Timer duration in minutes")
    timer_started_at = models.DateTimeField(null=True, blank=True)
    timer_is_active = models.BooleanField(default=False)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.name
    
    def get_template_columns(self):
        """Return default columns for the selected template"""
        templates = {
            'start_stop_continue': [
                {'name': 'Start', 'color': '#4CAF50', 'order': 0},
                {'name': 'Stop', 'color': '#F44336', 'order': 1},
                {'name': 'Continue', 'color': '#2196F3', 'order': 2},
            ],
            'mad_sad_glad': [
                {'name': 'Mad', 'color': '#F44336', 'order': 0},
                {'name': 'Sad', 'color': '#FF9800', 'order': 1},
                {'name': 'Glad', 'color': '#4CAF50', 'order': 2},
            ],
            'sailboat': [
                {'name': 'Wind (What pushes us forward)', 'color': '#4CAF50', 'order': 0},
                {'name': 'Anchors (What holds us back)', 'color': '#F44336', 'order': 1},
                {'name': 'Rocks (Risks ahead)', 'color': '#FF9800', 'order': 2},
            ],
            'four_l': [
                {'name': 'Liked', 'color': '#4CAF50', 'order': 0},
                {'name': 'Learned', 'color': '#2196F3', 'order': 1},
                {'name': 'Lacked', 'color': '#FF9800', 'order': 2},
                {'name': 'Longed for', 'color': '#9C27B0', 'order': 3},
            ],
        }
        return templates.get(self.template_type, [])


class Column(models.Model):
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name='columns')
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField()
    color = models.CharField(max_length=7, default='#3498db')
    settings = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        unique_together = ('board', 'order')

    def __str__(self):
        return f"{self.board.name} - {self.name}"


class BoardParticipant(models.Model):
    """Track who is currently viewing/participating in a board for real-time features"""
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name='participants')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(default=timezone.now)
    last_seen = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    cursor_position = models.JSONField(default=dict, blank=True)  # For real-time cursor tracking

    class Meta:
        unique_together = ('board', 'user')

    def __str__(self):
        return f"{self.user.username} in {self.board.name}"


class BoardTemplate(models.Model):
    """Predefined board templates that can be shared across teams"""
    name = models.CharField(max_length=255)
    description = models.TextField()
    template_data = models.JSONField()  # Store column configuration
    is_public = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(default=timezone.now)
    usage_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name