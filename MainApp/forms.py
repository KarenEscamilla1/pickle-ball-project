from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from .models import *

class SignupForm(forms.Form):
    email = forms.EmailField(label='Email')
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput)
    account_type = forms.ChoiceField(
        label='Account type',
        choices=[('player', 'Player - see the tournaments I am invited to'),
                 ('host', 'Admin - host my own tournaments')],
        widget=forms.RadioSelect,
        initial='player',
    )

    def clean_email(self):
        # emails are the usernames, so they have to be unique
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError('There is already an account with this email.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'The passwords do not match.')
        elif password1:
            # Django's checks: not too short, not too common, not all numbers
            try:
                validate_password(password1)
            except forms.ValidationError as error:
                self.add_error('password1', error)
        return cleaned_data

class LoginForm(AuthenticationForm):
    # Django's login form, but asking for an email instead of a username
    username = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'autofocus': True}))

    def clean_username(self):
        return self.cleaned_data['username'].lower()

class InviteForm(forms.ModelForm):
    class Meta:
        model = Invite
        fields = ['email']
        labels = {'email':'Invite by email'}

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
