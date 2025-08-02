"""
Скрипт для анализа данных по дням и создания отчетов
"""

import os
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List
import json

from data_loader import DataLoader
from strategy import TradingStrategy
from backtester import Backtester
from config import STRATEGY_CONFIG, BACKTEST_CONFIG

def analyze_daily_data():
    """Анализ данных по дням"""
    print("📊 Анализ данных по дням")
    print("="*50)
    
    # Инициализация компонентов
    data_loader = DataLoader()
    strategy = TradingStrategy(STRATEGY_CONFIG)
    backtester = Backtester(strategy, BACKTEST_CONFIG)
    
    # Загрузка всех данных
    all_candles = data_loader.load_all_data_from_folder("data")
    
    if not all_candles:
        print("❌ Нет данных для анализа")
        return
    
    # Группировка данных по дням
    daily_data = group_candles_by_day(all_candles)
    
    print(f"Найдено {len(daily_data)} дней с данными")
    
    # Анализ каждого дня
    daily_results = {}
    
    for date, candles in daily_data.items():
        print(f"\n📅 Анализ {date.strftime('%Y-%m-%d')} ({len(candles)} свечей)")
        
        # Запуск бектестинга для одного дня
        results = backtester.run_backtest(candles, data_loader)
        
        daily_results[date.strftime('%Y-%m-%d')] = {
            'total_trades': results.total_trades,
            'winning_trades': results.winning_trades,
            'losing_trades': results.losing_trades,
            'win_rate': results.win_rate,
            'total_pnl': results.total_pnl,
            'max_drawdown': results.max_drawdown,
            'sharpe_ratio': results.sharpe_ratio,
            'signals_count': len(strategy.signals)
        }
        
        # Вывод результатов дня
        if results.total_trades > 0:
            print(f"  Сделок: {results.total_trades}, P&L: {results.total_pnl:.2f}")
        else:
            print(f"  Сделок: 0")
    
    # Создание сводного отчета
    create_summary_report(daily_results, all_candles)

def group_candles_by_day(candles: List) -> Dict[datetime, List]:
    """Группировка свечей по дням"""
    daily_data = {}
    
    for candle in candles:
        # Округляем до дня
        day = datetime(candle.timestamp.year, candle.timestamp.month, candle.timestamp.day)
        
        if day not in daily_data:
            daily_data[day] = []
        
        daily_data[day].append(candle)
    
    return daily_data

def create_summary_report(daily_results: Dict, all_candles: List):
    """Создание сводного отчета"""
    print("\n" + "="*50)
    print("📈 СВОДНЫЙ ОТЧЕТ")
    print("="*50)
    
    # Статистика по дням
    total_trades = sum(day['total_trades'] for day in daily_results.values())
    total_pnl = sum(day['total_pnl'] for day in daily_results.values())
    total_signals = sum(day['signals_count'] for day in daily_results.values())
    
    profitable_days = sum(1 for day in daily_results.values() if day['total_pnl'] > 0)
    total_days = len(daily_results)
    
    print(f"Всего дней: {total_days}")
    print(f"Прибыльных дней: {profitable_days}")
    print(f"Процент прибыльных дней: {profitable_days/total_days*100:.1f}%")
    print(f"Всего сделок: {total_trades}")
    print(f"Всего сигналов: {total_signals}")
    print(f"Общий P&L: {total_pnl:.2f}")
    
    # Средние показатели
    if total_days > 0:
        avg_pnl_per_day = total_pnl / total_days
        avg_trades_per_day = total_trades / total_days
        avg_signals_per_day = total_signals / total_days
        
        print(f"Средний P&L в день: {avg_pnl_per_day:.2f}")
        print(f"Среднее сделок в день: {avg_trades_per_day:.1f}")
        print(f"Среднее сигналов в день: {avg_signals_per_day:.1f}")
    
    # Детали по дням
    print("\n📊 ДЕТАЛИ ПО ДНЯМ:")
    for date, results in sorted(daily_results.items()):
        if results['total_trades'] > 0:
            print(f"{date}: {results['total_trades']} сделок, P&L: {results['total_pnl']:.2f}")
        else:
            print(f"{date}: 0 сделок")
    
    # Сохранение отчета
    save_daily_report(daily_results, all_candles)

def save_daily_report(daily_results: Dict, all_candles: List):
    """Сохранение отчета по дням"""
    # Создаем папку results если её нет
    if not os.path.exists("results"):
        os.makedirs("results")
    
    # Подготавливаем данные для сохранения
    report_data = {
        'summary': {
            'total_days': len(daily_results),
            'total_trades': sum(day['total_trades'] for day in daily_results.values()),
            'total_pnl': sum(day['total_pnl'] for day in daily_results.values()),
            'total_signals': sum(day['signals_count'] for day in daily_results.values()),
            'profitable_days': sum(1 for day in daily_results.values() if day['total_pnl'] > 0),
            'data_period': {
                'start': all_candles[0].timestamp.isoformat(),
                'end': all_candles[-1].timestamp.isoformat(),
                'total_candles': len(all_candles)
            }
        },
        'daily_results': daily_results
    }
    
    # Сохраняем с временной меткой
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"results/daily_analysis_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Отчет сохранен в {filename}")

def create_data_info():
    """Создание информации о данных"""
    print("📋 Информация о данных")
    print("="*30)
    
    data_loader = DataLoader()
    all_candles = data_loader.load_all_data_from_folder("data")
    
    if not all_candles:
        print("Нет данных для анализа")
        return
    
    # Группировка по дням
    daily_data = group_candles_by_day(all_candles)
    
    print(f"Всего свечей: {len(all_candles)}")
    print(f"Период: {all_candles[0].timestamp} - {all_candles[-1].timestamp}")
    print(f"Количество дней: {len(daily_data)}")
    
    print("\n📅 Свечей по дням:")
    for date, candles in sorted(daily_data.items()):
        print(f"  {date.strftime('%Y-%m-%d')}: {len(candles)} свечей")
    
    # Статистика цен
    prices = [c.close for c in all_candles]
    print(f"\n💰 Статистика цен:")
    print(f"  Минимум: {min(prices):.2f}")
    print(f"  Максимум: {max(prices):.2f}")
    print(f"  Среднее: {sum(prices)/len(prices):.2f}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "info":
            create_data_info()
        elif command == "analyze":
            analyze_daily_data()
        else:
            print("Использование:")
            print("  python analyze_daily.py info    - информация о данных")
            print("  python analyze_daily.py analyze - анализ по дням")
    else:
        print("Выберите команду:")
        print("  info    - информация о данных")
        print("  analyze - анализ по дням") 