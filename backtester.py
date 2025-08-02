"""
Модуль бектестинга торговой стратегии
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
import uuid

from models import Candle, Position, PositionStatus, BacktestResult
from strategy import TradingStrategy
from data_loader import DataLoader
from config import BACKTEST_CONFIG

class Backtester:
    """Класс для бектестинга торговой стратегии"""
    
    def __init__(self, strategy: TradingStrategy, config: dict = None):
        self.strategy = strategy
        self.config = config or BACKTEST_CONFIG
        self.positions: List[Position] = []
        self.equity_curve: List[Dict] = []
        self.current_capital = self.config['initial_capital']
        
    def run_backtest(self, candles: List[Candle], 
                    data_loader: DataLoader) -> BacktestResult:
        """Запуск бектестинга"""
        print("Запуск бектестинга...")
        
        # Инициализация
        self.positions = []
        self.equity_curve = []
        self.current_capital = self.config['initial_capital']
        
        # Мультитаймфреймный анализ
        signals = self.strategy.multi_timeframe_analysis(data_loader, "BTCUSDT")
        
        print(f"Найдено {len(signals)} сигналов")
        
        # Симуляция торговли
        for i, candle in enumerate(candles):
            # Проверяем открытые позиции
            self._check_positions(candle)
            
            # Ищем новые сигналы
            current_signals = [s for s in signals if s.timestamp <= candle.timestamp]
            
            for signal in current_signals:
                if self._can_open_position(signal):
                    self._open_position(signal, candle)
            
            # Обновляем кривую доходности
            self._update_equity_curve(candle)
        
        # Закрываем все открытые позиции
        self._close_all_positions(candles[-1])
        
        # Вычисляем результаты
        return self._calculate_results()
    
    def _can_open_position(self, signal) -> bool:
        """Проверка возможности открытия новой позиции"""
        # Проверяем максимальное количество позиций
        open_positions = [p for p in self.positions if p.status == PositionStatus.OPEN]
        if len(open_positions) >= self.config['max_positions']:
            return False
        
        # Проверяем что сигнал еще не использован
        used_signals = [p.signal for p in self.positions]
        if signal in used_signals:
            return False
        
        return True
    
    def _open_position(self, signal, candle: Candle):
        """Открытие новой позиции"""
        position_size = self.current_capital * self.config['position_size']
        
        # Учитываем комиссию и проскальзывание
        entry_price = signal.entry_price * (1 + self.config['slippage'])
        actual_entry_price = entry_price * (1 + self.config['commission'])
        
        position = Position(
            id=str(uuid.uuid4()),
            signal=signal,
            entry_time=candle.timestamp,
            entry_price=actual_entry_price,
            stop_loss=signal.stop_loss,
            take_profit=signal.take_profit,
            size=position_size,
            status=PositionStatus.OPEN
        )
        
        self.positions.append(position)
        
        print(f"Открыта позиция: {position.id}")
        print(f"  Вход: {actual_entry_price:.4f}")
        print(f"  SL: {signal.stop_loss:.4f}")
        print(f"  TP: {signal.take_profit:.4f}")
        print(f"  Размер: {position_size:.2f}")
    
    def _check_positions(self, candle: Candle):
        """Проверка открытых позиций"""
        for position in self.positions:
            if position.status != PositionStatus.OPEN:
                continue
            
            # Проверяем стоп-лосс
            if candle.low <= position.stop_loss:
                self._close_position(position, candle, position.stop_loss, "SL")
                continue
            
            # Проверяем тейк-профит
            if candle.high >= position.take_profit:
                self._close_position(position, candle, position.take_profit, "TP")
                continue
    
    def _close_position(self, position: Position, candle: Candle, 
                       exit_price: float, reason: str):
        """Закрытие позиции"""
        # Учитываем комиссию и проскальзывание
        actual_exit_price = exit_price * (1 - self.config['commission'])
        
        position.exit_time = candle.timestamp
        position.exit_price = actual_exit_price
        position.status = PositionStatus.CLOSED
        
        # Вычисляем P&L
        if position.signal.signal_type.value == "BUY":
            position.pnl = (actual_exit_price - position.entry_price) * position.size
        else:
            position.pnl = (position.entry_price - actual_exit_price) * position.size
        
        # Обновляем капитал
        self.current_capital += position.pnl
        
        print(f"Закрыта позиция: {position.id} ({reason})")
        print(f"  P&L: {position.pnl:.2f}")
        print(f"  Капитал: {self.current_capital:.2f}")
    
    def _close_all_positions(self, last_candle: Candle):
        """Закрытие всех открытых позиций"""
        for position in self.positions:
            if position.status == PositionStatus.OPEN:
                self._close_position(position, last_candle, last_candle.close, "END")
    
    def _update_equity_curve(self, candle: Candle):
        """Обновление кривой доходности"""
        # Вычисляем текущую стоимость открытых позиций
        unrealized_pnl = 0
        for position in self.positions:
            if position.status == PositionStatus.OPEN:
                if position.signal.signal_type.value == "BUY":
                    unrealized_pnl += (candle.close - position.entry_price) * position.size
                else:
                    unrealized_pnl += (position.entry_price - candle.close) * position.size
        
        total_equity = self.current_capital + unrealized_pnl
        
        self.equity_curve.append({
            'timestamp': candle.timestamp,
            'equity': total_equity,
            'capital': self.current_capital,
            'unrealized_pnl': unrealized_pnl
        })
    
    def _calculate_results(self) -> BacktestResult:
        """Вычисление результатов бектестинга"""
        closed_positions = [p for p in self.positions if p.status == PositionStatus.CLOSED]
        
        if not closed_positions:
            return BacktestResult(
                total_trades=0,
                winning_trades=0,
                losing_trades=0,
                win_rate=0.0,
                total_pnl=0.0,
                max_drawdown=0.0,
                sharpe_ratio=0.0,
                positions=self.positions,
                equity_curve=self.equity_curve
            )
        
        # Базовая статистика
        total_trades = len(closed_positions)
        winning_trades = len([p for p in closed_positions if p.pnl > 0])
        losing_trades = len([p for p in closed_positions if p.pnl < 0])
        win_rate = winning_trades / total_trades if total_trades > 0 else 0.0
        
        # P&L
        total_pnl = sum(p.pnl for p in closed_positions)
        
        # Максимальная просадка
        max_drawdown = self._calculate_max_drawdown()
        
        # Коэффициент Шарпа
        sharpe_ratio = self._calculate_sharpe_ratio()
        
        return BacktestResult(
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            win_rate=win_rate,
            total_pnl=total_pnl,
            max_drawdown=max_drawdown,
            sharpe_ratio=sharpe_ratio,
            positions=self.positions,
            equity_curve=self.equity_curve
        )
    
    def _calculate_max_drawdown(self) -> float:
        """Вычисление максимальной просадки"""
        if not self.equity_curve:
            return 0.0
        
        equity_values = [point['equity'] for point in self.equity_curve]
        peak = equity_values[0]
        max_dd = 0.0
        
        for equity in equity_values:
            if equity > peak:
                peak = equity
            drawdown = (peak - equity) / peak if peak > 0 else 0.0
            max_dd = max(max_dd, drawdown)
        
        return max_dd
    
    def _calculate_sharpe_ratio(self) -> float:
        """Вычисление коэффициента Шарпа"""
        if len(self.equity_curve) < 2:
            return 0.0
        
        equity_values = [point['equity'] for point in self.equity_curve]
        returns = np.diff(equity_values) / equity_values[:-1]
        
        if len(returns) == 0:
            return 0.0
        
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0.0
        
        # Годовой коэффициент Шарпа (предполагаем 252 торговых дня)
        sharpe = (mean_return * 252) / (std_return * np.sqrt(252))
        
        return sharpe
    
    def print_results(self, results: BacktestResult):
        """Вывод результатов бектестинга"""
        print("\n" + "="*50)
        print("РЕЗУЛЬТАТЫ БЕКТЕСТИНГА")
        print("="*50)
        print(f"Всего сделок: {results.total_trades}")
        print(f"Прибыльных: {results.winning_trades}")
        print(f"Убыточных: {results.losing_trades}")
        print(f"Процент успешных: {results.win_rate:.2%}")
        print(f"Общий P&L: {results.total_pnl:.2f}")
        print(f"Максимальная просадка: {results.max_drawdown:.2%}")
        print(f"Коэффициент Шарпа: {results.sharpe_ratio:.2f}")
        print("="*50)
        
        # Детали по позициям
        if results.positions:
            print("\nДЕТАЛИ ПОЗИЦИЙ:")
            for i, position in enumerate(results.positions, 1):
                if position.status == PositionStatus.CLOSED:
                    print(f"{i}. {position.id[:8]} - P&L: {position.pnl:.2f}") 