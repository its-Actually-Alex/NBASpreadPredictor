"""
Fetch data from previous NBA season(s) for use by ML model
"""
from nba_api.stats.endpoints import leaguegamefinder

#Get game stats from a given season
def get_season_games(season='2024-25'):
    print(f"Fetching data from {season} season...")

    game_finder = leaguegamefinder.LeagueGameFinder(
        season_nullable=season,
        season_type_nullable='Regular Season'
    )

    games = game_finder.get_data_frames()[0]
    home_games = games[games['MATCHUP'].str.contains('vs.', na=False)]

    #Keep only relevant columns
    columns_to_keep = [
        "TEAM_ABBREVIATION",
        "MATCHUP",
        "GAME_ID",
        "GAME_DATE",
        "WL",
        "PTS",
        "FG_PCT",
        "FG3_PCT",
        "FT_PCT",
        "OREB",
        "DREB",
        "TOV",
        "PLUS_MINUS"
    ]

    home_games = home_games[columns_to_keep]
    print(f"Kept {len(columns_to_keep)} columns.")

    #Calculate opponent's score
    home_games["OPP_PTS"] = home_games["PTS"] - home_games["PLUS_MINUS"]
    home_games["OPP_PTS"] = home_games["OPP_PTS"].astype(int)

    #Save to CSV
    output = '../data/raw/nba_games_2024_25.csv'
    home_games.to_csv(output, index=False)
    print(f"Data saved to {output}")

    return home_games

if __name__ == "__main__":
    games_df = get_season_games()