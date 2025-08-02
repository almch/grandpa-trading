#!/usr/bin/env python3
"""
Создание тестовых данных с бычьим паттерном
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def create_bullish_test_data():
    """Создание тестовых данных с бычьим паттерном"""
    
    # Создаем временные метки (5-минутные свечи за 1 день)
    start_date = datetime(2025, 7, 15, 0, 0, 0)
    timestamps = []
    
    for hour in range(24):
        for minute in range(0, 60, 5):
            timestamp = start_date + timedelta(hours=hour, minutes=minute)
            timestamps.append(timestamp)
    
    # Создаем цены с бычьим паттерном
    prices = []
    base_price = 3000.0
    
    for i, timestamp in enumerate(timestamps):
        # Создаем бычий паттерн
        if i < 30:  # Первый пик (точка 1)
            price = base_price + i * 2 + np.random.normal(0, 3)
        elif i < 60:  # Падение к дну (точка 2)
            price = base_price + 60 - (i - 30) * 3 + np.random.normal(0, 3)
        elif i < 90:  # Второй пик (точка 3) - выше первого
            price = base_price + 30 + (i - 60) * 3 + np.random.normal(0, 3)
        elif i < 120:  # Главная вершина (точка 4) - самая высокая
            price = base_price + 120 + (i - 90) * 2 + np.random.normal(0, 3)
        elif i < 150:  # Откат к точке входа (точка 5) - чуть ниже первого пика
            price = base_price + 60 - (i - 120) * 1.5 + np.random.normal(0, 3)
        else:  # Продолжение роста
            price = base_price + 30 + (i - 150) * 1 + np.random.normal(0, 2)
        
        # Создаем свечу
        open_price = price
        high_price = price + abs(np.random.normal(0, 8))
        low_price = price - abs(np.random.normal(0, 8))
        close_price = price + np.random.normal(0, 3)
        volume = np.random.uniform(800, 2500)
        
        prices.append({
            'timestamp': timestamp,
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': close_price,
            'volume': volume
        })
    
    # Создаем DataFrame
    df = pd.DataFrame(prices)
    
    # Сохраняем в CSV
    output_file = "data/test_bullish_pattern.csv"
    df.to_csv(output_file, index=False)
    
    print(f"✅ Создан файл с бычьим паттерном: {output_file}")
    print(f"📊 Количество свечей: {len(df)}")
    print(f"📈 Период: {df['timestamp'].min()} - {df['timestamp'].max()}")
    
    # Показываем ключевые точки паттерна
    print("\n🎯 Ключевые точки бычьего паттерна:")
    print(f"  Первый пик (~свеча 30): {df.iloc[30]['close']:.2f}")
    print(f"  Дно (~свеча 60): {df.iloc[60]['close']:.2f}")
    print(f"  Второй пик (~свеча 90): {df.iloc[90]['close']:.2f}")
    print(f"  Главная вершина (~свеча 120): {df.iloc[120]['close']:.2f}")
    print(f"  Точка входа (~свеча 150): {df.iloc[150]['close']:.2f}")
    print(f"  Конечная цена: {df.iloc[-1]['close']:.2f}")
    
    return output_file

if __name__ == "__main__":
    create_bullish_test_data() 