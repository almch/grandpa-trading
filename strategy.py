"""
Торговая стратегия на основе алгоритма с изображений
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Tuple
from datetime import datetime

from models import Candle, SwingPoint, WPattern, TradeSignal, SignalType
from config import STRATEGY_CONFIG

class TradingStrategy:
    """Торговая стратегия на основе паттерна "W" и мультитаймфреймного анализа"""
    
    def __init__(self, config: dict = None):
        self.config = config or STRATEGY_CONFIG
        self.signals: List[TradeSignal] = []
        
    def detect_w_pattern(self, candles: List[Candle], 
                        swing_points: List[Dict]) -> List[WPattern]:
        """Обнаружение бычьего паттерна с импульсной волной (не двойная вершина)"""
        if len(swing_points) < 4:
            return []
        
        w_patterns = []
        
        # Фильтруем пики и дна
        highs = [sp for sp in swing_points if sp['type'] == 'high']
        lows = [sp for sp in swing_points if sp['type'] == 'low']
        
        # Ищем паттерны бычьего импульса
        for i in range(len(highs) - 2):
            first_peak = highs[i]  # Точка 1 - первый пик
            
            # Ищем дно после первого пика (точка 2)
            for low in lows:
                if low['index'] <= first_peak['index']:
                    continue
                    
                # Ищем второй пик после дна (точка 3) - должен быть выше первого
                for j in range(i + 1, len(highs)):
                    second_peak = highs[j]
                    if second_peak['index'] <= low['index']:
                        continue
                    
                    # Второй пик должен быть выше первого
                    if second_peak['price'] <= first_peak['price']:
                        continue
                    
                    # Ищем главную вершину (точка 4) - самая высокая
                    for k in range(j + 1, len(highs)):
                        main_peak = highs[k]
                        if main_peak['index'] <= second_peak['index']:
                            continue
                        
                        # Главная вершина должна быть выше второго пика
                        if main_peak['price'] <= second_peak['price']:
                            continue
                        
                        # Ищем точку входа (точка 5) - откат от главной вершины
                        for retrace_low in lows:
                            if retrace_low['index'] <= main_peak['index']:
                                continue
                            
                            # Точка входа должна быть чуть ниже первого пика
                            if retrace_low['price'] > first_peak['price']:
                                continue
                            
                            # Проверяем минимальную высоту паттерна
                            pattern_height = main_peak['price'] - low['price']
                            min_height = low['price'] * 0.005  # 0.5%
                            
                            if pattern_height > min_height:
                                # Создаем объекты SwingPoint
                                first_peak_sp = SwingPoint(
                                    timestamp=first_peak['timestamp'],
                                    price=first_peak['price'],
                                    point_type='high',
                                    index=first_peak['index']
                                )
                                
                                low_sp = SwingPoint(
                                    timestamp=low['timestamp'],
                                    price=low['price'],
                                    point_type='low',
                                    index=low['index']
                                )
                                
                                second_peak_sp = SwingPoint(
                                    timestamp=second_peak['timestamp'],
                                    price=second_peak['price'],
                                    point_type='high',
                                    index=second_peak['index']
                                )
                                
                                main_peak_sp = SwingPoint(
                                    timestamp=main_peak['timestamp'],
                                    price=main_peak['price'],
                                    point_type='high',
                                    index=main_peak['index']
                                )
                                
                                entry_point_sp = SwingPoint(
                                    timestamp=retrace_low['timestamp'],
                                    price=retrace_low['price'],
                                    point_type='low',
                                    index=retrace_low['index']
                                )
                                
                                # Вычисляем уверенность паттерна
                                confidence = self._calculate_bullish_pattern_confidence(
                                    first_peak, low, second_peak, main_peak, retrace_low, candles
                                )
                                
                                w_pattern = WPattern(
                                    first_bottom=first_peak_sp,      # Точка 1
                                    neckline_high=low_sp,           # Точка 2 (дно)
                                    second_bottom=second_peak_sp,   # Точка 3
                                    neckline_price=low['price'],    # Цена дна
                                    pattern_height=pattern_height,
                                    confidence=confidence
                                )
                                
                                # Добавляем информацию о главной вершине и точке входа
                                w_pattern.main_peak = main_peak_sp
                                w_pattern.entry_point = entry_point_sp
                                
                                # Проверяем валидность паттерна
                                if w_pattern.is_valid(self.config):
                                    w_patterns.append(w_pattern)
                                
                                break  # Нашли точку входа, переходим к следующему паттерну
                            break  # Нашли главную вершину
                        break  # Нашли второй пик
                    break  # Нашли дно
        
        return w_patterns
    
    def _calculate_pattern_confidence(self, first_bottom: Dict, 
                                   neckline_high: Dict, 
                                   second_bottom: Dict,
                                   candles: List[Candle]) -> float:
        """Вычисление уверенности в паттерне"""
        confidence = 0.3  # Базовая уверенность
        
        # Проверка симметрии
        first_to_neck = neckline_high['index'] - first_bottom['index']
        neck_to_second = second_bottom['index'] - neckline_high['index']
        
        symmetry_ratio = min(first_to_neck, neck_to_second) / max(first_to_neck, neck_to_second)
        if symmetry_ratio > 0.7:  # Хорошая симметрия
            confidence += 0.2
        
        # Проверка объема
        volume_ratio = self._calculate_volume_ratio(
            first_bottom['index'], second_bottom['index'], candles
        )
        if volume_ratio > 1.1:
            confidence += 0.15
        
        # Проверка тренда
        trend_strength = self._calculate_trend_strength(
            first_bottom['index'], second_bottom['index'], candles
        )
        if trend_strength > 0.001:  # Снижаем требования к тренду
            confidence += 0.15
        
        # Проверка расстояния между днами
        distance = second_bottom['index'] - first_bottom['index']
        if 5 <= distance <= 50:  # Оптимальное расстояние
            confidence += 0.1
        
        # Проверка высоты паттерна
        pattern_height = neckline_high['price'] - min(first_bottom['price'], second_bottom['price'])
        avg_price = (first_bottom['price'] + second_bottom['price']) / 2
        height_ratio = pattern_height / avg_price
        
        if 0.005 <= height_ratio <= 0.05:  # Оптимальная высота
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _calculate_volume_ratio(self, start_idx: int, end_idx: int, 
                              candles: List[Candle]) -> float:
        """Вычисление соотношения объемов"""
        if end_idx - start_idx < 5:
            return 1.0
        
        pattern_volume = sum(c.volume for c in candles[start_idx:end_idx])
        avg_volume = sum(c.volume for c in candles) / len(candles)
        
        return pattern_volume / (avg_volume * (end_idx - start_idx))
    
    def _calculate_trend_strength(self, start_idx: int, end_idx: int, 
                                candles: List[Candle]) -> float:
        """Вычисление силы тренда"""
        if end_idx - start_idx < 3:
            return 0.0
        
        prices = [c.close for c in candles[start_idx:end_idx]]
        if len(prices) < 2:
            return 0.0
        
        # Линейная регрессия для определения тренда
        x = np.arange(len(prices))
        slope = np.polyfit(x, prices, 1)[0]
        
        # Нормализуем на среднюю цену
        avg_price = np.mean(prices)
        return abs(slope) / avg_price if avg_price > 0 else 0.0
    
    def _calculate_bullish_pattern_confidence(self, first_peak: Dict, 
                                           low: Dict, 
                                           second_peak: Dict,
                                           main_peak: Dict,
                                           entry_point: Dict,
                                           candles: List[Candle]) -> float:
        """Вычисление уверенности бычьего паттерна"""
        confidence = 0.5  # Базовая уверенность
        
        # Проверяем правильность структуры
        if (second_peak['price'] > first_peak['price'] and 
            main_peak['price'] > second_peak['price'] and
            entry_point['price'] < first_peak['price']):
            confidence += 0.2
        
        # Проверяем объемы
        volume_ratio = self._calculate_volume_ratio(
            first_peak['index'], main_peak['index'], candles
        )
        if volume_ratio > 1.2:  # Высокий объем
            confidence += 0.1
        
        # Проверяем силу тренда
        trend_strength = self._calculate_trend_strength(
            low['index'], main_peak['index'], candles
        )
        if trend_strength > 0.6:
            confidence += 0.1
        
        # Проверяем качество отката
        retracement_quality = self._calculate_retracement_quality(
            main_peak, entry_point, candles
        )
        if retracement_quality > 0.5:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _calculate_retracement_quality(self, main_peak: Dict, 
                                     entry_point: Dict, 
                                     candles: List[Candle]) -> float:
        """Вычисление качества отката"""
        if entry_point['index'] <= main_peak['index']:
            return 0.0
        
        # Вычисляем процент отката
        peak_price = main_peak['price']
        entry_price = entry_point['price']
        
        # Ищем минимальную цену между пиком и точкой входа
        min_price = peak_price
        for i in range(main_peak['index'], entry_point['index']):
            if i < len(candles):
                min_price = min(min_price, candles[i].low)
        
        # Идеальный откат должен быть около 38.2%
        ideal_retracement = 0.382
        actual_retracement = (peak_price - entry_price) / (peak_price - min_price) if (peak_price - min_price) > 0 else 0
        
        # Вычисляем качество отката
        quality = 1.0 - abs(actual_retracement - ideal_retracement) / ideal_retracement
        return max(0.0, min(1.0, quality))
    
    def calculate_fibonacci_levels(self, w_pattern: WPattern) -> Dict[str, float]:
        """Вычисление уровней Фибоначчи для бычьего паттерна"""
        # Для бычьего паттерна используем волну от дна до главной вершины
        start_price = w_pattern.neckline_price  # Точка 2 (дно)
        end_price = w_pattern.main_peak.price   # Точка 4 (главная вершина)
        
        wave_height = end_price - start_price
        
        # Вычисляем уровни Фибоначчи
        levels = {
            '0.0': start_price,                    # SL - точка 2 (дно)
            '0.236': start_price + wave_height * 0.236,
            '0.382': start_price + wave_height * 0.382,  # TE - точка 5 (вход)
            '0.5': start_price + wave_height * 0.5,
            '0.618': start_price + wave_height * 0.618,
            '0.764': start_price + wave_height * 0.764,  # TP - тейк-профит
            '1.0': end_price                       # Главная вершина
        }
        
        return levels
    
    def generate_trade_signal(self, w_pattern: WPattern, 
                            current_price: float,
                            timeframe: str) -> Optional[TradeSignal]:
        """Генерация торгового сигнала на основе бычьего паттерна"""
        
        # Вычисляем уровни Фибоначчи
        fib_levels = self.calculate_fibonacci_levels(w_pattern)
        
        # Уровни входа и выхода из конфигурации
        entry_level = self.config['entry_level'] / 100.0  # 38.2%
        stop_loss_level = self.config['stop_loss_level'] / 100.0  # 0%
        take_profit_level = self.config['take_profit_level'] / 100.0  # 76.4%
        
        # Вычисляем цены входа и выхода
        entry_price = fib_levels['0.382']  # TE (точка 5)
        stop_loss = fib_levels['0.0']      # SL (точка 2 - дно)
        take_profit = fib_levels['0.764']  # TP (точка 6)
        
        # Проверяем условия входа
        if self._check_entry_conditions(current_price, entry_price, w_pattern):
            signal = TradeSignal(
                timestamp=datetime.now(),
                signal_type=SignalType.BUY,  # Изменено на BUY для бычьего паттерна
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                confidence=w_pattern.confidence,
                pattern=w_pattern,
                timeframe=timeframe
            )
            
            return signal
        
        return None
    
    def _check_entry_conditions(self, current_price: float, 
                              entry_price: float, 
                              w_pattern: WPattern) -> bool:
        """Проверка условий входа в позицию для бычьего паттерна"""
        
        # Для бычьего паттерна: проверяем что цена близка к точке входа
        price_tolerance = entry_price * 0.05  # 5% толерантность
        near_entry_level = abs(current_price - entry_price) <= price_tolerance
        
        # Проверка что цена выше стоп-лосса
        above_stop_loss = current_price > w_pattern.neckline_price
        
        # Проверка минимальной уверенности
        min_confidence = 0.4
        confidence_ok = w_pattern.confidence >= min_confidence
        
        # Проверка что цена не слишком далеко от точки входа
        max_distance = entry_price * 0.15  # Максимум 15% от точки входа
        not_too_far = abs(current_price - entry_price) <= max_distance
        
        return (near_entry_level and above_stop_loss and 
                confidence_ok and not_too_far)
    
    def multi_timeframe_analysis(self, data_loader, symbol: str) -> List[TradeSignal]:
        """Мультитаймфреймный анализ - упрощенная версия только для 5m"""
        signals = []
        
        # Работаем только с 5-минутным таймфреймом
        timeframe = '5m'
        
        # Получаем данные для 5-минутного таймфрейма
        candles = data_loader.get_timeframe_data(timeframe)
        
        if len(candles) < 50:  # Минимальное количество свечей
            print(f"Недостаточно данных для {timeframe}: {len(candles)} свечей")
            return signals
        
        print(f"Анализ {timeframe}: {len(candles)} свечей")
        
        # Находим точки свинга
        swing_points = data_loader.find_swing_points(candles, window=3)
        print(f"Найдено точек свинга: {len(swing_points)}")
        
        # Обнаруживаем паттерны "W"
        w_patterns = self.detect_w_pattern(candles, swing_points)
        print(f"Найдено паттернов W: {len(w_patterns)}")
        
        # Генерируем сигналы для каждого паттерна
        for i, pattern in enumerate(w_patterns):
            current_price = candles[-1].close
            signal = self.generate_trade_signal(pattern, current_price, timeframe)
            
            if signal:
                signals.append(signal)
                print(f"  Сигнал {i+1}: Вход={signal.entry_price:.2f}, "
                      f"SL={signal.stop_loss:.2f}, TP={signal.take_profit:.2f}")
        
        return signals
    
    def validate_signal(self, signal: TradeSignal, 
                       higher_timeframe_signals: List[TradeSignal]) -> bool:
        """Валидация сигнала на основе мультитаймфреймного анализа"""
        
        # Проверяем что есть подтверждение на старших таймфреймах
        if signal.timeframe == '5m':
            # Ищем подтверждения на 4h и 1d
            h4_confirmation = any(s.timeframe == '4h' for s in higher_timeframe_signals)
            d1_confirmation = any(s.timeframe == '1d' for s in higher_timeframe_signals)
            
            return h4_confirmation and d1_confirmation
        
        return True 