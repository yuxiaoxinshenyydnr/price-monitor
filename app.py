import os
import logging
from flask import Flask, jsonify, render_template
from flask_cors import CORS
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

from config import Config
from services.price_service import PriceService
from services.cache_service import CacheService

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 初始化服务
price_service = PriceService()
cache_service = CacheService(Config.REDIS_URL)

# 创建 Flask 应用
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)


def fetch_and_cache_prices():
    """定时任务：获取并缓存价格数据"""
    logger.info("开始获取价格数据...")
    
    for key, commodity in Config.COMMODITIES.items():
        symbol = commodity['symbol']
        cache_key = f"price_{key}"
        
        try:
            price_data = price_service.get_commodity_price(symbol)
            if price_data.get('price'):
                price_data.update({
                    'name': commodity['name'],
                    'unit': commodity['unit'],
                    'symbol': symbol,
                    'description': commodity['description']
                })
                cache_service.set(cache_key, price_data, ttl=300)
                logger.info(f"已更新 {commodity['name']}: {price_data['price']}")
        except Exception as e:
            logger.error(f"获取 {commodity['name']} 价格失败: {e}")
    
    # 更新最后更新时间
    cache_service.set('last_update', datetime.utcnow().isoformat(), ttl=300)
    logger.info("价格数据更新完成")


# 启动定时任务
scheduler = BackgroundScheduler()
scheduler.add_job(
    fetch_and_cache_prices,
    'interval',
    seconds=Config.REFRESH_INTERVAL,
    id='fetch_prices'
)
scheduler.start()


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/prices')
def get_prices():
    """获取所有价格数据"""
    prices = {}
    
    for key, commodity in Config.COMMODITIES.items():
        cache_key = f"price_{key}"
        cached_data = cache_service.get(cache_key)
        
        if cached_data:
            prices[key] = cached_data
        else:
            # 如果缓存不存在，实时获取
            price_data = price_service.get_commodity_price(commodity['symbol'])
            price_data.update({
                'name': commodity['name'],
                'unit': commodity['unit'],
                'symbol': commodity['symbol'],
                'description': commodity['description']
            })
            prices[key] = price_data
            cache_service.set(cache_key, price_data, ttl=300)
    
    return jsonify({
        'success': True,
        'data': prices,
        'last_update': cache_service.get('last_update')
    })


@app.route('/api/prices/<commodity_key>')
def get_price(commodity_key):
    """获取单个商品价格"""
    commodity = Config.COMMODITIES.get(commodity_key)
    
    if not commodity:
        return jsonify({'success': False, 'error': '商品不存在'}), 404
    
    cache_key = f"price_{commodity_key}"
    cached_data = cache_service.get(cache_key)
    
    if cached_data:
        return jsonify({'success': True, 'data': cached_data})
    
    # 实时获取
    price_data = price_service.get_commodity_price(commodity['symbol'])
    price_data.update({
        'name': commodity['name'],
        'unit': commodity['unit'],
        'symbol': commodity['symbol'],
        'description': commodity['description']
    })
    cache_service.set(cache_key, price_data, ttl=300)
    
    return jsonify({'success': True, 'data': price_data})


@app.route('/api/history/<commodity_key>')
def get_history(commodity_key):
    """获取历史数据"""
    commodity = Config.COMMODITIES.get(commodity_key)
    
    if not commodity:
        return jsonify({'success': False, 'error': '商品不存在'}), 404
    
    cache_key = f"history_{commodity_key}"
    cached_data = cache_service.get(cache_key)
    
    if cached_data:
        return jsonify({'success': True, 'data': cached_data})
    
    # 获取30天历史数据
    history = price_service.get_historical_data(commodity['symbol'], days=30)
    
    if history:
        cache_service.set(cache_key, history, ttl=3600)
        return jsonify({'success': True, 'data': history})
    
    return jsonify({'success': False, 'error': '无法获取历史数据'}), 500


@app.route('/health')
def health():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat()
    })


if __name__ == '__main__':
    # 启动时先获取一次数据
    fetch_and_cache_prices()
    
    app.run(host='0.0.0.0', port=5000, debug=False)
