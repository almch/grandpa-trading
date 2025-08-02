#!/usr/bin/env python3
"""
Запуск полного бектестинга с найденными сигналами
"""

import sys
import os
from datetime import datetime

from data_loader import DataLoader
from strategy import TradingStrategy
from backtester import Backtester
from config import STRATEGY_CONFIG, BACKTEST_CONFIG

def run_full_backtest():
    """Запуск полного бектестинга"""
    print("🚀 ЗАПУСК ПОЛНОГО БЕКТЕСТИНГА")
    print("="*50)
    
    # Инициализация компонентов
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    backtester = Backtester(strategy, BACKTEST_CONFIG)
    
    # Загружаем тестовые данные
    test_file = "data/test_double_top_clear.csv"
    candles = data_loader.load_from_csv(test_file)
    
    if not candles:
        print("❌ Ошибка загрузки тестовых данных")
        return
    
    print(f"✅ Загружено {len(candles)} тестовых свечей")
    print(f"Период: {candles[0].timestamp} - {candles[-1].timestamp}")
    
    # Находим точки свинга
    swing_points = data_loader.find_swing_points(candles, window=3)
    print(f"Найдено точек свинга: {len(swing_points)}")
    
    # Обнаруживаем паттерны
    w_patterns = strategy.detect_w_pattern(candles, swing_points)
    print(f"Найдено паттернов двойной вершины: {len(w_patterns)}")
    
    # Генерируем сигналы с минимальными условиями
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
            
            # Создаем сигнал вручную
            from models import TradeSignal, SignalType
            signal = TradeSignal(
                timestamp=datetime.now(),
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
    
    # Показываем первые 5 сигналов
    for i, signal in enumerate(signals[:5]):
        print(f"\nСигнал {i+1}:")
        print(f"  Вход: {signal.entry_price:.2f}")
        print(f"  SL: {signal.stop_loss:.2f}")
        print(f"  TP: {signal.take_profit:.2f}")
        print(f"  Уверенность: {signal.confidence:.2f}")
    
    # Запускаем бектестинг
    if signals:
        print(f"\n🔍 Запуск бектестинга с {len(signals)} сигналами...")
        
        # Устанавливаем сигналы в стратегию
        strategy.signals = signals
        
        # Запускаем бектестинг
        results = backtester.run_backtest(candles, data_loader)
        
        # Выводим результаты
        print("\n" + "="*50)
        print("РЕЗУЛЬТАТЫ БЕКТЕСТИНГА")
        print("="*50)
        backtester.print_results(results)
        
        # Дополнительная информация
        print(f"\n📊 ДЕТАЛЬНАЯ ИНФОРМАЦИЯ:")
        print(f"  Начальный капитал: ${BACKTEST_CONFIG['initial_capital']:,.2f}")
        print(f"  Комиссия: {BACKTEST_CONFIG['commission']*100:.1f}%")
        print(f"  Проскальзывание: {BACKTEST_CONFIG['slippage']*100:.2f}%")
        print(f"  Размер позиции: {BACKTEST_CONFIG['position_size']*100:.0f}%")
        
        # Сохраняем результаты
        import json
        results_data = {
            'summary': {
                'total_trades': results.total_trades,
                'winning_trades': results.winning_trades,
                'losing_trades': results.losing_trades,
                'win_rate': results.win_rate,
                'total_pnl': results.total_pnl,
                'max_drawdown': results.max_drawdown,
                'sharpe_ratio': results.sharpe_ratio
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
        filename = f"results/backtest_results_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Результаты сохранены в {filename}")
        
    else:
        print("❌ Торговые сигналы не найдены")

if __name__ == "__main__":
    run_full_backtest() 