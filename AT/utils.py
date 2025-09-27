import pandas as pd
import json

# Load JSON
with open("example-game.json", "r") as f:
    data = json.load(f)

df = pd.DataFrame(data)

final_home = df.iloc[-1]["home_score"]
final_away = df.iloc[-1]["away_score"]
winner = "Home" if final_home > final_away else "Away"
stats = {}

for team in ["home", "away"]:
    team_df = df[df["home_away"] == team]
    team_stats = {}
    
    for event in team_df["event_type"].unique():
        event_df = team_df[team_df["event_type"] == event]
        
        event_stats = {
            "event_type": event,
            "home_away": team,
            "count": len(event_df),
        }
        
        if event in ["SCORE", "MISS"]:
            event_stats["shot_breakdown"] = (
                event_df.groupby("shot_type").size().to_dict()
            )
        
        if event == "REBOUND":
            event_stats["rebound_breakdown"] = (
                event_df.groupby("rebound_type").size().to_dict()
            )
        
        team_stats[event] = event_stats
    
    stats[team] = team_stats

result = {
    "Final Winner": winner,
    "Final Score": {"home": final_home, "away": final_away},
    "Detailed Stats": stats
}

print(result)
