from django.shortcuts import render, redirect
from MainApp.models import *
from .forms import *
from django.contrib.auth.decorators import login_required
from django.http import Http404
from itertools import combinations
from django.utils import timezone
from datetime import timedelta, datetime

GAME_MINUTES = 30   # how long one game takes on a court

# Create your views here.
def index(request):
    tournaments = Tournament.objects.order_by('start_date')

    # how many days of games to show (picked from the dropdown, 3 by default)
    day_choices = {'3':'Next 3 days', '5':'Next 5 days', '7':'Next week'}
    days = request.GET.get('days', '3')
    if days not in day_choices:
        days = '3'
    today = timezone.localdate()
    last_day = today + timedelta(days=int(days) - 1)

    # collect the games from every division that are played in that time
    upcoming = []
    for tournament in tournaments:
        for division in tournament.division_set.all():
            update_games(division)
        schedule = court_schedule(tournament)
        for division in tournament.division_set.all():
            games = list(division.game_set.order_by('round_number', 'id'))
            add_play_dates(division, games)
            add_courts(schedule, games)
            for game in games:
                finished = game.team1_score is not None and game.team2_score is not None
                if today <= game.play_date <= last_day and not finished:
                    upcoming.append(game)
    # show the games in time order
    upcoming.sort(key=lambda game: game.start_time)

    context = {'tournaments':tournaments, 'upcoming':upcoming,
        'days':days, 'day_choices':day_choices, 'today':today, 'last_day':last_day}
    return render(request, 'mainapp/index.html', context)

def tournament(request, tournament_id):
    tournament = Tournament.objects.get(id=tournament_id)
    divisions = tournament.division_set.all()
    players = tournament.player_set.all()
    # count how many games are played on each court
    schedule = court_schedule(tournament)
    courts = []
    for number in range(1, tournament.no_of_courts + 1):
        count = 0
        for start_time, court in schedule.values():
            if court == number:
                count += 1
        courts.append({'number':number, 'games':count})
    context = {'tournament':tournament, 'divisions':divisions, 'players':players, 'courts':courts}
    return render(request, 'mainapp/tournament.html', context)

def tournaments(request):
    tournaments = Tournament.objects.order_by('start_date')
    #if tournament.owner != request.user:
        #raise Http404
    context = {'tournaments':tournaments}
    return render (request, 'mainapp/tournaments.html', context)

def new_tournament(request):
    if request.method != 'POST': 
        form = TournamentForm()

    else:
        form = TournamentForm(data=request.POST)
        if form.is_valid():
            new_tournament = form.save(commit=False)
            # new_tournament.owner = request.user
            new_tournament.save()
            # give every new tournament the default divisions
            for name in DEFAULT_DIVISIONS:
                Division.objects.create(tournament=new_tournament, division_name=name)
            return redirect ('MainApp:tournaments')
    context = {'form':form}
    return render(request, 'mainapp/new_tournament.html', context)

def new_division(request, tournament_id):
    tournament = Tournament.objects.get(id=tournament_id)
    if request.method != 'POST':
        form = DivisionForm()

    else:
        form = DivisionForm(data=request.POST)
        if form.is_valid():
            new_division = form.save(commit=False)
            new_division.tournament = tournament
            new_division.save()
            return redirect ('MainApp:tournament', tournament_id=tournament_id)
    context = {'tournament':tournament, 'form':form}
    return render(request, 'mainapp/new_division.html', context)

def new_player(request, tournament_id):
    tournament = Tournament.objects.get(id=tournament_id)
    # stop adding players once the tournament is full
    if tournament.player_set.count() >= tournament.no_of_players:
        return redirect ('MainApp:tournament', tournament_id=tournament_id)

    if request.method != 'POST':
        form = PlayerForm()
        # only show this tournament's divisions in the dropdown
        form.fields['division'].queryset = tournament.division_set.all()

    else:
        form = PlayerForm(data=request.POST)
        # only accept this tournament's divisions
        form.fields['division'].queryset = tournament.division_set.all()
        if form.is_valid():
            new_player = form.save(commit=False)
            new_player.tournament = tournament
            new_player.save()
            return redirect ('MainApp:tournament', tournament_id=tournament_id)
    context = {'tournament':tournament, 'form':form}
    return render(request, 'mainapp/new_player.html', context)

def edit_tournament(request, tournament_id):
    tournament = Tournament.objects.get(id=tournament_id)
    if request.method != 'POST':
        # fill the form with the tournament's current info
        form = TournamentForm(instance=tournament)

    else:
        form = TournamentForm(instance=tournament, data=request.POST)
        if form.is_valid():
            # don't let the limit go below the players already added
            if form.cleaned_data['no_of_players'] < tournament.player_set.count():
                form.add_error('no_of_players', 'There are already more players than that in this tournament.')
            else:
                form.save()
                return redirect ('MainApp:tournament', tournament_id=tournament_id)
    context = {'tournament':tournament, 'form':form}
    return render(request, 'mainapp/edit_tournament.html', context)

