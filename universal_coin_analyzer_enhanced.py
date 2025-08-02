#!/usr/bin/env python3
"""
Улучшенный универсальный анализатор монет
С дополнительными фильтрами для повышения winrate и RR
"""

import pandas as pd
import os
import glob
import sys
import numpy as np

def detect_data_format(file_path):
    """Автоматически определяет формат данных"""
    try:
        # Пробуем прочитать первые строки
        df_sample = pd.read_csv(file_path, nrows=5)
        
        # Проверяем наличие заголовков
        has_headers = True
        try:
            # Пробуем найти стандартные колонки
            required_cols = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
            if all(col in df_sample.columns for col in required_cols):
                return {
                    'has_headers': True,
                    'timestamp_unit': None,
                    'needs_conversion': False
                }
        except:
            pass
        
        # Если не нашли заголовки, читаем без них
        df_sample = pd.read_csv(file_path, header=None, nrows=5)
        
        # Определяем формат timestamp
        timestamp_unit = None
        if len(df_sample.columns) >= 6:  # Стандартный формат Binance API
            try:
                # Пробуем разные единицы времени
                test_value = df_sample.iloc[0, 0]
                if isinstance(test_value, str):
                    test_value = float(test_value)
                
                # Проверяем размер timestamp
                if test_value > 1e15:  # Наносекунды
                    timestamp_unit = 'ns'
                elif test_value > 1e12:  # Микросекунды
                    timestamp_unit = 'us'
                elif test_value > 1e9:   # Миллисекунды
                    timestamp_unit = 'ms'
                else:  # Секунды
                    timestamp_unit = 's'
            except:
                timestamp_unit = 'ns'  # По умолчанию
        
        return {
            'has_headers': False,
            'timestamp_unit': timestamp_unit,
            'needs_conversion': True
        }
        
    except Exception as e:
        print(f"❌ Ошибка определения формата: {e}")
        return None

def convert_data_to_standard_format(file_path, format_info):
    """Конвертирует данные в стандартный формат"""
    try:
        if format_info['has_headers']:
            df = pd.read_csv(file_path)
        else:
            df = pd.read_csv(file_path, header=None)
            
            # Переименовываем колонки для формата Binance API
            if len(df.columns) >= 12:
                df.columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume',
                             'close_time', 'quote_volume', 'trades', 'taker_buy_base',
                             'taker_buy_quote', 'ignore']
            elif len(df.columns) >= 6:
                df.columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
            
            # Оставляем только нужные колонки
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
                    # Конвертируем timestamp
        if format_info['timestamp_unit']:
            df['timestamp'] = pd.to_datetime(df['timestamp'].astype(float), 
                                           unit=format_info['timestamp_unit'])
        else:
            # Пробуем конвертировать как datetime
            try:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            except:
                pass
        
        return df
        
    except Exception as e:
        print(f"❌ Ошибка конвертации данных: {e}")
        return None

def load_coin_data(coin_name, data_file=None):
    """Загружает данные для монеты с автоматическим определением формата"""
    
    # Определяем путь к данным
    if data_file:
        file_path = f"coins/{coin_name}/data/{data_file}"
    else:
        # Ищем файлы в папке данных
        data_dir = f"coins/{coin_name}/data"
        if not os.path.exists(data_dir):
            print(f"❌ Папка {data_dir} не найдена!")
            return None
        
        csv_files = glob.glob(f"{data_dir}/*.csv")
        if not csv_files:
            print(f"❌ CSV файлы не найдены в {data_dir}")
            return None
        
        # Берем первый найденный файл
        file_path = csv_files[0]
        print(f"📁 Автоматически выбран файл: {os.path.basename(file_path)}")
    
    if not os.path.exists(file_path):
        print(f"❌ Файл {file_path} не найден!")
        return None
    
    # Анализируем формат данных
    print("🔍 Анализируем формат данных...")
    format_info = detect_data_format(file_path)
    if format_info is None:
        return None
    
    print("📊 Обнаружен формат:")
    print(f"  Заголовки: {'Да' if format_info['has_headers'] else 'Нет'}")
    print(f"  Timestamp формат: {format_info['timestamp_unit']}")
    print(f"  Нужна конвертация: {'Да' if format_info['needs_conversion'] else 'Нет'}")
    
    # Конвертируем данные
    df = convert_data_to_standard_format(file_path, format_info)
    if df is None:
        return None
    
    print(f"✅ Загружено {len(df)} свечей из {file_path}")
    print(f"📅 Период: {df['timestamp'].min()} - {df['timestamp'].max()}")
    
    return df

