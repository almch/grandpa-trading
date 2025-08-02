"""
Основной файл для запуска бектестинга торговой стратегии
"""

import os
import sys
from datetime import datetime

from data_loader import DataLoader
from strategy import TradingStrategy
from backtester import Backtester
from config import STRATEGY_CONFIG, BACKTEST_CONFIG

def main():
    """Основная функция"""
    print("🚀 Запуск бектестинга торговой стратегии")
    print("="*50)
    
    # Инициализация компонентов
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    backtester = Backtester(strategy, BACKTEST_CONFIG)
    
    # Загрузка данных
    print("📊 Загрузка данных...")
    
    # Проверяем наличие папки с данными
    data_folder = "data"
    
    # Приоритет: сначала ищем данные ETH, потом другие
    eth_file = "data/ETH_combined_july_2025.csv"
    
    if os.path.exists(eth_file):
        print(f"Найден файл данных ETH: {eth_file}")
        candles = data_loader.load_from_csv(eth_file)
    elif os.path.exists(data_folder) and os.listdir(data_folder):
        print(f"Найдена папка с данными: {data_folder}")
        candles = data_loader.load_all_data_from_folder(data_folder)
    else:
        print(f"Папка {data_folder} пуста или не найдена!")
        print("Создаю пример данных для демонстрации...")
        candles = create_sample_data()
    
    if not candles:
        print("❌ Ошибка загрузки данных")
        return
    
    print(f"✅ Загружено {len(candles)} свечей")
    print(f"Период: {candles[0].timestamp} - {candles[-1].timestamp}")
    
    # Запуск бектестинга
    print("\n🔍 Анализ торговых сигналов...")
    results = backtester.run_backtest(candles, data_loader)
    
    # Вывод результатов
    backtester.print_results(results)
    
    # Дополнительная информация о сигналах
    print("\n📈 АНАЛИЗ СИГНАЛОВ:")
    signals = strategy.signals
    if signals:
        print(f"Найдено {len(signals)} торговых сигналов:")
        for i, signal in enumerate(signals[:10], 1):  # Показываем первые 10
            print(f"{i}. {signal.timestamp.strftime('%Y-%m-%d %H:%M')} - "
                  f"Вход: {signal.entry_price:.4f}, "
                  f"SL: {signal.stop_loss:.4f}, "
                  f"TP: {signal.take_profit:.4f}, "
                  f"Уверенность: {signal.confidence:.2f}")
    else:
        print("Торговые сигналы не найдены")
    
    # Сохранение результатов
    save_results(results, signals)

def create_sample_data():
    """Создание примерных данных для демонстрации"""
    import numpy as np
    from datetime import datetime, timedelta
    
    print("Создание примерных данных...")
    
    # Создаем папку data если её нет
    if not os.path.exists("data"):
        os.makedirs("data")
    
    # Создаем данные за несколько дней для демонстрации
    start_date = datetime(2024, 7, 28, 0, 0, 0)
    candles = []
    
    # Генерируем данные за 3 дня
    for day in range(3):
        current_date = start_date + timedelta(days=day)
        base_price = 50000.0 + day * 100  # Небольшой тренд
        
        # Генерируем 5-минутные свечи для каждого дня
        for i in range(288):  # 24 часа * 12 (5-минутные свечи)
            timestamp = current_date + timedelta(minutes=i*5)
            
            # Создаем реалистичные движения цены
            noise = np.random.normal(0, 50)
            trend = np.sin(i * 0.1) * 100
            price_change = noise + trend
            
            open_price = base_price + price_change
            high_price = open_price + abs(np.random.normal(0, 20))
            low_price = open_price - abs(np.random.normal(0, 20))
            close_price = open_price + np.random.normal(0, 10)
            volume = np.random.uniform(100, 1000)
            
            candle = {
                'timestamp': timestamp,
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': volume
            }
            
            candles.append(candle)
            base_price = close_price
    
    # Сохраняем в CSV для демонстрации
    import pandas as pd
    df = pd.DataFrame(candles)
    df.to_csv("data/sample_data_3days.csv", index=False)
    print("Создан файл: data/sample_data_3days.csv")
    
    # Конвертируем в объекты Candle
    from models import Candle
    return [Candle(**c) for c in candles]

def save_results(results, signals):
    """Сохранение результатов бектестинга"""
    import json
    
    # Создаем папку results если её нет
    if not os.path.exists("results"):
        os.makedirs("results")
    
    # Сохраняем результаты в JSON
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
        'signals': [
            {
                'timestamp': signal.timestamp.isoformat(),
                'entry_price': signal.entry_price,
                'stop_loss': signal.stop_loss,
                'take_profit': signal.take_profit,
                'confidence': signal.confidence,
                'timeframe': signal.timeframe
            }
            for signal in signals
        ],
        'positions': [
            {
                'id': pos.id,
                'entry_time': pos.entry_time.isoformat(),
                'entry_price': pos.entry_price,
                'exit_time': pos.exit_time.isoformat() if pos.exit_time else None,
                'exit_price': pos.exit_price,
                'pnl': pos.pnl,
                'status': pos.status.value
            }
            for pos in results.positions
        ]
    }
    
    # Сохраняем с временной меткой
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"results/backtest_results_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(results_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Результаты сохранены в {filename}")

if __name__ == "__main__":
    main() 