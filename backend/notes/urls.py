from django.urls import path
from . import views

app_name = 'notes'

urlpatterns = [
    # Board notes
    path('boards/<int:board_id>/notes/', views.BoardNotesListCreateView.as_view(), name='board_notes'),
    
    # Column notes
    path('boards/<int:board_id>/columns/<int:column_id>/notes/', views.ColumnNotesListCreateView.as_view(), name='column_notes'),
    
    # Note CRUD
    path('notes/<int:pk>/', views.NoteDetailView.as_view(), name='note_detail'),
    path('notes/<int:note_id>/move/', views.move_note, name='move_note'),
    
    # Note grouping
    path('boards/<int:board_id>/notes/group/', views.group_notes, name='group_notes'),
    
    # Voting
    path('notes/<int:note_id>/vote/', views.vote_note, name='vote_note'),
    path('notes/<int:note_id>/vote/remove/', views.remove_vote, name='remove_vote'),
    
    # Comments
    path('notes/<int:note_id>/comments/', views.NoteCommentsListCreateView.as_view(), name='note_comments'),
    path('comments/<int:pk>/', views.CommentDetailView.as_view(), name='comment_detail'),
    
    # Action Items
    path('boards/<int:board_id>/action-items/', views.BoardActionItemsListCreateView.as_view(), name='board_action_items'),
    path('action-items/<int:pk>/', views.ActionItemDetailView.as_view(), name='action_item_detail'),
    
    # Icebreakers
    path('icebreaker-questions/', views.icebreaker_questions, name='icebreaker_questions'),
    
    # ROTI (Return on Time Invested)
    path('boards/<int:board_id>/roti/', views.submit_roti_rating, name='submit_roti'),
    path('boards/<int:board_id>/roti/summary/', views.board_roti_summary, name='roti_summary'),
]