def calculate_volatility(df, start_idx, end_idx):
    """Рассчитывает волатильность для диапазона свечей"""
    if end_idx >= len(df):
        end_idx = len(df) - 1
    
    prices = df['close'][start_idx:end_idx+1]
    returns = prices.pct_change().dropna()
    return returns.std()

def calculate_enhanced_confidence(df, idx1, idx2, idx3, idx4, price1, price2, price3, price4):
    """Рассчитывает улучшенную уверенность в паттерне"""
    confidence = 0.0
    
    # Структурная правильность (25%)
    if price3 > price1 and price4 > price3:
        confidence += 0.25
    
    # Качество отката к P1 (20%)
    retracement_quality = abs(price3 - price1) / price1
    if retracement_quality <= 0.001:  # ±0.1%
        confidence += 0.20
    
    # Сила тренда (25%) - увеличенное требование
    trend_strength = (price4 - price2) / price2
    if trend_strength > 0.02:  # >2% (было 1%)
        confidence += 0.25
    
    # Объем (20%) - более строгое требование
    avg_volume = df['volume'][idx1:idx4+1].mean()
    if avg_volume > df['volume'].mean() * 1.3:  # На 30% выше среднего (было 1.0)
        confidence += 0.20
    
    # Волатильность (10%) - новая метрика
    volatility = calculate_volatility(df, idx1, idx4)
    if 0.01 < volatility < 0.06:  # Оптимальная волатильность
        confidence += 0.10
    
    return confidence

