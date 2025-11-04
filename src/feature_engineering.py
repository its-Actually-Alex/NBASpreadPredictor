"""
Find stats relevant to outcome prediction to create predictive features
"""
import pandas as pd
import numpy as np
from datetime import datetime

#Load season data from raw data folder
def load_season_data(filepath='../data/raw/nba_games_2024_25.csv'):
    games = pd.read_csv(filepath)
    games['GAME_DATE'] = pd.to_datetime(games['GAME_DATE'])
    games.sort_values('GAME_DATE').reset_index(drop=True)

    print(f"Loaded {len(games)} games.")
    return games


#Find the season averages for a team up to a given game
def get_averages_before_date(games, team, before_date):
    team_games = games[
        (games['GAME_DATE'] < before_date) &
        (games['MATCHUP'].str.contains(team))
    ]

    if len(team_games) == 0:
        return None

    #Calculate averages up to a given game
    stats = {
        'games_played': len(team_games),
        'avg_pts': team_games['PTS'].mean(),
        'avg_fg_pct': team_games['FG_PCT'].mean(),
        'avg_fg3_pct': team_games['FG3_PCT'].mean(),
        'avg_ft_pct': team_games['FT_PCT'].mean(),
        'avg_oreb': team_games['OREB'].mean(),
        'avg_tov': team_games['TOV'].mean()
    }

    return pd.Series(stats)

def get_single_game_features(game_id):
    #Get game by ID
    game = games[games['GAME_ID'] == game_id]

    #Get the date and home team in legible format
    game_date = game['GAME_DATE'].iloc[0]
    home_team = game['TEAM_ABBREVIATION'].iloc[0]
    away_team = game['MATCHUP'].iloc[0][8:]

    #Calculate team averages
    home_team_averages = get_averages_before_date(games, home_team, game_date)
    away_team_averages = get_averages_before_date(games, away_team, game_date)

    #Check if averages do not exist
    if home_team_averages is None or away_team_averages is None:
        return None

    #Insert averages into game DataFrame
    game = game.assign(**{f'HOME_{k.upper()}': v for k, v in home_team_averages.items()})
    game = game.assign(**{f'AWAY_{k.upper()}': v for k, v in away_team_averages.items()})

    return game

def create_training_dataset(games):
    full_stats = pd.DataFrame()
    for gm_id in games['GAME_ID']:
        game_features = get_single_game_features(gm_id)
        if game_features is not None:
            full_stats = pd.concat([full_stats, game_features])

    print(full_stats.head())


if __name__ == "__main__":
    games = load_season_data()
    create_training_dataset(games)

