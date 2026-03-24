import os

class Config:
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'price-monitor-secret-key-2024')
    
    # Redis (用于缓存价格数据)
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://redis:6379/0')
    
    # 数据刷新间隔（秒）
    REFRESH_INTERVAL = int(os.environ.get('REFRESH_INTERVAL', 60))
    
    # 数据源配置
    # 原油: WTI原油期货 (CL=F), 布伦特原油期货 (BZ=F)
    # 黄金: 黄金期货 (GC=F), 现货黄金
    COMMODITIES = {
        'wti_oil': {
            'symbol': 'CL=F',
            'name': 'WTI原油',
            'unit': '美元/桶',
            'description': '西德克萨斯中质原油期货'
        },
        'brent_oil': {
            'symbol': 'BZ=F',
            'name': '布伦特原油',
            'unit': '美元/桶',
            'description': '布伦特原油期货'
        },
        'gold': {
            'symbol': 'GC=F',
            'name': '黄金',
            'unit': '美元/盎司',
            'description': '黄金期货'
        },
        'silver': {
            'symbol': 'SI=F',
            'name': '白银',
            'unit': '美元/盎司',
            'description': '白银期货'
        }
    }