def analyze_enhanced_bullish_pattern(df, entry_zone_start=0.37, entry_zone_end=0.40, 
                                   tp_level=0.764, sl_offset=0.005, confidence_threshold=0.8):
    """
    Анализирует bullish impulse wave паттерн с улучшенными фильтрами
    
    Args:
        df (pd.DataFrame): Данные свечей
        entry_zone_start (float): Начало зоны входа (0.37 = 37%)
        entry_zone_end (float): Конец зоны входа (0.40 = 40%)
        tp_level (float): Уровень take profit (0.764 = 76.4%)
        sl_offset (float): Смещение stop loss от P2 (0.005 = -0.5% от P2)
        confidence_threshold (float): Минимальный уровень уверенности (0.8 = 80%)
    
    Returns:
        list: Список сигналов
    """
    signals = []
    n = len(df)
    window = 5
    
    print(f"🔍 Поиск паттернов с улучшенными фильтрами:")
    print(f"  Зона входа: {entry_zone_start*100:.0f}%-{entry_zone_end*100:.0f}%")
    print(f"  Take Profit: {tp_level*100:.1f}%")
    print(f"  Stop Loss: -{sl_offset*100:.0f}% от P2")
    print(f"  Уверенность: {confidence_threshold*100:.0f}%")
    print(f"  Минимальная сила тренда: 2%")
    print(f"  Минимальный объем: +30% от среднего")
    
    for idx1 in range(window, n-window):
        # Точка 1 - локальный максимум
        if df['high'][idx1] != max(df['high'][idx1-window:idx1+window+1]):
            continue
        price1 = df['high'][idx1]
        
        # Точка 2 - локальный минимум после точки 1
        idx2 = None
        for j in range(idx1+1, min(idx1+50, n-window)):
            if df['low'][j] == min(df['low'][j-window:j+window+1]):
                idx2 = j
                price2 = df['low'][idx2]
                break
        if idx2 is None:
            continue
        
        # Точка 3 - возвращение к уровню точки 1 (±0.1%)
        idx3 = None
        tolerance = price1 * 0.001  # ±0.1%
        for k in range(idx2+1, min(idx2+50, n-window)):
            if abs(df['high'][k] - price1) <= tolerance:
                idx3 = k
                price3 = df['high'][idx3]
                break
        if idx3 is None:
            continue
        
        # Точка 4 - новый максимум после точки 3
        idx4 = None
        for m in range(idx3+1, min(idx3+50, n-window)):
            if df['high'][m] == max(df['high'][m-window:m+window+1]) and df['high'][m] > price1:
                idx4 = m
                price4 = df['high'][idx4]
                break
        if idx4 is None:
            continue
        
        # Проверяем временные ограничения (3 часа после P4)
        time_limit = 3 * 12  # 3 часа = 12 свечей по 5 минут
        if idx4 + time_limit >= n:
            continue
        
        # Улучшенные фильтры
        # 1. Фильтр по силе тренда
        trend_strength = (price4 - price2) / price2
        if trend_strength < 0.02:  # Минимум 2% движения
            continue
        
        # 2. Фильтр по импульсу
        impulse_strength = (price4 - price3) / price3
        if impulse_strength < 0.01:  # Минимум 1% импульса
            continue
        
        # Зона входа (от SL до P4)
        stop_loss = price2 * (1 - sl_offset)  # -0.5% от P2 (ниже P2)
        take_profit = price2 + tp_level * (price4 - price2)  # 76.4% от P2 до P4
        
        # Зона входа теперь от SL до P4
        zone_low = stop_loss + entry_zone_start * (price4 - stop_loss)
        zone_high = stop_loss + entry_zone_end * (price4 - stop_loss)
        
        # Поиск точки входа
        entry_idx = None
        for t in range(idx4+1, min(idx4+37, n)):  # 37 свечей = ~3 часа
            if df['low'][t] <= zone_high and df['high'][t] >= zone_low:
                entry_idx = t
                entry_price = min(max(df['open'][t], zone_low), zone_high)
                break
        if entry_idx is None:
            continue
        
        # 3. Фильтр по объему в точке входа
        entry_volume = df['volume'][entry_idx]
        avg_volume = df['volume'].rolling(20).mean()[entry_idx]
        if entry_volume < avg_volume * 1.3:  # Объем выше среднего на 30%
            continue
        
        # 4. Фильтр по времени (избегать низкой ликвидности)
        entry_timestamp = df['timestamp'][entry_idx]
        if isinstance(entry_timestamp, str):
            try:
                entry_timestamp = pd.to_datetime(entry_timestamp)
            except:
                pass
        
        if hasattr(entry_timestamp, 'hour'):
            entry_hour = entry_timestamp.hour
            if entry_hour in [0, 1, 2, 22, 23]:  # Низкая ликвидность
                continue
        
        # 5. Фильтр по свечам (только бычьи свечи)
        entry_candle = df.iloc[entry_idx]
        if entry_candle['close'] < entry_candle['open']:  # Медвежья свеча
            continue
        
        # Расчет улучшенной уверенности паттерна
        confidence = calculate_enhanced_confidence(df, idx1, idx2, idx3, idx4, price1, price2, price3, price4)
        
        # Проверяем условия входа
        current_price = df['close'][entry_idx]
        entry_ratio = (entry_price - stop_loss) / (price4 - stop_loss)  # От SL до P4
        
        if (entry_zone_start <= entry_ratio <= entry_zone_end and
            current_price > stop_loss and
            confidence >= confidence_threshold and
            abs(current_price - entry_price) / entry_price <= 0.15):
            
            # Risk/Reward
            risk = entry_price - stop_loss
            reward = take_profit - entry_price
            rr = reward / risk if risk > 0 else None
            
            signals.append({
                'entry_idx': entry_idx,
                'entry_price': entry_price,
                'stop_loss': stop_loss,
                'take_profit': take_profit,
                'entry_time': df['timestamp'][entry_idx],
                'idx1': idx1, 'idx2': idx2, 'idx3': idx3, 'idx4': idx4,
                'rr': rr,
                'confidence': confidence,
                'trend_strength': trend_strength,
                'impulse_strength': impulse_strength,
                'volume_ratio': entry_volume / avg_volume
            })
    
    return signals

