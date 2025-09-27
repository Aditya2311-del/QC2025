"""
Quant Challenge 2025

Algorithmic strategy template
"""

from enum import Enum
from typing import Optional
import numpy as np
import pandas as pd

class Side(Enum):
    BUY = 0
    SELL = 1

class Ticker(Enum):
    # TEAM_A (home team)
    TEAM_A = 0

def place_market_order(side: Side, ticker: Ticker, quantity: float) -> None:
    """Place a market order.
    
    Parameters
    ----------
    side
        Side of order to place
    ticker
        Ticker of order to place
    quantity
        Quantity of order to place
    """
    return

def place_limit_order(side: Side, ticker: Ticker, quantity: float, price: float, ioc: bool = False) -> int:
    """Place a limit order.
    
    Parameters
    ----------
    side
        Side of order to place
    ticker
        Ticker of order to place
    quantity
        Quantity of order to place
    price
        Price of order to place
    ioc
        Immediate or cancel flag (FOK)

    Returns
    -------
    order_id
        Order ID of order placed
    """
    return 0

def cancel_order(ticker: Ticker, order_id: int) -> bool:
    """Cancel an order.
    
    Parameters
    ----------
    ticker
        Ticker of order to cancel
    order_id
        Order ID of order to cancel

    Returns
    -------
    success
        True if order was cancelled, False otherwise
    """
    return 0

