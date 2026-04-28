"""
URL configuration for the planner app.
"""
from django.urls import path
from planner import views

urlpatterns = [
    # User endpoints
    path('api/users/create/', views.create_user, name='create_user'),
    path('api/users/list/', views.list_users, name='list_users'),
    path('api/users/<str:user_id>/', views.describe_user, name='describe_user'),
    path('api/users/<str:user_id>/update/', views.update_user, name='update_user'),
    path('api/users/<str:user_id>/teams/', views.get_user_teams, name='get_user_teams'),
    
    # Team endpoints
    path('api/teams/create/', views.create_team, name='create_team'),
    path('api/teams/list/', views.list_teams, name='list_teams'),
    path('api/teams/<str:team_id>/', views.describe_team, name='describe_team'),
    path('api/teams/<str:team_id>/update/', views.update_team, name='update_team'),
    path('api/teams/<str:team_id>/users/add/', views.add_users_to_team, name='add_users_to_team'),
    path('api/teams/<str:team_id>/users/remove/', views.remove_users_from_team, name='remove_users_from_team'),
    path('api/teams/<str:team_id>/users/', views.list_team_users, name='list_team_users'),
    
    # Board endpoints
    path('api/boards/create/', views.create_board, name='create_board'),
    path('api/teams/<str:team_id>/boards/', views.list_boards, name='list_boards'),
    path('api/boards/<str:board_id>/', views.describe_board, name='describe_board'),
    path('api/boards/<str:board_id>/close/', views.close_board, name='close_board'),
    path('api/boards/<str:board_id>/tasks/', views.add_task, name='add_task'),
    path('api/tasks/<str:task_id>/status/', views.update_task_status, name='update_task_status'),
    path('api/boards/<str:board_id>/export/', views.export_board, name='export_board'),
]
