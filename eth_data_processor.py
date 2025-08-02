"""
Модуль для обработки данных ETH с правильным преобразованием timestamp
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import glob

def convert_binance_timestamp(timestamp_micros):
    """Конвертация timestamp из микросекунд в datetime"""
    return datetime.fromtimestamp(timestamp_micros / 1_000_000)

def process_eth_data():
    """Обработка данных ETH и конвертация в нужный формат"""
    print("🔄 Обработка данных ETH...")
    
    # Создаем папку для обработанных данных
    processed_folder = "data/processed"
    if not os.path.exists(processed_folder):
        os.makedirs(processed_folder)
    
    # Ищем все файлы ETH
    eth_files = glob.glob("data/ETHUSDT-5m-2025-07-*.csv")
    
    if not eth_files:
        print("❌ Файлы ETH не найдены")
        return
    
    print(f"Найдено {len(eth_files)} файлов ETH")
    
    # Обрабатываем каждый файл
    for file_path in sorted(eth_files):
        filename = os.path.basename(file_path)
        print(f"Обработка: {filename}")
        
        try:
            # Читаем данные Binance формата
            # Колонки: timestamp, open, high, low, close, volume, close_time, quote_volume, trades, taker_buy_base, taker_buy_quote, ignore
            df = pd.read_csv(file_path, header=None, names=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_volume', 'trades', 'taker_buy_base', 
                'taker_buy_quote', 'ignore'
            ])
            
            # Конвертируем timestamp
            df['timestamp'] = df['timestamp'].apply(convert_binance_timestamp)
            
            # Оставляем только нужные колонки
            df_clean = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
            # Извлекаем дату из timestamp для создания имени файла
            first_date = df_clean['timestamp'].iloc[0]
            output_filename = f"processed_{first_date.strftime('%Y-%m-%d')}.csv"
            output_path = os.path.join(processed_folder, output_filename)
            
            # Сохраняем обработанные данные
            df_clean.to_csv(output_path, index=False)
            
            print(f"  ✅ Создан: {output_filename} ({len(df_clean)} свечей)")
            print(f"     Период: {df_clean['timestamp'].iloc[0]} - {df_clean['timestamp'].iloc[-1]}")
            print(f"     Цена: {df_clean['open'].iloc[0]:.2f} -> {df_clean['close'].iloc[-1]:.2f}")
            
        except Exception as e:
            print(f"  ❌ Ошибка обработки {filename}: {e}")
    
    print(f"\n✅ Обработка завершена. Файлы сохранены в {processed_folder}")

def create_combined_eth_data():
    """Создание объединенного файла с данными ETH за весь месяц"""
    print("📊 Создание объединенного файла ETH...")
    
    processed_folder = "data/processed"
    if not os.path.exists(processed_folder):
        print("❌ Папка с обработанными данными не найдена")
        return
    
    # Ищем все обработанные файлы
    processed_files = glob.glob(f"{processed_folder}/processed_*.csv")
    
    if not processed_files:
        print("❌ Обработанные файлы не найдены")
        return
    
    # Объединяем все данные
    all_data = []
    
    for file_path in sorted(processed_files):
        df = pd.read_csv(file_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        all_data.append(df)
    
    # Объединяем все данные
    combined_df = pd.concat(all_data, ignore_index=True)
    combined_df = combined_df.sort_values('timestamp')
    
    # Удаляем дубликаты
    combined_df = combined_df.drop_duplicates(subset=['timestamp'])
    
    # Сохраняем объединенный файл
    output_path = "data/ETH_combined_july_2025.csv"
    combined_df.to_csv(output_path, index=False)
    
    print(f"✅ Создан объединенный файл: {output_path}")
    print(f"   Всего свечей: {len(combined_df)}")
    print(f"   Период: {combined_df['timestamp'].iloc[0]} - {combined_df['timestamp'].iloc[-1]}")
    print(f"   Цена: {combined_df['open'].iloc[0]:.2f} -> {combined_df['close'].iloc[-1]:.2f}")

def analyze_eth_data():
    """Анализ данных ETH"""
    print("📈 Анализ данных ETH...")
    
    # Проверяем объединенный файл
    combined_file = "data/ETH_combined_july_2025.csv"
    
    if not os.path.exists(combined_file):
        print("❌ Объединенный файл не найден")
        return
    
    df = pd.read_csv(combined_file)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    print(f"📊 Статистика ETH:")
    print(f"   Всего свечей: {len(df)}")
    print(f"   Период: {df['timestamp'].iloc[0]} - {df['timestamp'].iloc[-1]}")
    print(f"   Цена: {df['open'].iloc[0]:.2f} -> {df['close'].iloc[-1]:.2f}")
    print(f"   Минимум: {df['low'].min():.2f}")
    print(f"   Максимум: {df['high'].max():.2f}")
    print(f"   Среднее: {df['close'].mean():.2f}")
    
    # Группировка по дням
    df['date'] = df['timestamp'].dt.date
    daily_stats = df.groupby('date').agg({
        'open': 'first',
        'close': 'last',
        'high': 'max',
        'low': 'min',
        'volume': 'sum'
    }).reset_index()
    
    print(f"\n📅 Статистика по дням:")
    for _, row in daily_stats.iterrows():
        print(f"   {row['date']}: {row['open']:.2f} -> {row['close']:.2f}, "
              f"Объем: {row['volume']:.0f}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "process":
            process_eth_data()
        elif command == "combine":
            create_combined_eth_data()
        elif command == "analyze":
            analyze_eth_data()
        else:
            print("Использование:")
            print("  python eth_data_processor.py process - обработка файлов")
            print("  python eth_data_processor.py combine - объединение данных")
            print("  python eth_data_processor.py analyze - анализ данных")
    else:
        print("Выберите команду:")
        print("  process - обработка файлов")
        print("  combine - объединение данных")
        print("  analyze - анализ данных") 