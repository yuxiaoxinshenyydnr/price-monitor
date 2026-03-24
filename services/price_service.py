import yfinance as yf
import requests
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, List
import time

logger = logging.getLogger(__name__)


class PriceService:
    """商品价格数据获取服务"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_price_yfinance(self, symbol: str) -> Optional[Dict]:
        """使用 yfinance 获取价格"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # 获取实时价格
            current_price = info.get('currentPrice') or info.get('regularMarketPrice')
            previous_close = info.get('previousClose') or info.get('regularMarketPreviousClose')
            
            if current_price is None:
                # 尝试获取历史数据的最新一条
                hist = ticker.history(period='1d')
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                    previous_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
            
            if current_price is None:
                return None
            
            # 计算涨跌
            change = current_price - previous_close if previous_close else 0
            change_percent = (change / previous_close * 100) if previous_close else 0
            
            return {
                'price': round(current_price, 2),
                'change': round(change, 2),
                'change_percent': round(change_percent, 2),
                'previous_close': round(previous_close, 2) if previous_close else None,
                'timestamp': datetime.utcnow().isoformat(),
                'source': 'yfinance'
            }
        except Exception as e:
            logger.error(f"yfinance 获取 {symbol} 价格失败: {e}")
            return None
    
    def get_price_backup(self, symbol: str) -> Optional[Dict]:
        """备用数据源 - 通过 Yahoo Finance API"""
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=1d"
            response = self.session.get(url, timeout=10)
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            result = data.get('chart', {}).get('result', [])
            
            if not result:
                return None
            
            quote = result[0].get('meta', {})
            current_price = quote.get('regularMarketPrice')
            previous_close = quote.get('previousClose')
            
            if current_price is None:
                return None
            
            change = current_price - previous_close if previous_close else 0
            change_percent = (change / previous_close * 100) if previous_close else 0
            
            return {
                'price': round(current_price, 2),
                'change': round(change, 2),
                'change_percent': round(change_percent, 2),
                'previous_close': round(previous_close, 2) if previous_close else None,
                'timestamp': datetime.utcnow().isoformat(),
                'source': 'yahoo_api'
            }
        except Exception as e:
            logger.error(f"备用数据源获取 {symbol} 价格失败: {e}")
            return None
    
    def get_commodity_price(self, symbol: str) -> Dict:
        """获取单个商品价格"""
        # 首先尝试 yfinance
        price_data = self.get_price_yfinance(symbol)
        
        # 如果失败，尝试备用数据源
        if price_data is None:
            price_data = self.get_price_backup(symbol)
        
        if price_data is None:
            return {
                'price': None,
                'error': '无法获取价格数据',
                'timestamp': datetime.utcnow().isoformat()
            }
        
        return price_data
    
    def get_all_prices(self, symbols: Dict[str, str]) -> Dict[str, Dict]:
        """获取所有商品价格"""
        prices = {}
        for key, symbol in symbols.items():
            prices[key] = self.get_commodity_price(symbol)
            time.sleep(0.5)  # 避免请求过快
        return prices
    
    def get_historical_data(self, symbol: str, days: int = 30) -> Optional[List[Dict]]:
        """获取历史数据"""
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=f'{days}d')
            
            if hist.empty:
                return None
            
            data = []
            for index, row in hist.iterrows():
                data.append({
                    'date': index.strftime('%Y-%m-%d'),
                    'open': round(row['Open'], 2),
                    'high': round(row['High'], 2),
                    'low': round(row['Low'], 2),
                    'close': round(row['Close'], 2),
                    'volume': int(row['Volume'])
                })
            
            return data
        except Exception as e:
            logger.error(f"获取 {symbol} 历史数据失败: {e}")
            return None
