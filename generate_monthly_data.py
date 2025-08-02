"""
Скрипт для генерации данных за весь месяц июль 2024
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_monthly_data():
    """Генерация данных за весь месяц июль 2024"""
    print("📊 Генерация данных за июль 2024")
    print("="*40)
    
    # Создаем папку data если её нет
    if not os.path.exists("data"):
        os.makedirs("data")
    
    # Параметры генерации
    start_date = datetime(2024, 7, 1, 0, 0, 0)
    base_price = 50000.0  # Начальная цена BTC
    
    # Генерируем данные за каждый день месяца
    for day in range(31):  # Июль имеет 31 день
        current_date = start_date + timedelta(days=day)
        
        # Создаем файл для каждого дня
        filename = f"data/{current_date.strftime('%Y-%m-%d')}.csv"
        
        print(f"Создание данных для {current_date.strftime('%Y-%m-%d')}...")
        
        # Генерируем 5-минутные свечи для дня
        candles = []
        
        # Добавляем тренд и волатильность
        daily_trend = np.sin(day * 0.2) * 200  # Недельный цикл
        volatility = 50 + np.random.uniform(0, 30)  # Случайная волатильность
        
        for i in range(288):  # 24 часа * 12 (5-минутные свечи)
            timestamp = current_date + timedelta(minutes=i*5)
            
            # Создаем более реалистичные движения цены
            # Добавляем внутридневные паттерны
            intraday_pattern = np.sin(i * 0.05) * 100  # Внутридневные колебания
            
            # Случайные движения
            noise = np.random.normal(0, volatility)
            
            # Тренд дня
            trend_component = daily_trend * (i / 288)  # Постепенное развитие тренда
            
            # Общее изменение цены
            price_change = noise + intraday_pattern + trend_component
            
            # Обновляем базовую цену
            open_price = base_price + price_change
            
            # Генерируем high, low, close
            high_price = open_price + abs(np.random.normal(0, 20))
            low_price = open_price - abs(np.random.normal(0, 20))
            close_price = open_price + np.random.normal(0, 10)
            
            # Объем с учетом времени дня
            base_volume = 1000
            time_factor = 1.0
            
            # Больше объема в активные часы
            hour = timestamp.hour
            if 8 <= hour <= 16:  # Торговые часы
                time_factor = 1.5
            elif 0 <= hour <= 4:  # Ночные часы
                time_factor = 0.5
            
            volume = np.random.uniform(800, 1200) * time_factor
            
            candle = {
                'timestamp': timestamp,
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': volume
            }
            
            candles.append(candle)
            base_price = close_price  # Следующая свеча начинается с закрытия предыдущей
        
        # Сохраняем в CSV
        df = pd.DataFrame(candles)
        df.to_csv(filename, index=False)
        
        print(f"  Создан файл: {filename} ({len(candles)} свечей)")
        print(f"  Цена: {candles[0]['open']:.2f} -> {candles[-1]['close']:.2f}")
    
    print(f"\n✅ Создано 31 файл с данными за июль 2024")
    print(f"📁 Все файлы сохранены в папку data/")

def create_realistic_patterns():
    """Создание более реалистичных паттернов"""
    print("\n🎯 Создание реалистичных рыночных паттернов...")
    
    # Создаем папку data если её нет
    if not os.path.exists("data"):
        os.makedirs("data")
    
    # Более сложная генерация с реалистичными паттернами
    start_date = datetime(2024, 7, 1, 0, 0, 0)
    base_price = 50000.0
    
    # Определяем основные тренды месяца
    monthly_trends = [
        (1, 7, 1),    # Неделя 1: восходящий тренд
        (8, 14, -1),  # Неделя 2: нисходящий тренд
        (15, 21, 1),  # Неделя 3: восходящий тренд
        (22, 28, -1), # Неделя 4: нисходящий тренд
        (29, 31, 1),  # Конец месяца: восходящий тренд
    ]
    
    for day in range(31):
        current_date = start_date + timedelta(days=day)
        filename = f"data/{current_date.strftime('%Y-%m-%d')}.csv"
        
        # Определяем тренд дня
        day_trend = 0
        for start_day, end_day, trend in monthly_trends:
            if start_day <= day + 1 <= end_day:
                day_trend = trend
                break
        
        print(f"День {day + 1}: тренд = {day_trend}")
        
        candles = []
        daily_volatility = 30 + np.random.uniform(0, 40)
        
        for i in range(288):
            timestamp = current_date + timedelta(minutes=i*5)
            
            # Базовое движение
            base_movement = day_trend * 2  # Направленный тренд
            
            # Внутридневные паттерны
            intraday_cycle = np.sin(i * 0.1) * 50
            
            # Случайные колебания
            noise = np.random.normal(0, daily_volatility)
            
            # Накопление тренда в течение дня
            trend_accumulation = base_movement * (i / 288)
            
            # Общее изменение
            price_change = noise + intraday_cycle + trend_accumulation
            
            open_price = base_price + price_change
            high_price = open_price + abs(np.random.normal(0, 25))
            low_price = open_price - abs(np.random.normal(0, 25))
            close_price = open_price + np.random.normal(0, 15)
            
            # Объем с учетом активности
            hour = timestamp.hour
            volume_base = 1000
            
            if 9 <= hour <= 17:  # Активные часы
                volume_base = 1500
            elif 0 <= hour <= 6:  # Ночные часы
                volume_base = 600
            
            volume = np.random.uniform(volume_base * 0.8, volume_base * 1.2)
            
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
        
        # Сохраняем файл
        df = pd.DataFrame(candles)
        df.to_csv(filename, index=False)
        
        print(f"  {filename}: {candles[0]['open']:.2f} -> {candles[-1]['close']:.2f}")
    
    print(f"\n✅ Создано 31 файл с реалистичными паттернами")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "realistic":
        create_realistic_patterns()
    else:
        generate_monthly_data()
    
    print("\n📋 Следующие шаги:")
    print("1. Проверьте данные: python3 analyze_daily.py info")
    print("2. Запустите бектестинг: python3 main.py")
    print("3. Анализ по дням: python3 analyze_daily.py analyze") 