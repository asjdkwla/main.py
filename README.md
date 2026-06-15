# AI 智能客服系统

基于 **LangGraph Plan & Execute** + **混合检索 RAG (BM25 + ChromaDB)** + **阿里云百炼 qwen-max** 构建的生产级智能客服系统。支持三级工单自动分类路由、多步骤 Agent 循环、双层记忆模块、6 条件转人工、人工反馈闭环、业务价值量化。

---

## 架构总览

```
用户端 /chat                    人工服务端 /agent              管理端 /admin
─────────────                  ──────────────                ──────────
客户发送消息                     ✅ 工号+密码登录 JWT           ✅ 仪表盘(ECharts)
→ 意图分类 (7大类×3复杂度)       ✅ 抢单/自动派单 (FIFO)         ✅ 工单管理+手动派单
→ 6条件转人工判断                ✅ 工单内直接对话客户           ✅ 员工CRUD
→ Tier1 RAG | Tier2 工具调用     ✅ 已解决                     ✅ 知识库管理
→ Tier3 Plan&Execute (LangGraph) ✅ 自动反馈评估(LVM-as-Judge) ✅ AI vs 人工反馈对比
→ SSE流式返回(thinking/tool/message/handoff)                   ✅ 知识缺口监控
```

---

## 技术栈

| 层级 | 组件 | 说明 |
|------|------|------|
| **LLM** | 阿里云百炼 qwen-max | 对话推理、意图分类、情感分析、回复生成 |
| **Embedding** | 阿里云百炼 text-embedding-v4 | 1024 维向量，批次上限 10 条 |
| **Agent 框架** | LangGraph + langgraph-prebuilt | Plan & Execute 架构，StateGraph 编排 |
| **LLM 集成** | LangChain + langchain-openai | ChatOpenAI 兼容接口，工具绑定 |
| **向量数据库** | ChromaDB (1.5.9) | 知识库存储 + 长期用户记忆 |
| **稀疏检索** | rank-bm25 + jieba 分词 | BM25 关键词索引 |
| **混合检索** | RRF (Reciprocal Rank Fusion, k=60) | 向量+BM25 融合 → Top 5 |
| **关系数据库** | MySQL 8.0 + SQLAlchemy 2.0 (async) | 员工/工单/客户/消息/反馈/知识库持久化 |
| **缓存/短期记忆** | Redis 7.2 | 对话历史(50条)、工单队列、转人工状态 |
| **Web 框架** | FastAPI 0.136 + SSE streaming | REST API + 流式对话 |
| **前端** | Vue 3 + Vite + Pinia + Vue Router 4 | SPA 三端 |
| **可视化** | ECharts (vue-echarts) | 仪表盘图表 |
| **Markdown** | marked | 消息渲染 |

---

## 项目目录

