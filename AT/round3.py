"""
Quant Challenge 2025

Enhanced Algorithmic Trading Strategy for Basketball Markets
"""

from enum import Enum
from typing import Optional
import pandas as pd
import numpy as np
from collections import deque

class Side(Enum):
    BUY = 0
    SELL = 1

class Ticker(Enum):
    # TEAM_A (home team)
    TEAM_A = 0

def place_market_order(side: Side, ticker: Ticker, quantity: float) -> None:
    """Place a market order."""
    return

def place_limit_order(side: Side, ticker: Ticker, quantity: float, price: float, ioc: bool = False) -> int:
    """Place a limit order."""
    return 0

def cancel_order(ticker: Ticker, order_id: int) -> bool:
    """Cancel an order."""
    return False

class Strategy:
    """Enhanced strategy with risk management and probabilistic pricing."""

    def reset_state(self) -> None:
        """Reset the state of the strategy to the start of game position."""
        # Position and capital management
        self.position = 0
        self.capital_remaining = 100000.0
        self.start_capital = 100000.0
        
        # Game state
        self.home_score = 0
        self.away_score = 0
        self.time_remaining = 2880 
        self.game_total_time = 2880
        self.last_home_score = 0
        self.last_away_score = 0
        
       
        self.best_bid = None
        self.best_ask = None
        self.bid_size = 0
        self.ask_size = 0
        self.last_trade_price = 50.0
        self.spread_history = deque(maxlen=20)
        
        
        self.base_prob = 0.5
        self.current_fair_value = 50.0
        self.momentum_factor = 0.0
        
       
        self.max_position = 300  
        self.max_trade_size = 30  
        self.max_capital_risk_pct = 0.05   
        self.stop_loss_threshold = 0.97  
        self.max_drawdown = 0.15  
        
        
        self.min_edge = 1.0  
        self.spread_threshold = 3.0  
        self.momentum_window = 10  
        self.volatility_multiplier = 1.0
        
        
        self.trades_made = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.peak_capital = 100000.0
        self.current_drawdown = 0.0
        
        
        self.recent_events = deque(maxlen=self.momentum_window)
        self.scoring_runs = {"home": 0, "away": 0}
        self.last_score_time = self.time_remaining
        
       
        self.pending_orders = {}
        self.filled_orders = []
        
        print("Strategy state reset completed")

    def __init__(self) -> None:
        """Initialize the strategy."""
        self.reset_state()
    
    def calculate_fair_value(self) -> float:
        """
        Calculate fair value based on multiple factors:
        1. Score differential
        2. Time remaining
        3. Recent momentum
        4. Scoring patterns
        """
        if self.time_remaining <= 0:
            return 100.0 if self.home_score > self.away_score else 0.0
        
        
        score_diff = self.home_score - self.away_score
        time_factor = self.time_remaining / self.game_total_time
        
        
        score_weight = 1 - (time_factor * 0.5)
        
        
        if score_diff == 0:
            score_prob = 0.5
        else:
            
            sensitivity = 0.05 * (1 + (1 - time_factor))
            score_prob = 1 / (1 + np.exp(-score_diff * sensitivity))
        
        
        momentum_prob = self.calculate_momentum_probability()
        
        
        combined_prob = (score_prob * score_weight + 
                        momentum_prob * (1 - score_weight) * 0.3 +
                        self.base_prob * time_factor * 0.7)
        
        
        fair_value = combined_prob * 100
        
        
        fair_value = max(5.0, min(95.0, fair_value))
        
        self.current_fair_value = fair_value
        return fair_value
    
    def calculate_momentum_probability(self) -> float:
        """Calculate probability based on recent scoring momentum."""
        if not self.recent_events:
            return 0.5
        
        home_recent_score = sum(1 for e in self.recent_events if e.get("team") == "home")
        away_recent_score = sum(1 for e in self.recent_events if e.get("team") == "away")
        
        total_recent = home_recent_score + away_recent_score
        if total_recent == 0:
            return 0.5
        
        return home_recent_score / total_recent
    
    def calculate_position_size(self, side: Side, fair_value: float, market_price: float) -> float:
        """
        Calculate optimal position size based on Kelly Criterion with safety factor.
        """
       
        if side == Side.BUY:
            edge = (fair_value - market_price) / market_price
        else:
            edge = (market_price - fair_value) / (100 - market_price)
        
 
        if abs(edge) < self.min_edge / 100:
            return 0

        kelly_fraction = min(0.25 * abs(edge), 0.1)
    
        available_capital = self.capital_remaining * self.max_capital_risk_pct
        position_size = kelly_fraction * available_capital / market_price
   
        position_size = min(position_size, self.max_trade_size)
 
        position_factor = 1 - (abs(self.position) / self.max_position)
        position_size *= position_factor
      
        if len(self.spread_history) > 5:
            avg_spread = np.mean(list(self.spread_history))
            if avg_spread > 2:
                self.volatility_multiplier = max(0.5, 1 - (avg_spread - 2) * 0.1)
            else:
                self.volatility_multiplier = 1.0
        
        position_size *= self.volatility_multiplier
     
        return int(position_size)
    
    def can_trade(self, side: Side, quantity: float) -> bool:
        """Check if trade meets all risk constraints."""
        if quantity <= 0:
            return False
    
        if not self.best_bid or not self.best_ask:
            return False
      
        spread = self.best_ask - self.best_bid
        if spread > self.spread_threshold:
            return False
   
        if side == Side.BUY:
            new_position = self.position + quantity
            cost = quantity * self.best_ask
        else:
            new_position = self.position - quantity
            cost = quantity * (100 - self.best_bid)
        
        if abs(new_position) > self.max_position:
            return False
    
        if cost > self.capital_remaining * self.max_capital_risk_pct:
            return False
        
   
        if self.capital_remaining < self.start_capital * self.stop_loss_threshold:
            print(f"Stop loss triggered: {self.capital_remaining} < {self.start_capital * self.stop_loss_threshold}")
            return False
        
        self.current_drawdown = (self.peak_capital - self.capital_remaining) / self.peak_capital
        if self.current_drawdown > self.max_drawdown:
            print(f"Max drawdown exceeded: {self.current_drawdown:.2%}")
            return False
        
        return True
    
    def smart_order(self, side: Side, quantity: float, fair_value: float) -> None:
        """Place orders with optimal pricing strategy."""
        if not self.can_trade(side, quantity):
            return
        
        if side == Side.BUY and self.best_ask:

            max_price = min(fair_value - 0.5, self.best_ask - 0.1)
            if max_price > 0 and max_price < fair_value:
                order_id = place_limit_order(Side.BUY, Ticker.TEAM_A, quantity, max_price, ioc=True)
                self.pending_orders[order_id] = {
                    "side": Side.BUY,
                    "quantity": quantity,
                    "price": max_price,
                    "fair_value": fair_value
                }
                print(f'Placed BUY limit order: {quantity}@{max_price:.2f} (FV: {fair_value:.2f})')
                
        elif side == Side.SELL and self.best_bid:
  
            min_price = max(fair_value + 0.5, self.best_bid + 0.1)
            if min_price < 100 and min_price > fair_value:
                order_id = place_limit_order(Side.SELL, Ticker.TEAM_A, quantity, min_price, ioc=True)
                self.pending_orders[order_id] = {
                    "side": Side.SELL,
                    "quantity": quantity,
                    "price": min_price,
                    "fair_value": fair_value
                }
                print(f'Placed SELL limit order: {quantity}@{min_price:.2f} (FV: {fair_value:.2f})')

    def on_trade_update(self, ticker: Ticker, side: Side, quantity: float, price: float) -> None:
        """Process trade updates and adjust strategy."""
        self.last_trade_price = price
        

        if price > self.current_fair_value + 2:
            print(f"Market overvalued: Price {price:.2f} > FV {self.current_fair_value:.2f}")
  
            if self.position > 0:
                sell_quantity = self.calculate_position_size(Side.SELL, self.current_fair_value, price)
                if sell_quantity > 0:
                    self.smart_order(Side.SELL, min(sell_quantity, self.position), self.current_fair_value)
                    
        elif price < self.current_fair_value - 2:
            print(f"Market undervalued: Price {price:.2f} < FV {self.current_fair_value:.2f}")
   
            buy_quantity = self.calculate_position_size(Side.BUY, self.current_fair_value, price)
            if buy_quantity > 0:
                self.smart_order(Side.BUY, buy_quantity, self.current_fair_value)

    def on_orderbook_update(self, ticker: Ticker, side: Side, quantity: float, price: float) -> None:
        """Update internal orderbook state."""
        pass

    def on_account_update(self, ticker: Ticker, side: Side, price: float, 
                         quantity: float, capital_remaining: float) -> None:
        """Track filled orders and update performance metrics."""
        self.capital_remaining = capital_remaining
        self.peak_capital = max(self.peak_capital, capital_remaining)
        
        # Update position
        if side == Side.BUY:
            self.position += quantity
            print(f"BOUGHT {quantity} @ {price:.2f}, Position: {self.position}, Capital: {capital_remaining:.2f}")
        else:
            self.position -= quantity
            print(f"SOLD {quantity} @ {price:.2f}, Position: {self.position}, Capital: {capital_remaining:.2f}")
        
        self.trades_made += 1
        
        # Track P&L
        if capital_remaining > self.peak_capital * 0.99:
            self.winning_trades += 1
        else:
            self.losing_trades += 1

    def on_game_event_update(self, event_type: str, home_away: str, home_score: int, away_score: int,
                           player_name: Optional[str], substituted_player_name: Optional[str],
                           shot_type: Optional[str], assist_player: Optional[str],
                           rebound_type: Optional[str], coordinate_x: Optional[float],
                           coordinate_y: Optional[float], time_seconds: Optional[float]) -> None:
        """Process game events and update trading signals."""
        
      
        self.last_home_score = self.home_score
        self.last_away_score = self.away_score
        self.home_score = home_score
        self.away_score = away_score
        
        if time_seconds is not None:
            self.time_remaining = time_seconds
        
        if event_type in ["SHOT_MADE", "THREE_POINTER", "FREE_THROW"]:
            team = "home" if home_away == "HOME" else "away"
            self.recent_events.append({"team": team, "type": event_type, "time": self.time_remaining})
            
            if team == "home" and self.home_score > self.last_home_score:
                self.scoring_runs["home"] += 1
                self.scoring_runs["away"] = 0
            elif team == "away" and self.away_score > self.last_away_score:
                self.scoring_runs["away"] += 1
                self.scoring_runs["home"] = 0
        
       
        fair_value = self.calculate_fair_value()
        
        if event_type in ["SHOT_MADE", "THREE_POINTER", "STEAL", "BLOCK"]:
            
            if self.scoring_runs["home"] >= 3 and fair_value < 60:
             
                buy_quantity = self.calculate_position_size(Side.BUY, fair_value, self.best_ask or 50)
                if buy_quantity > 0:
                    self.smart_order(Side.BUY, buy_quantity, fair_value)
                    
            elif self.scoring_runs["away"] >= 3 and fair_value > 40:
               
                sell_quantity = self.calculate_position_size(Side.SELL, fair_value, self.best_bid or 50)
                if sell_quantity > 0 and self.position > 0:
                    self.smart_order(Side.SELL, min(sell_quantity, self.position), fair_value)
        
   
        if event_type == "END_QUARTER":
            print(f"Quarter ended. Score: {home_score}-{away_score}, Position: {self.position}")
          
            if abs(self.position) > self.max_position * 0.7:
               
                if self.position > 0:
                    self.smart_order(Side.SELL, abs(self.position) // 3, fair_value)
                else:
                    self.smart_order(Side.BUY, abs(self.position) // 3, fair_value)
        
        if event_type == "END_GAME":
            print(f"Game ended. Final score: {home_score}-{away_score}")
            print(f"Final position: {self.position}, Capital: {self.capital_remaining:.2f}")
            print(f"Trades: {self.trades_made}, Win rate: {self.winning_trades}/{self.trades_made if self.trades_made > 0 else 1}")
            self.reset_state()

    def on_orderbook_snapshot(self, ticker: Ticker, bids: list, asks: list) -> None:
        """Process complete orderbook snapshot for better pricing decisions."""
        if bids:
            self.best_bid = bids[0][0]
            self.bid_size = sum(q for _, q in bids[:3]) 
        
        if asks:
            self.best_ask = asks[0][0]
            self.ask_size = sum(q for _, q in asks[:3]) 
        
       
        if self.best_bid and self.best_ask:
            spread = self.best_ask - self.best_bid
            self.spread_history.append(spread)
            
         
            fair_value = self.calculate_fair_value()
            
            if spread <= 1.0:  
                if self.best_ask < fair_value - self.min_edge:
                    
                    buy_quantity = self.calculate_position_size(Side.BUY, fair_value, self.best_ask)
                    if buy_quantity > 0:
                        self.smart_order(Side.BUY, buy_quantity, fair_value)
                        
                elif self.best_bid > fair_value + self.min_edge:
                    
                    if self.position > 0:
                        sell_quantity = self.calculate_position_size(Side.SELL, fair_value, self.best_bid)
                        if sell_quantity > 0:
                            self.smart_order(Side.SELL, min(sell_quantity, self.position), fair_value)