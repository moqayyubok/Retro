from django.urls import path
from . import views

app_name = 'teams'

urlpatterns = [
    # Team CRUD
    path('', views.TeamListCreateView.as_view(), name='team_list_create'),
    path('<int:pk>/', views.TeamDetailView.as_view(), name='team_detail'),
    
    # Team membership management
    path('<int:team_id>/members/', views.team_members, name='team_members'),
    path('<int:team_id>/invite/', views.invite_user, name='invite_user'),
    path('<int:team_id>/members/<int:user_id>/remove/', views.remove_member, name='remove_member'),
    path('<int:team_id>/leave/', views.leave_team, name='leave_team'),
    
    # Invitation management
    path('invitations/<uuid:token>/accept/', views.accept_invitation, name='accept_invitation'),
]