from django.urls import path
from django.contrib.auth import views as auth_views

from .import views
from .forms import LoginForm

app_name = 'MainApp'
urlpatterns = [
    # accounts
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html',
        authentication_form=LoginForm, redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='registration/logged_out.html'), name='logout'),
    path('signup/', views.signup, name='signup'),
    path('new_invite/<int:tournament_id>/', views.new_invite, name='new_invite'),
    path('delete_invite/<int:invite_id>/', views.delete_invite, name='delete_invite'),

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