```
AI_Customer_Service/
├── docker-compose.yml             # MySQL + Redis + ChromaDB
├── README.md
│
├── backend/
│   ├── .env / .env.example
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py                # FastAPI 入口 + lifespan
│   │   ├── core/
│   │   │   ├── config.py          # Pydantic Settings (环境变量)
│   │   │   ├── security.py        # bcrypt 密码哈希 + JWT 签发/解码
│   │   │   └── dependencies.py    # FastAPI 依赖注入 (DB/Redis/ChromaDB)
│   │   ├── models/                # SQLAlchemy ORM
│   │   │   ├── employee.py        # 员工 (id/name/role/status/load)
│   │   │   ├── customer.py        # 客户
│   │   │   ├── conversation.py    # 会话
│   │   │   ├── message.py         # 消息 (持久化 MySQL)
│   │   │   ├── ticket.py          # 工单 (category/complexity/sentiment/assigned_agent)
│   │   │   └── knowledge_doc.py   # 知识文档 + 人工反馈 + 知识缺口
│   │   ├── schemas/               # Pydantic 请求/响应模型
│   │   ├── api/                   # REST API 路由
│   │   │   ├── chat.py            # 用户端: SSE流式对话/会话/历史/转人工
│   │   │   ├── agent_portal.py    # 人工端: 登录/工单/抢单/回复/解决
│   │   │   ├── employee.py        # 管理端: 员工CRUD
│   │   │   ├── admin.py           # 管理端: 工单列表/派单
│   │   │   ├── analytics.py       # 管理端: 仪表盘/日报/相似用户
│   │   │   ├── feedback.py        # 管理端: 反馈列表/评估/报告
│   │   │   ├── knowledge.py       # 管理端: 知识库上传/删除/重建索引/缺口
│   │   │   └── health.py          # 健康检查 (MySQL/Redis/ChromaDB/Bailian)
│   │   ├── agent/
│   │   │   ├── classifier.py      # 意图分类 (7类别×3复杂度 + 关键词检测)
│   │   │   ├── sentiment.py       # 情感分析 (正/中/负/强负)
│   │   │   ├── handoff.py         # 转人工决策 (6条件)
│   │   │   ├── router.py          # RouteDispatcher 编排器
│   │   │   ├── tier1_simple.py    # Tier1: RAG检索+LLM回复
│   │   │   ├── tier2_medium.py    # Tier2: 单次工具调用+LLM摘要
│   │   │   ├── tier3_complex.py   # Tier3: Plan&Execute 异步流式
│   │   │   ├── graph.py           # LangGraph StateGraph (plan→executor→check→summarize)
│   │   │   └── tools.py           # 7个LangChain工具
│   │   ├── rag/
│   │   │   ├── loader.py          # 文档加载 + 分块 (chunk_size=250)
│   │   │   ├── embedding.py       # Embedding 获取
│   │   │   ├── vector_store.py    # ChromaDB 向量库操作
│   │   │   ├── bm25_index.py      # BM25 关键词索引
│   │   │   ├── hybrid_retriever.py # 混合检索 + RRF融合
│   │   │   └── templates.py       # Prompt 模板渲染
│   │   ├── memory/
│   │   │   ├── short_term.py      # Redis 短期记忆 (30min TTL)
│   │   │   ├── long_term.py       # ChromaDB 长期用户画像
│   │   │   └── manager.py         # MemoryManager (Redis + MySQL 双写)
│   │   ├── feedback/
│   │   │   ├── collector.py       # 人工反馈收集
│   │   │   ├── evaluator.py       # LLM-as-Judge AI vs 人工对比评估
│   │   │   └── improver.py        # 知识缺口记录
│   │   ├── analytics/
│   │   │   ├── metrics.py         # 业务指标SQL查询
│   │   │   └── reporter.py        # 日报生成
│   │   └── services/
│   │       ├── employee_service.py # 员工业务逻辑
│   │       ├── customer_service.py # 客户查找/创建
│   │       ├── ticket_service.py   # 工单生命周期
│   │       └── queue_service.py    # Redis 排队 + FIFO自动派单
│   ├── scripts/
│   │   ├── init_db.py             # 数据库建表
│   │   └── ingest_knowledge.py    # 知识库注入
│   ├── data/
│   │   ├── knowledge/             # 知识源文档 (faq/return_policy/shipping_policy)
│   │   └── bm25_index.pkl         # 稀疏索引持久化
│   ├── tests/                     # 测试套件 (141用例)
│   └── docs/
│       ├── bug_fixes.md           # Bug修复记录
│       └── test_documentation.md  # 测试技术文档
│
└── frontend/
    ├── vite.config.js             # Vite + /api → 8000 proxy
    └── src/
        ├── main.js                # Vue 入口
        ├── App.vue                # 根组件
        ├── style.css              # 全局样式
        ├── router/index.js        # Vue Router (三端路由 + 鉴权守卫)
        ├── stores/                # Pinia 状态 (chat/agent/admin)
        ├── api/                   # Axios API 层
        ├── views/
        │   ├── ChatView.vue       # 用户端聊天
        │   ├── LoginView.vue      # 员工登录
        │   ├── agent/             # 人工服务端
        │   │   ├── AgentPortalView.vue  # 工单队列+抢单
        │   │   └── TicketDetailView.vue # 工单详情(复用ChatWindow)
        │   └── admin/             # 管理端
        │       ├── DashboardView.vue       # 仪表盘
        │       ├── TicketQueueView.vue     # 工单管理
        │       ├── EmployeeManageView.vue  # 员工管理
        │       ├── FeedbackView.vue        # 反馈闭环
        │       └── KnowledgeView.vue       # 知识库管理
        └── components/
            ├── AdminLayout.vue    # Admin 侧边栏布局
            ├── AppNav.vue         # 导航栏
            ├── chat/              # 共享聊天组件
            │   ├── ChatWindow.vue
            │   ├── ChatInput.vue
            │   ├── MessageBubble.vue
            │   └── HandoffNotice.vue
            ├── agent/
            │   └── TicketList.vue
            └── admin/
                ├── StatCard.vue
                ├── CategoryPieChart.vue
                ├── ComplexityBarChart.vue
                ├── TrendLineChart.vue
                ├── TicketTable.vue
                ├── EmployeeTable.vue
                └── FeedbackPanel.vue
```

---

## 快速开始

### 1. 启动基础设施

```bash
docker-compose up -d    # MySQL:3306 + Redis:6379 + ChromaDB:8001
```

### 2. 配置环境变量

```bash
cp backend/.env.example backend/.env
# 编辑 .env，填入 BAILIAN_API_KEY
```

