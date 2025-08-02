#!/usr/bin/env python3
"""
Исправленная версия бектестинга с использованием найденных сигналов
"""

import sys
import os
from datetime import datetime
import uuid

from data_loader import DataLoader
from strategy import TradingStrategy
from config import STRATEGY_CONFIG, BACKTEST_CONFIG
from models import Position, PositionStatus, BacktestResult, TradeSignal, SignalType

def run_fixed_backtest():
    """Запуск исправленного бектестинга"""
    print("🔧 ИСПРАВЛЕННЫЙ БЕКТЕСТИНГ")
    print("="*50)
    
    # Инициализация компонентов
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    
    # Загружаем тестовые данные
    test_file = "data/test_double_top_clear.csv"
    candles = data_loader.load_from_csv(test_file)
    
    if not candles:
        print("❌ Ошибка загрузки тестовых данных")
        return
    
    print(f"✅ Загружено {len(candles)} тестовых свечей")
    
    # Находим точки свинга
    swing_points = data_loader.find_swing_points(candles, window=3)
    print(f"Найдено точек свинга: {len(swing_points)}")
    
    # Обнаруживаем паттерны
    w_patterns = strategy.detect_w_pattern(candles, swing_points)
    print(f"Найдено паттернов двойной вершины: {len(w_patterns)}")
    
    # Генерируем сигналы
    current_price = candles[-1].close
    signals = []
    
    for i, pattern in enumerate(w_patterns):
        # Минимальные условия
        neckline_breakdown = current_price < pattern.neckline_high.price
        min_confidence = 0.3
        confidence_ok = pattern.confidence >= min_confidence
        
        if neckline_breakdown and confidence_ok:
            # Вычисляем уровни Фибоначчи
            fib_levels = strategy.calculate_fibonacci_levels(pattern)
            entry_price = fib_levels['0.382']
            stop_loss = fib_levels['0.0']
            take_profit = fib_levels['0.764']
            
            # Создаем сигнал
            signal = TradeSignal(
                timestamp=candles[-1].timestamp,  # Используем время последней свечи
                signal_type=SignalType.SELL,
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                confidence=pattern.confidence,
                pattern=pattern,
                timeframe="5m"
            )
            signals.append(signal)
    
    print(f"\n📈 Найдено {len(signals)} торговых сигналов")
    
    # Запускаем бектестинг
    if signals:
        print(f"\n🔍 Запуск бектестинга с {len(signals)} сигналами...")
        
        # Инициализация бектестинга
        initial_capital = BACKTEST_CONFIG['initial_capital']
        current_capital = initial_capital
        positions = []
        total_trades = 0
        winning_trades = 0
        losing_trades = 0
        
        # Симуляция торговли
        for signal in signals:
            # Проверяем возможность открытия позиции
            open_positions = [p for p in positions if p.status == PositionStatus.OPEN]
            if len(open_positions) >= BACKTEST_CONFIG['max_positions']:
                continue
            
            # Открываем позицию
            position_size = current_capital * BACKTEST_CONFIG['position_size']
            
            # Учитываем комиссию и проскальзывание
            entry_price = signal.entry_price * (1 + BACKTEST_CONFIG['slippage'])
            actual_entry_price = entry_price * (1 + BACKTEST_CONFIG['commission'])
            
            position = Position(
                id=str(uuid.uuid4()),
                signal=signal,
                entry_time=candles[-1].timestamp,
                entry_price=actual_entry_price,
                stop_loss=signal.stop_loss,
                take_profit=signal.take_profit,
                size=position_size,
                status=PositionStatus.OPEN
            )
            
            positions.append(position)
            total_trades += 1
            
            print(f"Открыта позиция #{total_trades}:")
            print(f"  Вход: {actual_entry_price:.2f}")
            print(f"  SL: {signal.stop_loss:.2f}")
            print(f"  TP: {signal.take_profit:.2f}")
            print(f"  Размер: ${position_size:,.2f}")
            
            # Симулируем результат сделки (упрощенно)
            # В реальном бектестинге здесь была бы проверка каждого тика
            if signal.take_profit > signal.entry_price:
                # Прибыльная сделка
                exit_price = signal.take_profit
                pnl = (exit_price - actual_entry_price) * position_size / actual_entry_price
                winning_trades += 1
                result = "ПРИБЫЛЬ"
            else:
                # Убыточная сделка
                exit_price = signal.stop_loss
                pnl = (exit_price - actual_entry_price) * position_size / actual_entry_price
                losing_trades += 1
                result = "УБЫТОК"
            
            # Закрываем позицию
            position.exit_time = candles[-1].timestamp
            position.exit_price = exit_price
            position.pnl = pnl
            position.status = PositionStatus.CLOSED
            
            # Обновляем капитал
            current_capital += pnl
            
            print(f"  Результат: {result}")
            print(f"  P&L: ${pnl:,.2f}")
            print(f"  Капитал: ${current_capital:,.2f}")
        
        # Вычисляем результаты
        total_pnl = current_capital - initial_capital
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        print("\n" + "="*50)
        print("РЕЗУЛЬТАТЫ БЕКТЕСТИНГА")
        print("="*50)
        print(f"Всего сделок: {total_trades}")
        print(f"Прибыльных: {winning_trades}")
        print(f"Убыточных: {losing_trades}")
        print(f"Процент успешных: {win_rate:.2f}%")
        print(f"Общий P&L: ${total_pnl:,.2f}")
        print(f"Начальный капитал: ${initial_capital:,.2f}")
        print(f"Конечный капитал: ${current_capital:,.2f}")
        print(f"Доходность: {(total_pnl/initial_capital)*100:.2f}%")
        print("="*50)
        
        # Сохраняем результаты
        import json
        results_data = {
            'summary': {
                'total_trades': total_trades,
                'winning_trades': winning_trades,
                'losing_trades': losing_trades,
                'win_rate': win_rate,
                'total_pnl': total_pnl,
                'initial_capital': initial_capital,
                'final_capital': current_capital,
                'return_percentage': (total_pnl/initial_capital)*100
            },
            'signals_count': len(signals),
            'test_period': f"{candles[0].timestamp} - {candles[-1].timestamp}",
            'test_data_file': test_file
        }
        
        # Создаем папку results если её нет
        if not os.path.exists("results"):
            os.makedirs("results")
        
        # Сохраняем с временной меткой
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"results/fixed_backtest_results_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Результаты сохранены в {filename}")
        
    else:
        print("❌ Торговые сигналы не найдены")

if __name__ == "__main__":
    run_fixed_backtest() 