class Strategy:
    """Template for a strategy."""

    def reset_state(self) -> None:
        """Reset the state of the strategy to the start of game position.
        
        Since the sandbox execution can start mid-game, we recommend creating a
        function which can be called from __init__ and on_game_event_update (END_GAME).

        Note: In production execution, the game will start from the beginning
        and will not be replayed.
        """
        self.position=0
        self.capital_remaining=100000.0
        self.home_score=0
        self.away_score=0
        self.time_remaining=2880
        self.game_total_time=2880
        self.last_home_score=0
        self.last_away_score=0
        self.best_bid=0
        self.best_ask=0
        self.last_prob=0.5
        self.alpha=0.85
        self.Max_position=500
        self.max_trade_size=50
        self.max_cap_risk=0.1 #10%

        self.trades_made=0
        self.start_capital=100000.0
        
        self.event_tracker=pd.DataFrame()
        print("State Reset")


    def __init__(self) -> None:
        """Your initialization code goes here."""
        self.reset_state()
    
    def can_trade(self,side,quantity):
        if quantity<=0:
            return False
        if not self.best_bid or not self.best_ask:
            return False
        
        
        if side==Side.BUY:
            new_position=self.position + quantity
            cost = quantity*self.best_ask
        else:
            new_position=self.position-quantity
            cost = quantity*(100 - self.best_bid)    
        if abs(new_position)>self.Max_position:
            return False
        if quantity>self.max_trade_size:
            return False
        if cost>self.capital_remaining*self.max_cap_risk:
            return False
        return True

    def smart_order(self,side,quantity,fair_value):
        if not self.can_trade(side,quantity):
            return
        if side==Side.BUY and self.best_ask:
            max_price = min(fair_value-0.5,self.best_ask)
            if max_price>0:
              place_limit_order(Side.BUY,Ticker.TEAM_A,quantity,max_price,ioc=True)
              print(f'Placed BUy limit ordern : {quantity}@{max_price}')
        elif side==Side.SELL and self.best_bid:
            min_price = max(fair_value+0.5,self.best_bid)
            if min_price<100:
              place_limit_order(Side.SELL,Ticker.TEAM_A,quantity,min_price,ioc=True)        
              print(f'Placed sell linit order : {quantity}@{min_price}')

    def probablity_estimator(self, home_score, away_score, time_left):
       if time_left <= 0:
          return 1.0 if home_score > away_score else 0.0
       score_diff = home_score - away_score
       prob = 1 / (1 + np.exp(-(score_diff / max(time_left, 1))))
       return prob

    def advanced_probablity(self,home_score,away_score,time_left,recent_event):
        '''just a idea not in implementation'''
        base_prob = self.probablity_estimator(home_score,away_score,time_left)

        if time_left<120:
            if home_score <away_score:
                base_prob *=1.1
            elif home_score> away_score:
                base_prob *=0.95

        momentum_score= sum([1 if event.home_score_change > event.away_score_change else -1 for event in recent_event[-5:]])  
        momentum_adj=momentum_score*0.01

        return max(0.05,min(0.95,base_prob+momentum_adj))          

    def on_trade_update(
        self, ticker: Ticker, side: Side, quantity: float, price: float
    ) -> None:
        """Called whenever two orders match. Could be one of your orders, or two other people's orders.
        Parameters
        ----------
        ticker
            Ticker of orders that were matched
        side:
            Side of orders that were matched
        quantity
            Volume traded
        price
            Price that trade was executed at
        """
        print(f"Python Trade update: {ticker} {side} {quantity} shares @ {price}")

    def on_orderbook_update(
        self, ticker: Ticker, side: Side, quantity: float, price: float
    ) -> None:
        """Called whenever the orderbook changes. This could be because of a trade, or because of a new order, or both.
        Parameters
        ----------
        ticker
            Ticker that has an orderbook update
        side
            Which orderbook was updated
        price
            Price of orderbook that has an update
        quantity
            Volume placed into orderbook
        """
        if side == Side.BUY:
            self.best_bid = price
        elif side == Side.SELL:
            self.best_ask = price

    def on_account_update(
        self,
        ticker: Ticker,
        side: Side,
        price: float,
        quantity: float,
        capital_remaining: float,
    ) -> None:
        """Called whenever one of your orders is filled.
        Parameters
        ----------
        ticker
            Ticker of order that was fulfilled
        side
            Side of order that was fulfilled
        price
            Price that order was fulfilled at
        quantity
            Volume of order that was fulfilled
        capital_remaining
            Amount of capital after fulfilling order
        """
        if side == Side.BUY:
            self.position += quantity
            self.capital_remaining -= price * quantity
        else:
            self.position -= quantity
            self.capital_remaining += price * quantity

        self.trades_made+=1
        mid_price=(self.best_ask+self.best_bid)/2 if self.best_bid and self.best_ask else 50
        Current_value= self.capital_remaining+self.position*mid_price
        pnl=Current_value-self.start_capital

        print(f"Account update: pos={self.position}, cash={self.capital_remaining} , PnL={pnl}")

    def on_game_event_update(self,
                           event_type: str,
                           home_away: str,
                           home_score: int,
                           away_score: int,
                           player_name: Optional[str],
                           substituted_player_name: Optional[str],
                           shot_type: Optional[str],
                           assist_player: Optional[str],
                           rebound_type: Optional[str],
                           coordinate_x: Optional[float],
                           coordinate_y: Optional[float],
                           time_seconds: Optional[float]
        ) -> None:
        """Called whenever a basketball game event occurs.
        Parameters
        ----------
        event_type
            Type of event that occurred
        home_score
            Home team score after event
        away_score
            Away team score after event
        player_name (Optional)
            Player involved in event
        substituted_player_name (Optional)
            Player being substituted out
        shot_type (Optional)
            Type of shot
        assist_player (Optional)
            Player who made the assist
        rebound_type (Optional)
            Type of rebound
        coordinate_x (Optional)
            X coordinate of shot location in feet
        coordinate_y (Optional)
            Y coordinate of shot location in feet
        time_seconds (Optional)
            Game time remaining in seconds
        """

        print(f"{event_type} {home_score} - {away_score}")
        
        try:
         if event_type == "END_GAME":
            self.reset_state()
            return
   
        except Exception as e:
          print(f"ERROR in on_game_event_update: {e}")

        event_data = {
          "event_type": event_type,
          "home_away": home_away,
          "home_score": home_score,
          "away_score": away_score,
          "player_name": player_name,
          "substituted_player_name": substituted_player_name,
          "shot_type": shot_type,
          "assist_player": assist_player,
          "rebound_type": rebound_type,
          "coordinate_x": coordinate_x,
          "coordinate_y": coordinate_y,
          "time_seconds": time_seconds
          }

        event_df = pd.DataFrame([event_data])
        self.event_tracker = pd.concat([self.event_tracker, event_df], ignore_index=True)
        
        self.last_home_score = home_score
        self.last_away_score = away_score
        if time_seconds is not None:
            self.time_remaining = time_seconds
        pre_prob=self.last_prob
        prob = self.alpha*(self.probablity_estimator(home_score,away_score,self.time_remaining)) +(1-self.alpha)*pre_prob
        fair_value = prob * 100
        print(f"Fair value={fair_value:.2f}, bid={self.best_bid}, ask={self.best_ask}")
        self.last_prob=prob
        if self.best_ask and fair_value > self.best_ask + 1:
            print(f"BUY condition met: fair={fair_value:.2f}, ask={self.best_ask}")
            quantity = min(int(50*(prob)), self.max_trade_size)
            print(f"Trying to buy {quantity} contracts")
            self.smart_order(Side.BUY, quantity, fair_value)

        elif self.best_bid and fair_value < self.best_bid - 1:
            quantity = min(int(50*(1-prob)), self.max_trade_size)
            print(f"Trying to sell {quantity} contracts")
            self.smart_order(Side.SELL, quantity, fair_value)
        else:
            print(f"No BUY: fair={fair_value:.2f}, ask={self.best_ask}")  

    def on_orderbook_snapshot(self, ticker: Ticker, bids: list, asks: list) -> None:
        """Called periodically with a complete snapshot of the orderbook.

        This provides the full current state of all bids and asks, useful for 
        verification and algorithms that need the complete market picture.

        Parameters
        ----------
        ticker
            Ticker of the orderbook snapshot (Ticker.TEAM_A)
        bids
            List of (price, quantity) tuples for all current bids, sorted by price descending
        asks  
            List of (price, quantity) tuples for all current asks, sorted by price ascending
        """
        # Reset the state of local books
        if bids:
            self.best_bid = bids[0][0]
        if asks:
            self.best_ask = asks[0][0]

