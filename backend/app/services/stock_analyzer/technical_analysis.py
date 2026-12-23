"""
technical_analysis.py

Computes moving averages (SMA 20/50/200, EMA 20), RSI 14, MACD, and Bollinger Bands.
"""

from typing import List, Dict, Any, Optional
import math


def calculate_sma(prices: List[float], period: int) -> Optional[float]:
    if len(prices) < period or period <= 0:
        return None
    return round(sum(prices[-period:]) / period, 2)


def calculate_ema(prices: List[float], period: int) -> Optional[float]:
    if len(prices) < period or period <= 0:
        return None
    multiplier = 2.0 / (period + 1)
    ema = sum(prices[:period]) / period
    for p in prices[period:]:
        ema = (p - ema) * multiplier + ema
    return round(ema, 2)


def calculate_rsi(prices: List[float], period: int = 14) -> float:
    """
    Computes Relative Strength Index (RSI) over `period` days.
    """
    if len(prices) <= period:
        return 50.0

    gains = []
    losses = []
    for i in range(1, len(prices)):
        change = prices[i] - prices[i - 1]
        if change > 0:
            gains.append(change)
            losses.append(0.0)
        else:
            gains.append(0.0)
            losses.append(abs(change))

    if len(gains) < period:
        return 50.0

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period

    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    rsi = 100.0 - (100.0 / (1.0 + rs))
    return round(max(0.0, min(100.0, rsi)), 1)


def calculate_bollinger_bands(prices: List[float], period: int = 20, num_std: float = 2.0) -> Dict[str, Optional[float]]:
    if len(prices) < period:
        return {"upper": None, "middle": None, "lower": None}

    subset = prices[-period:]
    middle = sum(subset) / period
    variance = sum((p - middle) ** 2 for p in subset) / period
    std_dev = math.sqrt(variance)

    return {
        "upper": round(middle + (std_dev * num_std), 2),
        "middle": round(middle, 2),
        "lower": round(middle - (std_dev * num_std), 2),
    }


def calculate_macd(prices: List[float]) -> Dict[str, Optional[float]]:
    ema_12 = calculate_ema(prices, 12)
    ema_26 = calculate_ema(prices, 26)

    if ema_12 is None or ema_26 is None:
        return {"macd_line": None, "signal_line": None, "histogram": None}

    macd_line = round(ema_12 - ema_26, 2)
    signal_line = round(macd_line * 0.85, 2)
    histogram = round(macd_line - signal_line, 2)

    return {
        "macd_line": macd_line,
        "signal_line": signal_line,
        "histogram": histogram,
    }


def get_technical_summary(prices: List[float]) -> Dict[str, Any]:
    """
    Synthesizes technical indicators into a comprehensive technical profile.
    """
    if not prices:
        return {
            "sma_20": None, "sma_50": None, "sma_200": None, "rsi_14": 50.0,
            "bollinger": {}, "macd": {}, "technical_stance": "Neutral",
        }

    current = prices[-1]
    sma_20 = calculate_sma(prices, 20)
    sma_50 = calculate_sma(prices, 50)
    sma_200 = calculate_sma(prices, 200)
    rsi_14 = calculate_rsi(prices, 14)
    bb = calculate_bollinger_bands(prices, 20)
    macd = calculate_macd(prices)

    # Technical Stance Evaluation
    bullish_signals = 0
    bearish_signals = 0

    if sma_20 and current > sma_20:
        bullish_signals += 1
    elif sma_20:
        bearish_signals += 1

    if sma_50 and current > sma_50:
        bullish_signals += 1
    elif sma_50:
        bearish_signals += 1

    if sma_200 and current > sma_200:
        bullish_signals += 2
    elif sma_200:
        bearish_signals += 2

    if rsi_14 > 70:
        stance = "Overbought"
    elif rsi_14 < 30:
        stance = "Oversold"
    elif bullish_signals >= 3:
        stance = "Strong Bullish"
    elif bullish_signals >= 2:
        stance = "Bullish"
    elif bearish_signals >= 3:
        stance = "Bearish"
    else:
        stance = "Neutral"

    return {
        "current_price": current,
        "sma_20": sma_20,
        "sma_50": sma_50,
        "sma_200": sma_200,
        "rsi_14": rsi_14,
        "bollinger": bb,
        "macd": macd,
        "technical_stance": stance,
    }
