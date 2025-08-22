from django.urls import path
from . import views

app_name = 'boards'

urlpatterns = [
    # Board CRUD
    path('', views.BoardListCreateView.as_view(), name='board_list_create'),
    path('<int:pk>/', views.BoardDetailView.as_view(), name='board_detail'),
    path('<int:board_id>/duplicate/', views.duplicate_board, name='duplicate_board'),
    path('<int:board_id>/leave/', views.leave_board, name='leave_board'),
    
    # Column management
    path('<int:board_id>/columns/', views.ColumnListCreateView.as_view(), name='column_list_create'),
    path('<int:board_id>/columns/reorder/', views.reorder_columns, name='reorder_columns'),
    path('columns/<int:pk>/', views.ColumnDetailView.as_view(), name='column_detail'),
    
    # Timer controls
    path('<int:board_id>/timer/', views.control_timer, name='control_timer'),
    
    # Board templates
    path('templates/', views.BoardTemplateListCreateView.as_view(), name='template_list_create'),
    path('templates/<int:template_id>/create-board/', views.create_board_from_template, name='create_from_template'),
]