def edit_division(request, division_id):
    division = Division.objects.get(id=division_id)
    tournament = division.tournament
    if request.method != 'POST':
        # fill the form with the division's current info
        form = DivisionForm(instance=division)

    else:
        form = DivisionForm(instance=division, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect ('MainApp:tournament', tournament_id=tournament.id)
    context = {'division':division, 'tournament':tournament, 'form':form}
    return render(request, 'mainapp/edit_division.html', context)

def delete_division(request, division_id):
    division = Division.objects.get(id=division_id)
    tournament = division.tournament
    if request.method == 'POST':
        # deleting the division also deletes its players (on_delete=CASCADE)
        division.delete()
        return redirect ('MainApp:tournament', tournament_id=tournament.id)
    # show a page asking the user to confirm first
    players = division.player_set.all()
    context = {'division':division, 'tournament':tournament, 'players':players}
    return render(request, 'mainapp/delete_division.html', context)

def make_teams(division):
    # put players into teams in the order they were added
    players = list(division.player_set.order_by('id'))
    if division.game_type == 'singles':
        size = 1
    else:
        size = 2
    teams = []
    for i in range(0, len(players) - size + 1, size):
        names = [player.player_name for player in players[i:i+size]]
        teams.append(' & '.join(names))
    # a player without a partner (odd number in doubles)
    leftover = players[len(teams)*size:]
    return teams, leftover

def update_games(division):
    # make the list of games this division should have right now,
    # keep the games that already exist (and their scores), and fix the rest
    teams, leftover = make_teams(division)
    existing = {}
    for game in division.game_set.all():
        existing[(game.round_number, game.team1, game.team2)] = game

    wanted = []
    if division.schedule_type == 'rr':
        # round robin: every team plays every other team once
        for team1, team2 in combinations(teams, 2):
            wanted.append((1, team1, team2))
    else:
        # single elimination: pair teams up, winners move on to the next round
        round_number = 1
        round_teams = teams
        while len(round_teams) > 1:
            winners = []
            for i in range(0, len(round_teams) - 1, 2):
                key = (round_number, round_teams[i], round_teams[i+1])
                wanted.append(key)
                game = existing.get(key)
                if game and game.winner():
                    winners.append(game.winner())
            # odd team out gets a bye to the next round
            if len(round_teams) % 2 == 1:
                winners.append(round_teams[-1])
            # only make the next round once every game in this round has a winner
            if len(winners) < (len(round_teams) + 1) // 2:
                break
            round_teams = winners
            round_number += 1

    for key, game in existing.items():
        if key not in wanted:
            game.delete()
    for key in wanted:
        if key not in existing:
            Game.objects.create(division=division, round_number=key[0], team1=key[1], team2=key[2])

def games(request, division_id):
    division = Division.objects.get(id=division_id)
    tournament = division.tournament
    # courts are shared by every division, so bring all of them up to date
    for each_division in tournament.division_set.all():
        update_games(each_division)
    teams, leftover = make_teams(division)
    games = list(division.game_set.order_by('round_number', 'id'))
    add_play_dates(division, games)
    add_courts(court_schedule(tournament), games)
    context = {'division':division, 'tournament':division.tournament, 'games':games, 'leftover':leftover}
    return render(request, 'mainapp/games.html', context)

def edit_game(request, game_id):
    game = Game.objects.get(id=game_id)
    division = game.division
    tournament = division.tournament
    # find the date this game would have if the user doesn't pick one
    games = list(division.game_set.order_by('round_number', 'id'))
    add_play_dates(division, games)
    auto_date = games[games.index(game)].auto_date
    # the court and start time this game has right now
    game.start_time, game.court = court_schedule(tournament)[game.id]

    if request.method != 'POST':
        form = GameForm(instance=game)

    else:
        form = GameForm(instance=game, data=request.POST)
        if form.is_valid():
            score1 = form.cleaned_data['team1_score']
            score2 = form.cleaned_data['team2_score']
            game_date = form.cleaned_data['game_date']
            start = timezone.localtime(tournament.start_date).date()
            end = timezone.localtime(tournament.end_date).date()
            # elimination games need a winner to move on
            if division.schedule_type == 'elim' and score1 is not None and score1 == score2:
                form.add_error(None, 'Elimination games can not end in a tie.')
            # the game has to be played during the tournament
            elif game_date and (game_date < start or game_date > end):
                form.add_error('game_date', 'Pick a date between the start and end of the tournament.')
            else:
                form.save()
                return redirect ('MainApp:games', division_id=division.id)
    context = {'game':game, 'division':division, 'form':form, 'auto_date':auto_date}
    return render(request, 'mainapp/game.html', context)

def game_day(tournament, index, total):
    # spread games evenly from the start date to the end date:
    # the first one is on the start date and the last one is on the end date
    start = timezone.localtime(tournament.start_date).date()
    end = timezone.localtime(tournament.end_date).date()
    days = max((end - start).days, 0)
    if total <= 1:
        return start
    return start + timedelta(days=index * days // (total - 1))

def count_rounds(number_of_teams):
    # how many rounds a single elimination bracket needs
    total_rounds = 0
    count = number_of_teams
    while count > 1:
        count = (count + 1) // 2
        total_rounds += 1
    return total_rounds

def add_play_dates(division, games):
    # give each game a play_date: the date the user picked, or the automatic one
    tournament = division.tournament
    teams, leftover = make_teams(division)
    total_rounds = count_rounds(len(teams))
    for i, game in enumerate(games):
        if division.schedule_type == 'rr':
            game.auto_date = game_day(tournament, i, len(games))
        else:
            game.auto_date = game_day(tournament, game.round_number - 1, total_rounds)
        if game.game_date:
            game.play_date = game.game_date
        else:
            game.play_date = game.auto_date

def court_schedule(tournament):
    # give every game in the tournament a start time and a court.
    # each day is split into time slots of GAME_MINUTES. in one slot every court
    # holds at most one game, and a team never plays two games in the same slot.
    # returns {game id: (start time, court number)}
    all_games = []
    for division in tournament.division_set.all():
        games = list(division.game_set.order_by('round_number', 'id'))
        add_play_dates(division, games)
        all_games += games
    # schedule the earliest days and rounds first
    all_games.sort(key=lambda game: (game.play_date, game.round_number, game.division_id, game.id))

    courts = max(tournament.no_of_courts, 1)
    first_time = timezone.localtime(tournament.start_date).time()
    slots = {}      # (date, slot number) -> games already in that slot
    schedule = {}
    for game in all_games:
        team1 = (game.division_id, game.team1)
        team2 = (game.division_id, game.team2)
        # find the first slot on that day with a free court and both teams free
        slot = 0
        while True:
            playing = slots.get((game.play_date, slot), [])
            busy_teams = []
            for other in playing:
                busy_teams.append((other.division_id, other.team1))
                busy_teams.append((other.division_id, other.team2))
            if len(playing) < courts and team1 not in busy_teams and team2 not in busy_teams:
                break
            slot += 1
        playing.append(game)
        slots[(game.play_date, slot)] = playing
        start_time = datetime.combine(game.play_date, first_time) + timedelta(minutes=slot * GAME_MINUTES)
        schedule[game.id] = (start_time, len(playing))   # court number = its place in the slot
    return schedule

def add_courts(schedule, games):
    # copy each game's start time and court from the schedule onto the game
    for game in games:
        game.start_time, game.court = schedule[game.id]

def make_bracket(tournament, division, teams):
    total_rounds = count_rounds(len(teams))

    rounds = []
    count = len(teams)
    round_teams = teams   # the teams in this round, or None if not known yet
    for round_number in range(1, total_rounds + 1):
        games = list(division.game_set.filter(round_number=round_number).order_by('id'))
        add_play_dates(division, games)
        bye = None
        if count % 2 == 1 and round_teams:
            bye = round_teams[-1]
        if count == 2:
            name = 'Final'
        elif count <= 4:
            name = 'Semifinals'
        else:
            name = 'Round ' + str(round_number)
        rounds.append({
            'name': name,
            'date': game_day(tournament, round_number - 1, total_rounds),
            'games': games,
            'empty': range(count // 2 - len(games)),   # games we can't fill in yet
            'has_bye': count % 2 == 1,
            'bye': bye,
        })
        # the next round's teams are known once every game here has a winner
        winners = [game.winner() for game in games if game.winner()]
        if round_teams and len(winners) == count // 2:
            if bye:
                winners.append(bye)
            round_teams = winners
        else:
            round_teams = None
        count = (count + 1) // 2
    return rounds

def board(request, tournament_id):
    tournament = Tournament.objects.get(id=tournament_id)
    boards = []
    for division in tournament.division_set.all():
        update_games(division)
    schedule = court_schedule(tournament)
    for division in tournament.division_set.all():
        teams, leftover = make_teams(division)
        if division.schedule_type == 'rr':
            games = list(division.game_set.order_by('id'))
            add_play_dates(division, games)
            add_courts(schedule, games)
            # show the games in time order
            games.sort(key=lambda game: game.start_time)
            boards.append({'division':division, 'games':games, 'rounds':None})
        else:
            rounds = make_bracket(tournament, division, teams)
            for each_round in rounds:
                add_courts(schedule, each_round['games'])
            boards.append({'division':division, 'games':None, 'rounds':rounds})
    context = {'tournament':tournament, 'boards':boards}
    return render(request, 'mainapp/board.html', context)