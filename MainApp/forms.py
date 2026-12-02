from django import forms
from .models import *

class TournamentForm(forms.ModelForm):
    class Meta:
        model = Tournament
        fields = ['tournament_name','start_date','end_date','no_of_players','no_of_courts']
        labels = {'tournament_name':'Tournament name',
        'start_date':'Start Date','end_date':'End Date',
        'no_of_players':'Number of players', 'no_of_courts':'Number of courts',

        }
        widgets= {'start_date':forms.DateTimeInput(attrs={'type':'datetime-local'},format='%Y-%m-%dT%H:%M'),
        'end_date': forms.DateTimeInput(attrs={'type':'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

class DivisionForm(forms.ModelForm):
    class Meta:
        model = Division
        fields = ['division_name', 'game_type', 'schedule_type']
        labels = {'division_name':'Division name',
        'game_type':'Game type',
        'schedule_type':'Schedule'
        }

class PlayerForm(forms.ModelForm):
    class Meta:
        model = Player
        fields = ['player_name', 'division']
        labels = {'player_name':'Player name', 'division':'Division'}

class GameForm(forms.ModelForm):
    class Meta:
        model = Game
        fields = ['game_date', 'team1_score', 'team2_score']
        labels = {'game_date':'Game date (leave blank to schedule automatically)',
        'team1_score':'Team 1 score', 'team2_score':'Team 2 score'
        }
        widgets = {'game_date':forms.DateInput(attrs={'type':'date'}, format='%Y-%m-%d')}
