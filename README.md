# Quant Trading Platform

[English](#english) | [中文](#中文)

---

## English

A-share quantitative trading platform with AI-powered trade evaluation. Supports strategy backtesting, real-time trading, and intelligent trade scoring.

### Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Vue 3 +   │────▶│   FastAPI    │────▶│ PostgreSQL  │
│  Element UI │     │   Backend    │     │  QuestDB    │
│   ECharts   │◀────│  WebSocket   │◀────│   Redis     │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    │  Claude AI  │
                    │ Deep Analysis│
                    └─────────────┘
```

### Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11+, FastAPI, SQLAlchemy (async), Alembic |
| Frontend | Vue 3, TypeScript, Element Plus, ECharts, Pinia |
| Database | PostgreSQL (transactional), QuestDB (time-series), Redis (cache) |
| AI | Anthropic Claude API (deep analysis), deterministic scoring engine |
| Infra | Docker Compose, Nginx, Prometheus, Grafana, Kubernetes |

### Features

- **Strategy Backtesting** — Built-in strategies (MA Cross, Mean Reversion, Momentum) with A-share rules (T+1, limit up/down, stamp tax)
- **Real-time Trading** — WebSocket live price feed, order management, portfolio tracking
- **AI Trade Evaluation** — 5-dimension deterministic scoring (technical, risk, behavioral, attribution, consistency) + Claude deep analysis
- **Market Data** — A-share data via AKShare, real-time quotes and K-line charts
- **Monitoring** — Prometheus metrics + Grafana dashboards

### Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/v1/          # REST endpoints (market, trade, strategy, backtest, evaluation, portfolio)
│   │   ├── api/websocket.py # WebSocket live feed
│   │   ├── agent/           # AI evaluation engine
│   │   │   ├── scoring/     # 5-dimension deterministic scorers
│   │   │   └── llm/         # Claude deep analysis
│   │   ├── strategies/      # Strategy framework
│   │   │   ├── base.py      # A-share base strategy (T+1, limit rules)
│   │   │   └── builtin/     # MA Cross, Mean Reversion, Momentum
│   │   ├── models/          # SQLAlchemy models
│   │   ├── services/        # Business logic
│   │   └── config.py        # Pydantic settings
│   ├── alembic/             # Database migrations
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── views/           # Dashboard, Market, Strategy, Backtest, Evaluation, TradeJournal
│   │   ├── components/      # Reusable UI components
│   │   ├── stores/          # Pinia state management
│   │   └── api/             # Axios API client
│   └── package.json
├── infra/
│   ├── docker-compose.yml   # PostgreSQL + QuestDB + Redis
│   ├── nginx/               # Reverse proxy config
│   ├── monitoring/          # Prometheus + Grafana
│   └── k8s/                 # Kubernetes manifests
└── scripts/
```

### Quick Start

#### Prerequisites

- Python 3.11+
- Node.js 18+
- pnpm
- Docker & Docker Compose

#### 1. Start databases

```bash
cd infra
docker compose up -d
```

#### 2. Start backend

```bash
cd backend
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

#### 3. Start frontend

```bash
cd frontend
pnpm install
pnpm dev
```

Frontend runs at `http://localhost:5173`, API at `http://localhost:8000`.

#### 4. Environment variables

Create `backend/.env`:

```env
ANTHROPIC_API_KEY=sk-ant-xxx
SECRET_KEY=your-secret-key
```

### API Endpoints

| Prefix | Description |
|--------|-------------|
| `/api/v1/market` | Market data, quotes, K-lines |
| `/api/v1/trades` | Trade records, order management |
| `/api/v1/strategies` | Strategy CRUD, parameter config |
| `/api/v1/backtests` | Backtest execution, result history |
| `/api/v1/evaluations` | AI trade evaluation, deep analysis |
| `/api/v1/portfolio` | Portfolio positions, P&L |
| `/ws` | WebSocket live price feed |

### License

MIT

---

## 中文

A 股量化交易平台，支持策略回测、实时交易和 AI 智能交易评价。

### 架构

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Vue 3 +   │────▶│   FastAPI    │────▶│ PostgreSQL  │
│  Element UI │     │   后端服务    │     │  QuestDB    │
│   ECharts   │◀────│  WebSocket   │◀────│   Redis     │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                    ┌──────┴──────┐
                    │  Claude AI  │
                    │   深度分析   │
                    └─────────────┘
```

### 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11+, FastAPI, SQLAlchemy (async), Alembic |
| 前端 | Vue 3, TypeScript, Element Plus, ECharts, Pinia |
| 数据库 | PostgreSQL (事务数据), QuestDB (时序数据), Redis (缓存) |
| AI | Anthropic Claude API (深度分析), 确定性评分引擎 |
| 基础设施 | Docker Compose, Nginx, Prometheus, Grafana, Kubernetes |

### 功能特性

- **策略回测** — 内置策略（均线交叉、均值回归、动量策略），支持 A 股规则（T+1、涨跌停、印花税）
- **实时交易** — WebSocket 实时行情推送、订单管理、持仓跟踪
- **AI 交易评价** — 5 维确定性评分（技术、风险、行为、归因、一致性）+ Claude 深度分析
- **行情数据** — 通过 AKShare 获取 A 股数据，支持实时行情和 K 线图
- **监控告警** — Prometheus 指标采集 + Grafana 可视化看板

### 项目结构

```
├── backend/                    # 后端服务
│   ├── app/
│   │   ├── api/v1/            # REST 接口（行情、交易、策略、回测、评价、持仓）
│   │   ├── api/websocket.py   # WebSocket 实时推送
│   │   ├── agent/             # AI 评价引擎
│   │   │   ├── scoring/       # 5 维确定性评分器
│   │   │   └── llm/           # Claude 深度分析
│   │   ├── strategies/        # 策略框架
│   │   │   ├── base.py        # A 股基础策略（T+1、涨跌停规则）
│   │   │   └── builtin/       # 均线交叉、均值回归、动量策略
│   │   ├── models/            # SQLAlchemy 数据模型
│   │   ├── services/          # 业务逻辑
│   │   └── config.py          # Pydantic 配置
│   ├── alembic/               # 数据库迁移
│   └── pyproject.toml
├── frontend/                   # 前端应用
│   ├── src/
│   │   ├── views/             # 仪表盘、行情、策略、回测、评价、交易日志
│   │   ├── components/        # 通用组件
│   │   ├── stores/            # Pinia 状态管理
│   │   └── api/               # Axios 请求封装
│   └── package.json
├── infra/                      # 基础设施
│   ├── docker-compose.yml     # PostgreSQL + QuestDB + Redis
│   ├── nginx/                 # 反向代理配置
│   ├── monitoring/            # Prometheus + Grafana
│   └── k8s/                   # Kubernetes 部署清单
└── scripts/
```

### 快速启动

#### 环境要求

- Python 3.11+
- Node.js 18+
- pnpm
- Docker & Docker Compose

#### 1. 启动数据库

```bash
cd infra
docker compose up -d
```

#### 2. 启动后端

```bash
cd backend
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

#### 3. 启动前端

```bash
cd frontend
pnpm install
pnpm dev
```

前端运行在 `http://localhost:5173`，API 运行在 `http://localhost:8000`。

#### 4. 环境变量

在 `backend/.env` 中配置：

```env
ANTHROPIC_API_KEY=sk-ant-xxx
SECRET_KEY=your-secret-key
```

### API 接口

| 路径前缀 | 说明 |
|---------|------|
| `/api/v1/market` | 行情数据、实时报价、K 线 |
| `/api/v1/trades` | 交易记录、订单管理 |
| `/api/v1/strategies` | 策略增删改查、参数配置 |
| `/api/v1/backtests` | 回测执行、历史结果 |
| `/api/v1/evaluations` | AI 交易评价、深度分析 |
| `/api/v1/portfolio` | 持仓管理、盈亏统计 |
| `/ws` | WebSocket 实时行情推送 |

### 开源协议

MIT
