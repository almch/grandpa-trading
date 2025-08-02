"""
Модели данных для торговой стратегии
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
from enum import Enum

class SignalType(Enum):
    """Типы торговых сигналов"""
    BUY = "BUY"
    SELL = "SELL"

class PositionStatus(Enum):
    """Статусы позиций"""
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    CANCELLED = "CANCELLED"

@dataclass
class Candle:
    """Модель свечи"""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    
    def __post_init__(self):
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp.replace('Z', '+00:00'))

@dataclass
class SwingPoint:
    """Точка свинга (пик или дно)"""
    timestamp: datetime
    price: float
    point_type: str  # 'high' или 'low'
    index: int
    
    def __post_init__(self):
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp.replace('Z', '+00:00'))

@dataclass
class WPattern:
    """Бычий паттерн с импульсной волной"""
    first_bottom: SwingPoint      # Точка 1 - первый пик
    neckline_high: SwingPoint     # Точка 2 - дно
    second_bottom: SwingPoint     # Точка 3 - второй пик
    neckline_price: float         # Цена дна
    pattern_height: float         # Высота паттерна
    confidence: float             # Уверенность паттерна
    main_peak: Optional[SwingPoint] = None      # Точка 4 - главная вершина
    entry_point: Optional[SwingPoint] = None    # Точка 5 - точка входа
    
    def is_valid(self, config: dict) -> bool:
        """Проверка валидности бычьего паттерна"""
        # Проверка минимальной высоты
        if self.pattern_height < config['w_pattern']['min_swing_height']:
            return False
            
        # Проверка структуры паттерна
        if not self.main_peak or not self.entry_point:
            return False
            
        # Проверка что второй пик выше первого
        if self.second_bottom.price <= self.first_bottom.price:
            return False
            
        # Проверка что главная вершина выше второго пика
        if self.main_peak.price <= self.second_bottom.price:
            return False
            
        # Проверка что точка входа ниже первого пика
        if self.entry_point.price >= self.first_bottom.price:
            return False
            
        return True

@dataclass
class TradeSignal:
    """Торговый сигнал"""
    timestamp: datetime
    signal_type: SignalType
    entry_price: float
    stop_loss: float
    take_profit: float
    confidence: float
    pattern: WPattern
    timeframe: str
    
    def __post_init__(self):
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp.replace('Z', '+00:00'))

@dataclass
class Position:
    """Торговая позиция"""
    id: str
    signal: TradeSignal
    entry_time: datetime
    entry_price: float
    stop_loss: float
    take_profit: float
    size: float
    status: PositionStatus
    exit_time: Optional[datetime] = None
    exit_price: Optional[float] = None
    pnl: Optional[float] = None
    
    def __post_init__(self):
        if isinstance(self.entry_time, str):
            self.entry_time = datetime.fromisoformat(self.entry_time.replace('Z', '+00:00'))
        if self.exit_time and isinstance(self.exit_time, str):
            self.exit_time = datetime.fromisoformat(self.exit_time.replace('Z', '+00:00'))

@dataclass
class BacktestResult:
    """Результат бектестинга"""
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    total_pnl: float
    max_drawdown: float
    sharpe_ratio: float
    positions: List[Position]
    equity_curve: List[dict] 