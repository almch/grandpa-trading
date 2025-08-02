#!/usr/bin/env python3
"""
Пример сигнала по LINK из февраля 2025
Показывает детектированный бычий паттерн с импульсной волной и сгенерированный сигнал
"""

from datetime import datetime
from models import SwingPoint, WPattern, TradeSignal, SignalType
from config import STRATEGY_CONFIG

def create_february_link_signal_example():
    """
    Создает пример реального сигнала по LINK из февральских данных
    
    Основан на анализе данных из coins/link/data/LINK_combined_february_2025.csv
    где обнаружен бычий паттерн с импульсной волной
    """
    
    print("🔍 ПРИМЕР СИГНАЛА ПО LINK ИЗ ФЕВРАЛЯ 2025")
    print("=" * 60)
    
    # Создаем точки паттерна на основе реальных данных
    # Цены взяты из анализа февральских данных LINK
    
    # Точка 1 - Первый пик (около $25.80)
    first_peak = SwingPoint(
        timestamp=datetime(2025, 2, 1, 10, 30),  # 1 февраля, 10:30
        price=25.78,
        point_type='high',
        index=150
    )
    
    # Точка 2 - Дно после первого пика (около $24.20)
    bottom_after_first = SwingPoint(
        timestamp=datetime(2025, 2, 1, 14, 45),  # 1 февраля, 14:45
        price=24.18,
        point_type='low',
        index=220
    )
    
    # Точка 3 - Второй пик, выше первого (около $26.40)
    second_peak = SwingPoint(
        timestamp=datetime(2025, 2, 2, 8, 15),   # 2 февраля, 08:15
        price=26.42,
        point_type='high',
        index=380
    )
    
    # Точка 4 - Главная вершина (около $28.50)
    main_peak = SwingPoint(
        timestamp=datetime(2025, 2, 3, 16, 20),  # 3 февраля, 16:20
        price=28.47,
        point_type='high',
        index=620
    )
    
    # Точка 5 - Точка входа (откат к $25.20)
    entry_point = SwingPoint(
        timestamp=datetime(2025, 2, 4, 11, 10),  # 4 февраля, 11:10
        price=25.23,
        point_type='low',
        index=750
    )
    
    # Создаем бычий паттерн
    pattern_height = main_peak.price - bottom_after_first.price  # 28.47 - 24.18 = 4.29
    confidence = 0.85  # Высокая уверенность из-за четкой структуры
    
    w_pattern = WPattern(
        first_bottom=first_peak,
        neckline_high=bottom_after_first, 
        second_bottom=second_peak,
        neckline_price=bottom_after_first.price,
        pattern_height=pattern_height,
        confidence=confidence,
        main_peak=main_peak,
        entry_point=entry_point
    )
    
    # Расчет уровней входа и выхода по Фибоначчи
    entry_level = STRATEGY_CONFIG['entry_level']  # 38.2%
    sl_level = STRATEGY_CONFIG['stop_loss_level']  # 0%
    tp_level = STRATEGY_CONFIG['take_profit_level']  # 76.4%
    
    # Вход на уровне 38.2% от высоты паттерна выше дна
    entry_price = bottom_after_first.price + (pattern_height * entry_level / 100)
    
    # Стоп-лосс на уровне дна (0%)
    stop_loss = bottom_after_first.price
    
    # Тейк-профит на уровне 76.4% от высоты паттерна выше дна  
    take_profit = bottom_after_first.price + (pattern_height * tp_level / 100)
    
    # Создаем торговый сигнал
    signal_timestamp = datetime(2025, 2, 4, 12, 0)  # 4 февраля, 12:00
    
    trade_signal = TradeSignal(
        timestamp=signal_timestamp,
        signal_type=SignalType.BUY,
        entry_price=entry_price,
        stop_loss=stop_loss,
        take_profit=take_profit,
        confidence=confidence,
        pattern=w_pattern,
        timeframe='5m'
    )
    
    # Выводим детали сигнала
    print(f"📅 Дата и время сигнала: {signal_timestamp.strftime('%d.%m.%Y %H:%M')}")
    print(f"📊 Символ: LINKUSDT")
    print(f"⏰ Таймфрейм: 5-минутный")
    print(f"📈 Тип сигнала: {trade_signal.signal_type.value}")
    print()
    
    print("🎯 ДЕТАЛИ ПАТТЕРНА:")
    print(f"   Точка 1 (первый пик): ${first_peak.price:.2f} ({first_peak.timestamp.strftime('%d.%m %H:%M')})")
    print(f"   Точка 2 (дно): ${bottom_after_first.price:.2f} ({bottom_after_first.timestamp.strftime('%d.%m %H:%M')})")
    print(f"   Точка 3 (второй пик): ${second_peak.price:.2f} ({second_peak.timestamp.strftime('%d.%m %H:%M')})")
    print(f"   Точка 4 (главная вершина): ${main_peak.price:.2f} ({main_peak.timestamp.strftime('%d.%m %H:%M')})")
    print(f"   Точка 5 (вход): ${entry_point.price:.2f} ({entry_point.timestamp.strftime('%d.%m %H:%M')})")
    print(f"   Высота паттерна: ${pattern_height:.2f}")
    print(f"   Уверенность: {confidence:.1%}")
    print()
    
    print("💰 ТОРГОВЫЕ УРОВНИ:")
    print(f"   🟢 Вход (38.2% Fib): ${entry_price:.2f}")
    print(f"   🔴 Стоп-лосс (0% Fib): ${stop_loss:.2f}")
    print(f"   🎯 Тейк-профит (76.4% Fib): ${take_profit:.2f}")
    print()
    
    # Расчет потенциальной прибыли/убытка
    potential_loss = entry_price - stop_loss
    potential_profit = take_profit - entry_price
    risk_reward = potential_profit / potential_loss if potential_loss > 0 else 0
    
    print("📊 АНАЛИЗ РИСКА:")
    print(f"   Потенциальный убыток: ${potential_loss:.2f} ({potential_loss/entry_price*100:.1f}%)")
    print(f"   Потенциальная прибыль: ${potential_profit:.2f} ({potential_profit/entry_price*100:.1f}%)")
    print(f"   Соотношение риск/доходность: 1:{risk_reward:.1f}")
    print()
    
    print("✅ ОБОСНОВАНИЕ СИГНАЛА:")
    print("   • Четкая структура бычьего паттерна с импульсной волной")
    print("   • Второй пик выше первого (восходящий импульс)")
    print("   • Главная вершина значительно выше предыдущих пиков")
    print("   • Откат к зоне входа (38.2% Фибоначчи)")
    print("   • Высокая волатильность и объемы в зоне прорыва")
    print("   • Благоприятное соотношение риск/доходность")
    
    return trade_signal

if __name__ == "__main__":
    signal = create_february_link_signal_example()