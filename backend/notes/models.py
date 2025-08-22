from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from cryptography.fernet import Fernet
from django.conf import settings
import json

User = get_user_model()


class Note(models.Model):
    board = models.ForeignKey('boards.Board', on_delete=models.CASCADE, related_name='notes')
    column = models.ForeignKey('boards.Column', on_delete=models.CASCADE, related_name='notes')
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='notes')
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    position_x = models.FloatField(default=0)
    position_y = models.FloatField(default=0)
    color = models.CharField(max_length=7, default='#f1c40f')
    tags = models.JSONField(default=list, blank=True)
    is_deleted = models.BooleanField(default=False)
    
    # Grouping feature for similar notes
    group = models.ForeignKey('NoteGroup', on_delete=models.SET_NULL, null=True, blank=True, related_name='notes')
    
    # Encrypted content for anonymous notes
    encrypted_content = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        content_preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f"Note in {self.board.name}: {content_preview}"
    
    def save(self, *args, **kwargs):
        # Handle anonymous note encryption
        if self.is_anonymous and hasattr(settings, 'ANONYMOUS_ENCRYPTION_KEY'):
            if self.content and not self.encrypted_content:
                key = settings.ANONYMOUS_ENCRYPTION_KEY.encode()
                f = Fernet(key)
                self.encrypted_content = f.encrypt(self.content.encode()).decode()
        
        super().save(*args, **kwargs)
    
    def get_decrypted_content(self):
        """Decrypt anonymous note content for authorized users"""
        if self.is_anonymous and self.encrypted_content and hasattr(settings, 'ANONYMOUS_ENCRYPTION_KEY'):
            try:
                key = settings.ANONYMOUS_ENCRYPTION_KEY.encode()
                f = Fernet(key)
                return f.decrypt(self.encrypted_content.encode()).decode()
            except:
                return self.content
        return self.content
    
    @property
    def vote_score(self):
        """Calculate total vote score"""
        return self.votes.aggregate(
            total=models.Sum(
                models.Case(
                    models.When(vote_type='upvote', then=1),
                    models.When(vote_type='downvote', then=-1),
                    default=0,
                    output_field=models.IntegerField()
                )
            )
        )['total'] or 0


class NoteGroup(models.Model):
    """Group similar notes together"""
    name = models.CharField(max_length=255)
    board = models.ForeignKey('boards.Board', on_delete=models.CASCADE, related_name='note_groups')
    color = models.CharField(max_length=7, default='#e0e0e0')
    created_at = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    position_x = models.FloatField(default=0)
    position_y = models.FloatField(default=0)

    def __str__(self):
        return f"Group '{self.name}' in {self.board.name}"


class Vote(models.Model):
    VOTE_CHOICES = [
        ('upvote', 'Upvote'),
        ('downvote', 'Downvote'),
    ]
    
    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    vote_type = models.CharField(max_length=10, choices=VOTE_CHOICES)
    created_at = models.DateTimeField(default=timezone.now)
    
    # Weighted voting for team leads
    weight = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('note', 'user')

    def __str__(self):
        return f"{self.user.username} {self.vote_type}d note {self.note.id}"


class Comment(models.Model):
    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    content = models.TextField()
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False)
    
    # Reply system
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        content_preview = self.content[:30] + "..." if len(self.content) > 30 else self.content
        return f"Comment on note {self.note.id}: {content_preview}"


class ActionItem(models.Model):
    STATUS_CHOICES = [
        ('todo', 'To Do'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    board = models.ForeignKey('boards.Board', on_delete=models.CASCADE, related_name='action_items')
    note = models.ForeignKey(Note, on_delete=models.CASCADE, null=True, blank=True, related_name='action_items')
    description = models.TextField()
    assignee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assigned_action_items')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='todo')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    due_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_action_items')
    
    # Integration fields
    jira_issue_key = models.CharField(max_length=50, null=True, blank=True)
    trello_card_id = models.CharField(max_length=50, null=True, blank=True)
    
    # Additional metadata
    estimated_hours = models.FloatField(null=True, blank=True)
    actual_hours = models.FloatField(null=True, blank=True)
    tags = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ['-priority', 'due_date', '-created_at']

    def __str__(self):
        return f"Action Item: {self.description[:50]}{'...' if len(self.description) > 50 else ''}"
    
    @property
    def is_overdue(self):
        """Check if action item is overdue"""
        if self.due_date and self.status not in ['done', 'cancelled']:
            return timezone.now() > self.due_date
        return False


class NoteAttachment(models.Model):
    """File attachments for notes"""
    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='note_attachments/')
    original_filename = models.CharField(max_length=255)
    file_size = models.PositiveIntegerField()
    content_type = models.CharField(max_length=100)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Attachment: {self.original_filename} for note {self.note.id}"


class IcebreakerQuestion(models.Model):
    """Predefined icebreaker questions for retrospective sessions"""
    question = models.TextField()
    category = models.CharField(max_length=50, default='general')
    difficulty = models.CharField(
        max_length=10, 
        choices=[('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard')],
        default='easy'
    )
    is_active = models.BooleanField(default=True)
    usage_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Icebreaker: {self.question[:50]}{'...' if len(self.question) > 50 else ''}"


class IcebreakerResponse(models.Model):
    """User responses to icebreaker questions"""
    board = models.ForeignKey('boards.Board', on_delete=models.CASCADE, related_name='icebreaker_responses')
    question = models.ForeignKey(IcebreakerQuestion, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    response = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('board', 'question', 'user')

    def __str__(self):
        return f"{self.user.username}'s response to icebreaker in {self.board.name}"


class ROTIRating(models.Model):
    """Return on Time Invested ratings for boards"""
    RATING_CHOICES = [
        (1, '1 - Waste of time'),
        (2, '2 - Poor use of time'),
        (3, '3 - Neutral'),
        (4, '4 - Good use of time'),
        (5, '5 - Excellent use of time'),
    ]
    
    board = models.ForeignKey('boards.Board', on_delete=models.CASCADE, related_name='roti_ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('board', 'user')

    def __str__(self):
        return f"ROTI {self.rating}/5 by {self.user.username} for {self.board.name}"