关键环境变量：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `BAILIAN_API_KEY` | 阿里云百炼 API Key | (必填) |
| `BAILIAN_BASE_URL` | 百炼兼容接口 | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| `MYSQL_URL` | MySQL连接串 | `mysql+asyncmy://root:root123@localhost:3306/customer_service` |
| `REDIS_URL` | Redis连接串 | `redis://localhost:6379/0` |
| `CHROMA_HOST` / `CHROMA_PORT` | ChromaDB地址 | `localhost` / `8001` |
| `JWT_SECRET_KEY` | JWT签名密钥 | (必须修改) |

### 3. 安装依赖 & 初始化

```bash
cd backend
pip install -r requirements.txt
python -m scripts.init_db          # 创建数据库表
python -m scripts.ingest_knowledge  # 注入知识库 → ChromaDB + BM25
```

### 4. 启动后端

```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 启动前端

```bash
cd frontend
npm install
npx vite --host 0.0.0.0 --port 5173
```

### 6. 访问

| 端 | URL | 角色 |
|----|-----|------|
| 用户端 | `http://localhost:5173/chat` | 客户 |
| 人工服务端 | `http://localhost:5173/agent/portal` | agent |
| 管理端 | `http://localhost:5173/admin` | admin |

### 7. 默认账号

| 工号 | 密码 | 角色 |
|------|------|------|
| `admin` | `admin` | admin |
| `E001` | `123456` | agent |

---

## API 端点

### 用户端

| Method | Path | 说明 |
|--------|------|------|
| GET | `/api/health` | 健康检查 |
| POST | `/api/chat/session` | 创建会话 |
| POST | `/api/chat/stream` | 主对话接口 (SSE流式) |
| GET | `/api/chat/history/{session_id}` | 获取对话历史 |
| POST | `/api/chat/handoff` | 转人工 |

SSE 事件类型: `thinking` (思考中) → `tool_call` (工具调用，可选) → `message` (最终回复) / `handoff` (转人工) / `done` (结束)

### 人工服务端

| Method | Path | 说明 |
|--------|------|------|
| POST | `/api/agent/login` | 员工登录 (工号+密码) → JWT |
| GET | `/api/agent/me` | 当前员工信息 |
| GET | `/api/agent/tickets` | 我的工单列表 |
| GET | `/api/agent/tickets/queue` | 待分配工单队列 |
| POST | `/api/agent/tickets/{id}/claim` | 抢单 |
| GET | `/api/agent/tickets/{id}` | 工单详情 (含完整对话历史) |
| POST | `/api/agent/tickets/{id}/reply` | 提交人工回复 |
| PATCH | `/api/agent/tickets/{id}/resolve` | 标记已解决 (自动触发反馈评估) |
| PATCH | `/api/agent/tickets/{id}/transfer` | 转给其他员工 |
| GET | `/api/agent/queue/status` | 队列长度 |
| PATCH | `/api/agent/status` | 更新在线状态 |

### 管理端

| Method | Path | 说明 |
|--------|------|------|
| GET | `/api/admin/analytics/overview` | 仪表盘总览 |
| GET | `/api/admin/analytics/categories` | 问题类型分布 |
| GET | `/api/admin/analytics/complexity` | 复杂度分布 |
| GET | `/api/admin/analytics/trend` | 趋势数据 |
| GET | `/api/admin/analytics/repeat-rate` | 重复率分析 |
| GET | `/api/admin/analytics/reports/daily` | 日报 |
| GET | `/api/admin/analytics/reports/similar-users` | 相似用户画像 |
| GET | `/api/admin/tickets` | 工单列表 (支持筛选) |
| GET | `/api/admin/tickets/{id}` | 工单详情 |
| PATCH | `/api/admin/tickets/{id}/assign` | 派单 |
| GET | `/api/admin/employees` | 员工列表 |
| POST | `/api/admin/employees` | 新增员工 |
| GET | `/api/admin/employees/{id}` | 员工详情 |
| PATCH | `/api/admin/employees/{id}` | 编辑员工 |
| DELETE | `/api/admin/employees/{id}` | 删除员工 |
| GET | `/api/admin/feedback/list` | 反馈列表 |
| GET | `/api/admin/feedback/{id}` | 反馈详情 |
| POST | `/api/admin/feedback/evaluate` | 批量评估 |
| GET | `/api/admin/feedback/report` | 反馈报告 |
| GET | `/api/admin/knowledge/list` | 知识库文档列表 |
| POST | `/api/admin/knowledge/upload` | 上传知识文档 |
| DELETE | `/api/admin/knowledge/{id}` | 删除知识文档 |
| GET | `/api/admin/knowledge/gaps` | 知识缺口统计 |
| POST | `/api/admin/knowledge/reindex` | 全量重建索引 |

