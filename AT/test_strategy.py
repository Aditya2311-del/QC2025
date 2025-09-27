import json
from test import Strategy, Side, Ticker

with open("C:\\QC25\\AT\\example-game.json") as f:
    game_events = json.load(f)


bot = Strategy()

f# initial orderbook
bot.on_orderbook_snapshot(
    Ticker.TEAM_A,
    bids=[(80.0, 10), (47.5, 5)],
    asks=[(52.0, 10), (53.0, 5)]
)


for event in game_events:
    bot.on_game_event_update(
        event_type=event["event_type"],
        home_away=event["home_away"],
        home_score=event["home_score"],
        away_score=event["away_score"],
        player_name=event.get("player_name"),
        substituted_player_name=event.get("substituted_player_name"),
        shot_type=event.get("shot_type"),
        assist_player=event.get("assist_player"),
        rebound_type=event.get("rebound_type"),
        coordinate_x=event.get("coordinate_x"),
        coordinate_y=event.get("coordinate_y"),
        time_seconds=event.get("time_seconds")
    )
last_price = bot.best_bid or bot.best_ask or 50 
pnl = bot.position * last_price + bot.cash - 100000
print(f"Final PnL: {pnl}")
