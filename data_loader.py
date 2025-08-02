"""
Модуль для загрузки и обработки данных свечей
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json
import os
import glob

from models import Candle
from config import STRATEGY_CONFIG

class DataLoader:
    """Класс для загрузки и обработки данных свечей"""
    
    def __init__(self):
        self.candles: List[Candle] = []
        
    def load_from_csv(self, file_path: str) -> List[Candle]:
        """Загрузка данных из CSV файла"""
        try:
            df = pd.read_csv(file_path)
            
            # Предполагаем стандартные колонки Binance
            required_columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
            
            # Проверяем наличие необходимых колонок
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise ValueError(f"Отсутствуют колонки: {missing_columns}")
            
            # Конвертируем данные в объекты Candle
            candles = []
            for _, row in df.iterrows():
                candle = Candle(
                    timestamp=row['timestamp'],
                    open=float(row['open']),
                    high=float(row['high']),
                    low=float(row['low']),
                    close=float(row['close']),
                    volume=float(row['volume'])
                )
                candles.append(candle)
            
            # Сортируем по времени
            candles.sort(key=lambda x: x.timestamp)
            
            print(f"Загружено {len(candles)} свечей из {file_path}")
            return candles
            
        except Exception as e:
            print(f"Ошибка загрузки данных из {file_path}: {e}")
            return []
    
    def load_all_data_from_folder(self, folder_path: str = "data") -> List[Candle]:
        """Загрузка всех CSV файлов из папки"""
        if not os.path.exists(folder_path):
            print(f"Папка {folder_path} не найдена")
            return []
        
        # Ищем все CSV файлы в папке
        csv_files = glob.glob(os.path.join(folder_path, "*.csv"))
        
        if not csv_files:
            print(f"CSV файлы не найдены в папке {folder_path}")
            return []
        
        all_candles = []
        
        for file_path in sorted(csv_files):
            print(f"Загрузка файла: {os.path.basename(file_path)}")
            candles = self.load_from_csv(file_path)
            all_candles.extend(candles)
        
        # Удаляем дубликаты и сортируем по времени
        unique_candles = self._remove_duplicates(all_candles)
        unique_candles.sort(key=lambda x: x.timestamp)
        
        self.candles = unique_candles
        print(f"Всего загружено {len(unique_candles)} уникальных свечей")
        print(f"Период: {unique_candles[0].timestamp} - {unique_candles[-1].timestamp}")
        
        return unique_candles
    
    def _remove_duplicates(self, candles: List[Candle]) -> List[Candle]:
        """Удаление дублирующихся свечей"""
        seen_timestamps = set()
        unique_candles = []
        
        for candle in candles:
            if candle.timestamp not in seen_timestamps:
                seen_timestamps.add(candle.timestamp)
                unique_candles.append(candle)
        
        return unique_candles
    
    def load_from_binance_api(self, symbol: str, interval: str, 
                             start_time: str, end_time: str) -> List[Candle]:
        """Загрузка данных через Binance API"""
        try:
            from binance.client import Client
            
            # Инициализация клиента (без API ключей для публичных данных)
            client = Client("", "")
            
            # Получение исторических данных
            klines = client.get_historical_klines(
                symbol, interval, start_time, end_time
            )
            
            candles = []
            for kline in klines:
                candle = Candle(
                    timestamp=datetime.fromtimestamp(kline[0] / 1000),
                    open=float(kline[1]),
                    high=float(kline[2]),
                    low=float(kline[3]),
                    close=float(kline[4]),
                    volume=float(kline[5])
                )
                candles.append(candle)
            
            self.candles = candles
            print(f"Загружено {len(candles)} свечей с Binance")
            return candles
            
        except Exception as e:
            print(f"Ошибка загрузки с Binance: {e}")
            return []
    
    def resample_timeframe(self, candles: List[Candle], 
                          target_interval: str) -> List[Candle]:
        """Изменение таймфрейма данных"""
        if not candles:
            return []
        
        # Конвертируем в DataFrame
        df = pd.DataFrame([
            {
                'timestamp': c.timestamp,
                'open': c.open,
                'high': c.high,
                'low': c.low,
                'close': c.close,
                'volume': c.volume
            }
            for c in candles
        ])
        
        df.set_index('timestamp', inplace=True)
        
        # Ресемплинг
        resampled = df.resample(target_interval).agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).dropna()
        
        # Конвертируем обратно в объекты Candle
        resampled_candles = []
        for timestamp, row in resampled.iterrows():
            candle = Candle(
                timestamp=timestamp,
                open=row['open'],
                high=row['high'],
                low=row['low'],
                close=row['close'],
                volume=row['volume']
            )
            resampled_candles.append(candle)
        
        return resampled_candles
    
    def get_timeframe_data(self, timeframe: str) -> List[Candle]:
        """Получение данных для конкретного таймфрейма"""
        if not self.candles:
            return []
        
        # Определяем интервал ресемплинга
        interval_map = {
            '1m': '1min',
            '5m': '5min',
            '15m': '15min',
            '1h': '1h',
            '4h': '4h',
            '1d': '1D'
        }
        
        target_interval = interval_map.get(timeframe, '5min')
        
        # Если запрашиваем 5m и у нас уже 5-минутные данные, возвращаем как есть
        if timeframe == '5m':
            return self.candles
        
        # Ресемплим данные
        resampled_candles = self.resample_timeframe(self.candles, target_interval)
        
        print(f"  Ресемплинг {timeframe}: {len(self.candles)} -> {len(resampled_candles)} свечей")
        
        return resampled_candles
    
    def calculate_indicators(self, candles: List[Candle]) -> Dict:
        """Расчет технических индикаторов"""
        if not candles:
            return {}
        
        df = pd.DataFrame([
            {
                'timestamp': c.timestamp,
                'open': c.open,
                'high': c.high,
                'low': c.low,
                'close': c.close,
                'volume': c.volume
            }
            for c in candles
        ])
        
        # Простые скользящие средние
        df['sma_20'] = df['close'].rolling(window=20).mean()
        df['sma_50'] = df['close'].rolling(window=50).mean()
        
        # Волатильность
        df['volatility'] = df['close'].rolling(window=20).std()
        
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # Объем
        df['volume_sma'] = df['volume'].rolling(window=20).mean()
        
        return df.to_dict('records')
    
    def find_swing_points(self, candles: List[Candle], 
                         window: int = 3) -> List[Dict]:
        """Поиск точек свинга (пиков и днов)"""
        if len(candles) < window * 2 + 1:
            return []
        
        swing_points = []
        
        for i in range(window, len(candles) - window):
            current = candles[i]
            left_window = candles[i-window:i]
            right_window = candles[i+1:i+window+1]
            
            # Поиск пика (более мягкие условия)
            left_highs = [c.high for c in left_window]
            right_highs = [c.high for c in right_window]
            
            if (current.high >= max(left_highs) and 
                current.high >= max(right_highs)):
                swing_points.append({
                    'timestamp': current.timestamp,
                    'price': current.high,
                    'type': 'high',
                    'index': i
                })
            
            # Поиск дна (более мягкие условия)
            left_lows = [c.low for c in left_window]
            right_lows = [c.low for c in right_window]
            
            if (current.low <= min(left_lows) and 
                current.low <= min(right_lows)):
                swing_points.append({
                    'timestamp': current.timestamp,
                    'price': current.low,
                    'type': 'low',
                    'index': i
                })
        
        # Фильтруем слишком близкие точки свинга
        filtered_points = []
        for point in swing_points:
            # Проверяем что нет других точек того же типа в ближайших свечах
            nearby_same_type = [
                p for p in swing_points 
                if (p['type'] == point['type'] and 
                    abs(p['index'] - point['index']) <= 2 and
                    p != point)
            ]
            
            if not nearby_same_type:
                filtered_points.append(point)
        
        return filtered_points 