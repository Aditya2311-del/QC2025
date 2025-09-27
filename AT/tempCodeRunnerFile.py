import pandas as pd
import json

with open("example-game.json", "r") as f:
    data = json.load(f)

df = pd.DataFrame(data)

final_home = df.iloc[-1]["home_score"]
final_away = df.iloc[-1]["away_score"]
winner = "Home" if final_home > final_away else "Away"

home_3_scored = df[(df["home_away"]=="home") & (df["event_type"]=="SCORE") & (df["shot_type"]=="THREE_POINT")]
home_3_missed = df[(df["home_away"]=="home") & (df["event_type"]=="MISS") & (df["shot_type"]=="THREE_POINT")]

away_3_scored = df[(df["home_away"]=="away") & (df["event_type"]=="SCORE") & (df["shot_type"]=="THREE_POINT")]
away_3_missed = df[(df["home_away"]=="away") & (df["event_type"]=="MISS") & (df["shot_type"]=="THREE_POINT")]

result = {
    "Final Winner": winner,
    "Home 3-Pointers": {"Scored": len(home_3_scored), "Missed": len(home_3_missed)},
    "Away 3-Pointers": {"Scored": len(away_3_scored), "Missed": len(away_3_missed)},
}

print(result)
