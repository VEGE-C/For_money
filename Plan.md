# 基金估值系统 (Fund Valuation System) - 项目原理深度总结 & 实施方案

本文档对基金估值系统进行完整详细的原理总结，涵盖项目目标、核心业务逻辑、系统架构、数据处理及关键模块解析。

## 1. 项目概述

本项目是一个基于 FastAPI (后端) 和 TypeScript/Vite (前端) 的全栈式**基金实时估值系统**。其核心目标是解决官方基金净值通常在收盘后才更新、投资者盘中无法准确获知盈亏痛点。

系统通过集成多种金融数据源（AkShare, yFinance），利用**多策略估值引擎**，根据基金类型自动选择最优算法，为场外基金（特别是 ETF 联接基金、指数基金）提供高精度的盘中实时估值。此外，项目深度集成了 **MCP (Model Context Protocol)**，使其能作为 AI 助手的“金融数据工具箱”被直接调用。

## 2. 核心业务逻辑：多策略估值引擎

系统最核心的价值在于其智能的估值策略选择机制。根据基金的类型和数据可用性，系统会自动降级或匹配以下策略：

### 2.1 估值策略详解

| 优先级 | 策略名称 | 对应代码 | 适用场景 | 原理与置信度 |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **实时价格估值** | `real_time_price` | 场内 ETF、LOF | **原理**：直接获取场内交易的实时价格。<br>**置信度**：**100%**。场内价格即为市场公允价值。 |
| **2** | **指数估值** | `index_based` | ETF 联接基金、<br>指数基金 | **原理**：通过预定义的映射表找到基金跟踪的指数或场内 ETF，利用其涨跌幅推算。<br>**置信度**：**85%+**。最接近真实净值变动。 |
| **3** | **持仓估值** | `holdings_based` | 主动股票型、<br>混合型基金 | **原理**：获取基金定期报告披露的前十大重仓股，计算加权涨跌幅。<br>**公式**：`昨日净值 × (1 + Σ(持仓占比 × 股票涨跌幅))`。<br>**置信度**：**60-80%**。受限于季报滞后性和非公开持仓部分。 |

### 2.2 智能映射机制 (Smart Mapping)

为了提高估值准确度，系统维护了庞大的映射表（位于 `backend/strategy_mappings.py`），这是系统的知识库核心：

*   **ETF 联接映射 (`ETF_LINKING_MAPPING`)**：将场外联接基金直接映射到其对应的场内 ETF。
*   **指数映射 (`INDEX_MAPPING`)**：将指数代码映射到具体的数据源接口代码。
*   **ETF 跟踪映射 (`ETF_TRACKING_INDEX`)**：用于自动发现未知 ETF 跟踪的指数。

## 3. 系统架构与优化

项目采用典型的前后端分离架构，但在服务端增加了 MCP 协议支持，并进行了多项工程化优化。

### 3.1 技术栈

*   **后端**：
    *   **框架**：FastAPI (异步高性能 Web 框架)
    *   **配置管理**：Pydantic Settings (`.env` 支持)
    *   **数据处理**：Pandas, NumPy (金融计算)
    *   **缓存**：Cachetools (TTL 缓存，减少 API 调用)
    *   **网络请求**：`aiohttp`, `httpx` (高并发异步请求)
    *   **AI 协议**：`mcp` (Model Context Protocol Server)
*   **前端**：
    *   **核心**：TypeScript, Vite
    *   **UI**：原生 DOM 操作 (无重型框架，追求极致轻量)
    *   **通信**：REST API
*   **数据源**：
    *   **AkShare**：A 股基础数据、基金档案。
    *   **yFinance**：美股、港股、全球指数数据。

### 3.2 数据流向与缓存机制

1.  **用户请求**：用户在前端输入基金代码。
2.  **缓存检查**：`MarketDataService` 优先检查内存缓存（TTL 策略）。
3.  **策略路由**：`FundValuationService` 分析基金类型并选择策略。
4.  **数据获取**：若缓存未命中，异步并发请求 AkShare/yFinance。
5.  **结果返回**：计算结果返回前端，并更新缓存。

## 4. 关键模块解析

### 4.1 市场数据服务 (`backend/market_provider.py`)
*   **多源支持**：集成 AkShare 和 yFinance。
*   **智能缓存**：
    *   实时数据：短 TTL (60s)
    *   指数数据：中 TTL (300s)
    *   静态信息：长 TTL (24h)
*   **异步加速**：使用 `asyncio` 包装同步数据源库，避免阻塞主线程。

### 4.2 估值服务 (`backend/valuation_engine.py`)
*   **策略模式**：定义 `ValuationStrategy` 抽象基类，实现 `RealTimePriceStrategy`, `IndexBasedStrategy`, `HoldingsBasedStrategy`。
*   **解耦设计**：映射关系抽离至 `backend/strategy_mappings.py`，便于维护。

### 4.3 MCP 服务器 (`backend/mcp_server/`)
*   **功能**：将 `get_fund_valuation` 和 `get_market_data` 封装为 MCP Tools。
*   **集成**：设计为可插拔模块，未来可直接挂载到 FastAPI 或独立运行。

## 5. 项目结构说明

```
Fund-Valuation-System/
├── backend/                    # 后端核心代码
│   ├── api/                    # RESTful API 路由接口
│   │   ├── __init__.py
│   │   └── valuation_routes.py # [重命名] 估值路由
│   ├── mcp_server/             # MCP 协议实现
│   │   ├── __init__.py
│   │   └── server.py
│   ├── system_config.py        # [重命名] 系统配置
│   ├── valuation_engine.py     # [重命名] 核心估值引擎
│   ├── market_provider.py      # [重命名] 市场数据提供者
│   ├── strategy_mappings.py    # [重命名] 策略映射表
│   ├── fvs_app.py              # [重命名] 应用入口
│   └── requirements.txt
├── frontend/                   # 前端代码
│   ├── src/                    # TypeScript 源码
│   │   ├── data_client.ts      # [重命名] 数据客户端
│   │   ├── app_bootstrap.ts    # [重命名] 前端启动
│   │   ├── valuation_view.ts   # [重命名] 估值视图
│   │   ├── market_view.ts      # [重命名] 市场视图
│   ├── index.html              # 页面入口
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── data/                       # 数据持久化
└── logs/                       # 运行日志
```

## 6. 总结与未来展望

本项目通过引入缓存机制、配置管理和策略模式，极大地提升了系统的可维护性和性能。前端采用原生 TypeScript 保证了极致的加载速度。MCP 的集成让系统具备了面向 AI 的服务能力。

**未来优化方向**：
1.  **持久化存储**：引入 SQLite/PostgreSQL 存储历史净值和用户自选。
2.  **定时任务**：使用 APScheduler 定时预热热门基金数据。
3.  **更丰富的数据源**：接入更多实时行情接口。