def backtest_signals(df, signals):
    """Бэктестирует сигналы"""
    win = 0
    loss = 0
    open_trades = 0
    rr_list = []
    
    for sig in signals:
        entry_idx = sig['entry_idx']
        entry_price = sig['entry_price']
        stop_loss = sig['stop_loss']
        take_profit = sig['take_profit']
        rr = sig['rr']
        triggered = False
        
        for cidx in range(entry_idx+1, min(entry_idx+100, len(df))):
            row = df.iloc[cidx]
            if row['low'] <= stop_loss:
                loss += 1
                rr_list.append(rr)
                triggered = True
                break
            if row['high'] >= take_profit:
                win += 1
                rr_list.append(rr)
                triggered = True
                break
        
        if not triggered:
            open_trades += 1
    
    return win, loss, open_trades, rr_list

def analyze_coin(coin_name, data_file=None, entry_zone_start=0.37, entry_zone_end=0.40):
    """
    Основная функция анализа монеты с улучшенными фильтрами
    """
    print(f"🚀 АНАЛИЗ МОНЕТЫ: {coin_name.upper()} (УЛУЧШЕННАЯ ВЕРСИЯ)")
    print("=" * 60)
    
    # Загружаем данные
    df = load_coin_data(coin_name, data_file)
    if df is None:
        return
    
    # Анализируем паттерны с улучшенными фильтрами
    signals = analyze_enhanced_bullish_pattern(df, entry_zone_start, entry_zone_end)
    
    if not signals:
        print("❌ Сигналы не найдены!")
        return
    
    print(f"✅ Найдено {len(signals)} сигналов (с улучшенными фильтрами)")
    
    # Бэктестируем сигналы
    win, loss, open_trades, rr_list = backtest_signals(df, signals)
    
    # Вычисляем статистику
    total_trades = win + loss
    winrate = (win / total_trades * 100) if total_trades > 0 else 0
    avg_rr = sum(rr_list) / len(rr_list) if rr_list else 0
    
    # Дополнительная статистика
    avg_confidence = sum(sig['confidence'] for sig in signals) / len(signals)
    avg_trend_strength = sum(sig['trend_strength'] for sig in signals) / len(signals)
    avg_volume_ratio = sum(sig['volume_ratio'] for sig in signals) / len(signals)
    
    # Выводим результаты
    print(f"\n📊 РЕЗУЛЬТАТЫ АНАЛИЗА {coin_name.upper()}:")
    print(f"  Всего сигналов: {len(signals)}")
    print(f"  Отыгранных сделок: {total_trades}")
    print(f"  Прибыльных (TP): {win}")
    print(f"  Убыточных (SL): {loss}")
    print(f"  Открытых: {open_trades}")
    print(f"  Winrate: {winrate:.2f}%")
    print(f"  Средний риск-ревард (RR): {avg_rr:.2f}")
    print(f"  Средняя уверенность: {avg_confidence:.2f}")
    print(f"  Средняя сила тренда: {avg_trend_strength:.2%}")
    print(f"  Средний объем: {avg_volume_ratio:.1f}x от среднего")
    
    # Анализ распределения RR
    if rr_list:
        rr_list.sort()
        print(f"\n📈 РАСПРЕДЕЛЕНИЕ РИСК-РЕВАРД:")
        print(f"  Минимальный RR: {min(rr_list):.2f}")
        print(f"  Максимальный RR: {max(rr_list):.2f}")
        print(f"  Медианный RR: {rr_list[len(rr_list)//2]:.2f}")
    
    # Примеры сделок
    print(f"\n📋 ПРИМЕРЫ СДЕЛОК:")
    for i in range(min(3, len(signals))):
        sig = signals[i]
        print(f"\n  Сделка #{i+1}:")
        print(f"    Время входа: {sig['entry_time']}")
        print(f"    Точка входа: {sig['entry_price']:.2f}")
        print(f"    Stop Loss: {sig['stop_loss']:.2f}")
        print(f"    Take Profit: {sig['take_profit']:.2f}")
        print(f"    Риск-ревард: {sig['rr']:.2f}")
        print(f"    Уверенность: {sig['confidence']:.2f}")
        print(f"    Сила тренда: {sig['trend_strength']:.2%}")
        print(f"    Объем: {sig['volume_ratio']:.1f}x")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 universal_coin_analyzer_enhanced.py <coin_name> [data_file]")
        sys.exit(1)
    
    coin_name = sys.argv[1].lower()
    data_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    analyze_coin(coin_name, data_file) 