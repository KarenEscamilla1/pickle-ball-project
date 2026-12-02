from django.urls import path

from .import views

app_name = 'MainApp'
urlpatterns = [
    path('', views.index, name='index'),
    path('tournaments', views.tournaments, name='tournaments'),
    path ('tournaments/<int:tournament_id>/', views.tournament, name='tournament'),
    path('new_tournament/', views.new_tournament, name='new_tournament'),
    path('new_division/<int:tournament_id>/', views.new_division, name='new_division'),
    path('new_player/<int:tournament_id>/', views.new_player, name='new_player'),
    path('edit_tournament/<int:tournament_id>/', views.edit_tournament, name='edit_tournament'),
    path('edit_division/<int:division_id>/', views.edit_division, name='edit_division'),
    path('delete_division/<int:division_id>/', views.delete_division, name='delete_division'),
    path('divisions/<int:division_id>/games/', views.games, name='games'),
    path('edit_game/<int:game_id>/', views.edit_game, name='edit_game'),
    path('tournaments/<int:tournament_id>/board/', views.board, name='board'),
]