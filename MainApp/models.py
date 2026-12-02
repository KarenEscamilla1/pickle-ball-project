from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

def one_week_from_now():
    return timezone.now()+timedelta(weeks=1)

# Create your models here.
class Tournament (models.Model):
    tournament_name = models.CharField(max_length=200)
    date_added = models.DateTimeField(auto_now_add=True)
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(default=one_week_from_now)
    no_of_players = models.PositiveIntegerField(default=8)
    no_of_courts = models.PositiveBigIntegerField(default=4)
    # the admin (host) who made the tournament
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.tournament_name

class Profile (models.Model):
    # extra info for each account: admins (hosts) can make their own tournaments
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_host = models.BooleanField(default=False)

    def __str__(self):
        return self.user.email

class Invite (models.Model):
    # an email the host invited; that person can see the tournament once they log in
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE)
    email = models.EmailField()

    def __str__(self):
        return self.email

# every new tournament starts with these divisions
DEFAULT_DIVISIONS = ['Beginner', 'Intermediate', 'Advanced']

class Division (models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE)
    division_name = models.CharField(max_length=100)

    class GameType(models.TextChoices):
        mens_doubles = ("mens", "Men's doubles")
        womens_doubles = ("womens", "Women's doubles")
        mixed_doubles = ("mixed", "Mixed doubles")
        singles = ("singles", "Singles")

    class ScheduleType(models.TextChoices):
        round_robin = ("rr", "Round robin")
        elimination = ("elim", "Single elimination")

    game_type = models.CharField(
        max_length=20,
        choices=GameType.choices,
        default=GameType.mixed_doubles,
    )
    schedule_type = models.CharField(
        max_length=20,
        choices=ScheduleType.choices,
        default=ScheduleType.round_robin,
    )

    def __str__(self):
        return self.division_name

class Player (models.Model):
    tournament = models.ForeignKey(Tournament, on_delete=models.CASCADE)
    division = models.ForeignKey(Division, on_delete=models.CASCADE)
    player_name = models.CharField(max_length=100)

    def __str__(self):
        return self.player_name

class Game (models.Model):
    division = models.ForeignKey(Division, on_delete=models.CASCADE)
    round_number = models.PositiveIntegerField(default=1)
    # a team is one player (singles) or two players like "Ana & Ben" (doubles)
    team1 = models.CharField(max_length=200)
    team2 = models.CharField(max_length=200)
    team1_score = models.PositiveIntegerField(null=True, blank=True)
    team2_score = models.PositiveIntegerField(null=True, blank=True)
    # a date the user picked; if empty the game is scheduled automatically
    game_date = models.DateField(null=True, blank=True)

    def winner(self):
        # returns the winning team, or None if the game isn't finished or is a tie
        if self.team1_score is None or self.team2_score is None:
            return None
        if self.team1_score > self.team2_score:
            return self.team1
        if self.team2_score > self.team1_score:
            return self.team2
        return None

    def __str__(self):
        return self.team1 + ' vs ' + self.team2
    