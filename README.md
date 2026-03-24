# 国际原油与黄金价格监控系统

实时获取国际原油（WTI、布伦特）和贵金属（黄金、白银）价格，提供 Web 界面展示和 RESTful API。

## 功能特性

- 🔄 **实时数据**: 每60秒自动刷新价格数据
- 📊 **历史走势**: 30天价格走势图表
- 🐳 **Docker 部署**: 一键部署到 Linux Docker
- 🔌 **RESTful API**: 提供价格查询 API 接口
- 💾 **Redis 缓存**: 高效数据缓存机制

## 技术栈

- Python 3.11 + Flask
- yfinance (Yahoo Finance 数据源)
- Redis (数据缓存)
- Chart.js (前端图表)
- Docker + docker-compose

## 快速开始

### 方式一：Docker 部署（推荐）

```bash
# 进入项目目录
cd price_monitor

# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 访问
http://localhost:5000
```

### 方式二：本地运行

```bash
# 安装依赖
pip install -r requirements.txt

# 启动应用
python app.py

# 访问
http://localhost:5000
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/prices` | GET | 获取所有商品价格 |
| `/api/prices/<commodity_key>` | GET | 获取单个商品价格 |
| `/api/history/<commodity_key>` | GET | 获取30天历史数据 |
| `/health` | GET | 健康检查 |

### 示例响应

```json
// GET /api/prices
{
  "success": true,
  "data": {
    "wti_oil": {
      "name": "WTI原油",
      "price": 78.52,
      "change": 0.35,
      "change_percent": 0.45,
      "unit": "美元/桶"
    },
    "gold": {
      "name": "黄金",
      "price": 2035.80,
      "change": -2.50,
      "change_percent": -0.12,
      "unit": "美元/盎司"
    }
  },
  "last_update": "2024-01-15T10:30:00"
}
```

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| SECRET_KEY | - | Flask 密钥 |
| REDIS_URL | redis://redis:6379/0 | Redis 连接地址 |
| REFRESH_INTERVAL | 60 | 数据刷新间隔（秒） |

## 目录结构

```
price_monitor/
├── app.py                 # Flask 应用入口
├── config.py              # 配置文件
├── requirements.txt       # Python 依赖
├── Dockerfile             # Docker 镜像配置
├── docker-compose.yml     # Docker Compose 配置
├── services/
│   ├── __init__.py
│   ├── price_service.py   # 价格获取服务
│   └── cache_service.py   # 缓存服务
└── templates/
    └── index.html         # 前端页面
```

## 生产环境部署建议

1. **反向代理**: 使用 Nginx 作为反向代理
2. **HTTPS**: 配置 SSL 证书
3. **监控**: 添加 Prometheus + Grafana 监控
4. **日志**: 配置日志收集

## License

MIT