---

## 核心设计

### 工单双维度分类

IntentClassifier 一次 LLM 调用同时输出两个维度：

| 维度 | 可选值 |
|------|--------|
| **业务类型** (category) | refund / logistics / account / complaint / product / invoice / other |
| **复杂度** (complexity) | tier1 (FAQ检索) / tier2 (单工具调用) / tier3 (多步Plan&Execute) |

分类器同时返回 `intent` (细粒度意图)、`confidence` (0-1置信度)、`entities` (提取的实体如order_id)，`sentiment` (情感标签)。

### 三级处理管线

```
用户消息 → RouteDispatcher
              ├─ 纯转人工关键词 → 立即转人工
              ├─ 6条件转人工检查 → handoff
              ├─ Tier1 (RAG): 通用FAQ → 混合检索 → LLM回复
              ├─ Tier2 (Tool): 单次操作 → 工具调用 → LLM摘要
              └─ Tier3 (P&E): 多步骤 → Plan & Execute Agent Loop
```

### 6 条件转人工

| # | 条件 | 说明 |
|---|------|------|
| 1 | complaint 检测 | 业务类型为投诉 |
| 2 | 强负面情感 | sentiment == strong_negative |
| 3 | 低置信度 | classifier confidence < 0.6 |
| 4 | 知识库缺口 | RAG 检索 Top-1 相似度 < 0.5 |
| 5 | Agent HANDOFF | tier3 Plan&Execute 生成 transfer_to_human 步骤 |
| 6 | 迭代上限 | Agent Loop iteration >= 10 |

### 混合检索 (Hybrid RAG)

```
查询 → jieba分词 → BM25 (稀疏) ──┐
                                  ├── RRF (k=60) 融合 → Top 5
查询 → text-embedding-v4 (稠密) ──┘
```

### 双层记忆

| 层级 | 存储 | 内容 | TTL |
|------|------|------|-----|
| 短期 | Redis | 对话历史 (最近50条) | 30min |
| 长期 | ChromaDB + MySQL | 用户画像向量 + 消息审计 | 永久 |

### 人工反馈闭环

```
人工客服解决工单
  → Redis 获取完整对话历史
  → LLM-as-Judge 对比评估 (准确性/完整性/友好度/效率)
  → 识别 AI 薄弱类别 → record_knowledge_gap
  → end_session → 持久化用户画像到 ChromaDB
```

### 业务价值指标

| 指标 | 计算方式 |
|------|----------|
| 自动处理率 | AI完全解决的工单 / 总工单 |
| 节省工时 | Σ(人工平均处理时长 - AI实际处理时长) × 自动处理量 |
| 效率提升 | 节省工时 / 人工总工时 × 100% |
| 问题分布 | 7类业务类型 + 3级复杂度占比 |
| 重复率 | 同客户24h内同类别重复提问 / 总提问数 |

### 数据流 (完整请求处理链路)

```
POST /api/chat/stream (SSE)
  → RouteDispatcher.dispatch()
    → 纯转人工检查 (is_pure_handoff)
    → MemoryManager.load_session() → Redis短期记忆 + ChromaDB用户画像
    → classify() + analyze_sentiment() → LLM 双维度分类 + 情感
    → MemoryManager.save_message() → Redis + MySQL 双写
    → should_handoff() → 6条件判断
    → 路由:
      tier1 → HybridRetriever (BM25+ChromaDB RRF) → 模板渲染 → LLM回复
      tier2 → Intent→Tool映射 → LLM+tool_call → 工具执行 → LLM摘要
      tier3 → Plan & Execute (plan→executor↻check→summarize)
    → SSE事件流: thinking → tool_call* → message/handoff/done
```

---

## 测试

```bash
cd backend
python -m pytest tests/ -v    # 全部 141 个用例
```

测试覆盖 5 个文件，涵盖单元测试、组件测试、集成测试和端到端测试。详细说明见 [测试技术文档](backend/docs/test_documentation.md)。

---

## 数据库表

| 表 | 说明 |
|----|------|
| `employees` | 员工 (id/name/role/status/current_load/max_load) |
| `customers` | 客户 (id/name/phone/metadata) |
| `conversations` | 会话 (customer_id/session_id/status/channel) |
| `messages` | 消息 (conversation_id/role/content/tool_calls/metadata) |
| `service_tickets` | 工单 (category/complexity/sentiment/status/assigned_agent/resolution_type) |
| `knowledge_docs` | 知识文档 |
| `human_feedback` | 人工反馈 (scores JSON/knowledge_gaps/improvement_actions) |
| `knowledge_gaps` | 知识缺口 (query/category/frequency/max_similarity/status) |
