# AI 智能客服项目 —— 技术栈与参考项目汇总

## 一、技术栈总览（含具体版本）

### 1. 核心语言与运行环境
| 组件 | 版本 | 说明 |
|------|------|------|
| **Python** | **3.11 / 3.12** | 推荐 3.11+（LangChain 部分新包要求 3.11+ 类型特性） |
| **Poetry** / **pip** | 最新稳定版 | 包管理与依赖锁定 |

### 2. AI Agent 框架
| 包名 | 版本 | 说明 |
|------|------|------|
| **langgraph** | **0.6.9** | LangGraph 核心，构建有状态、多步骤 Agent 工作流 |
| **langgraph-prebuilt** | **1.0.4** | 提供 `create_react_agent` 等高级 API，快速搭建 ReAct Agent |
| **langchain** | **1.3.1** | LangChain 主包（MIT 协议） |
| **langchain-core** | **1.4.0** | 核心抽象（BaseMessage, Tool, Runnable 等） |
| **langchain-openai** | ≥0.3.0 | OpenAI / 兼容接口的 LLM 适配器 |
| **langchain-community** | ≥0.4.0 | 社区向量库、文档加载器等集成 |

> **Agent 模式选型**：需求要求 ReAct 或 Plan/Execute 均可，推荐如下策略：
> - **简单/中等工单**：不走 Agent，直接 retrieval → template → single LLM call / single function call
> - **复杂工单**：使用 **ReAct Agent**（`create_react_agent`）适合交互式、需多次工具调用的场景；或 **Plan-and-Execute** 适合步骤明确的确定性任务（如退货流程）。可在 Agent 初始化时根据工单类型动态选择，也可以统一用 ReAct + 工具集来覆盖。

### 3. 向量数据库
| 组件 | 版本 | 说明 |
|------|------|------|
| **chromadb** | **1.5.9** | 嵌入式模式（`PersistentClient`）用于本地开发；C/S 模式（`HttpClient`）用于生产 |
| **chromadb-client** | **1.5.3** | 仅 HTTP 客户端，连接远程 Chroma 服务 |

- ChromaDB 核心为 **Go** 编写，Python 端通过 gRPC 通信；存储层使用 SQLite + DuckDB
- 安装方式：`pip install chromadb`（嵌入式）或 `pip install chromadb-client`（C/S 客户端）

### 4. 关系数据库
| 组件 | 版本 | 说明 |
|------|------|------|
| **MySQL** | **8.0+** | 存储工单、用户、订单、操作日志等结构化业务数据 |
| **mysql-connector-python** | **9.1.0+** | Oracle 官方 MySQL Python 驱动；或使用 **PyMySQL** |
| **SQLAlchemy** | **2.0+** | ORM 框架，统一数据库操作 |

### 5. 短期记忆（会话状态）
| 组件 | 版本 | 说明 |
|------|------|------|
| **Redis** | **7.2.0**（稳定）/ **8.0.0**（最新） | 存放会话上下文、对话历史、Agent 中间状态 |
| **redis-py** | **7.2.0** / **8.0.0** | Redis Python 客户端；推荐 `pip install redis[hiredis]` 启用 C 解析器加速 |

- Redis 8.0.0 默认启用 RESP3 协议，返回更丰富的原生类型；如需兼容老代码可设 `protocol=2`
- 用途：按 session_id 存储最近 N 轮对话、Agent checkpoint 状态、人工等待队列

### 6. Web 服务框架
| 组件 | 版本 | 说明 |
|------|------|------|
| **FastAPI** | **0.136.3** | 高性能异步 Web 框架 |
| **Pydantic** | **v2.x** | 请求/响应数据校验（FastAPI 0.128.0+ 已移除 v1 支持） |
| **uvicorn** | **0.34+** | ASGI 服务器 |
| **SSE** (Server-Sent Events) | — | 流式输出 Agent 思考/回复过程给前端 |

### 7. 混合检索（RAG）
| 组件 | 说明 |
|------|------|
| **Embedding 模型** | **text-embedding-3-small**（OpenAI）/ **bge-large-zh-v1.5**（本地部署） |
| **稀疏检索** | **BM25**（rank-bm25 库），对关键词精确匹配（订单号、政策编号等） |
| **稠密检索** | 向量语义检索（ChromaDB + embedding） |
| **混合融合** | **RRF**（Reciprocal Rank Fusion）将 BM25 + 向量检索结果合并排序 |
| **重排序** | 可选 **Cohere Rerank** / **BGE-Reranker** 对融合结果精排 |
| **文档切分** | **LangChain RecursiveCharacterTextSplitter**，chunk_size=500~1000，chunk_overlap=100 |

### 8. LLM
| 模型 | 用途 |
|------|------|
| **Claude Sonnet 4.6 / Opus 4.7** | 主力推理模型（复杂工单 Agent 决策、意图分类） |
| **GPT-4o / GPT-4.1** | 备选模型 |
| **DeepSeek-V3** | 高性价比替代方案 |
| **本地模型** (Ollama / vLLM) | 数据不出域场景 |

---

## 二、架构设计要点

### 2.1 工单三级分类与路由

```
用户提问 → 意图分类器（1次 LLM Call）
  ├── 类型1: 简单工单（订单状态查询、退换政策、FAQ）
  │     └── Embedding检索 → 模板填充 → 1次LLM生成 → 返回
  │
  ├── 类型2: 中等复杂度（修改地址、退货申请、发票重开）
  │     └── Single Function Calling → 业务API调用 → LLM总结 → 返回
  │
  └── 类型3: 复杂场景（多步骤操作、需要反复确认）
        └── Agent Loop（ReAct / Plan-Execute）
              ├── 工具调用 → 观察结果 → 继续/完成
              ├── 多次循环直到任务完成
              └── 判断无法处理 → 转人工
```

### 2.2 记忆模块设计

| 记忆类型 | 存储位置 | TTL | 内容 |
|---------|---------|-----|------|
| **短期记忆** | Redis | 30min（会话结束自动过期） | 当前对话历史、Agent 中间状态、待确认操作 |
| **长期记忆** | ChromaDB | 永久 | 用户画像向量（偏好、历史问题摘要）、跨会话知识 |

- 短期记忆：每次对话轮次追加到 Redis List/Hash，按 `session_id:{id}:history` 存储
- 长期记忆：会话结束后异步将摘要 embed 存入 ChromaDB，下次用户来访时检索相关历史

### 2.3 转人工机制
- Agent 内部设定 `max_iterations`，超出仍未解决 → 自动转人工
- 用户随时输入 "转人工" / "人工客服" 等关键词 → 直接转入等待队列
- 转人工时自动生成工单摘要（包含对话历史、Agent 已执行操作、未解决问题）

---

## 三、GitHub 相似项目参考

### 项目1：langgraph-customer-support-automation
- **地址**：https://github.com/mohsinsheikhani/langgraph-customer-support-automation
- **技术栈**：LangGraph + FastAPI + Pinecone + Gmail API + AWS CDK + MCP Server
- **亮点**：企业级邮件客服自动化，多 Agent 协作，完整 AWS 部署方案
- **借鉴点**：Agent 工作流设计、邮件渠道接入、工单状态管理

### 项目2：langgraph_multi-agent-rag-customer-support（⭐ 推荐）
- **地址**：https://github.com/liangdabiao/langgraph_multi-agent-rag-customer-support
- **技术栈**：Python 3.12 + LangGraph + LangChain + OpenAI + Docker
- **亮点**：
  - 多智能体架构（主路由器 + 专业助手）
  - 安全护栏（越狱防护 + 相关性检查）
  - **Human-in-the-Loop** 人工审核节点
  - WooCommerce 商城集成（商品/订单/表单查询）
- **借鉴点**：意图分类与路由策略、安全护栏、人工审核流程

### 项目3：langgraph-email-automation（⭐ 213）
- **地址**：https://github.com/kaymen99/langgraph-email-automation
- **技术栈**：LangGraph + LangServe(FastAPI) + Groq/Gemini + Gmail API
- **亮点**：邮件自动分类（投诉/咨询/反馈/无关）→ RAG → 生成回复 → AI 质检
- **借鉴点**：意图分类 Prompt 设计、RAG 回复生成 + 质检流水线

### 项目4：agentic-crm-support（⭐ 最新活跃）
- **地址**：https://github.com/iam4tart/agentic-crm-support
- **技术栈**：LangGraph + **ChromaDB** + FastAPI + Gradio + JIRA API + HuggingFace
- **亮点**：
  - Plan → Execute → Evaluate 自我批判工作流
  - 自动化数据摄取 + 结构化 RAG
  - 质量阈值门控（faithfulness ≥ 0.7, relevance ≥ 0.7）
- **借鉴点**：ChromaDB 集成方式、自我批判评估、JIRA 工单回写

### 项目5：customer-support-agent（⭐ 入门首选）
- **地址**：https://github.com/baibai-awd/customer-support-agent
- **技术栈**：FastAPI + LangGraph ≥0.2.0 + Pydantic + SQLite + SSE 流式
- **亮点**：
  - 四阶段流水线：`classify → retrieve → draft → evaluate`
  - 工单分类（退款/物流/账号/商品/投诉/发票）
  - 转人工判断 + 业务回写
  - 可量化指标（节省工时/自动处理率/高风险工单）
- **借鉴点**：直接对应需求的分类-检索-生成-评估流水线

### 项目6：GustoBot（⭐ 322）
- **地址**：https://github.com/skygazer42/GustoBot
- **技术栈**：LangGraph + **MySQL**(Text2SQL) + Neo4j(GraphRAG) + Milvus/PostgreSQL + 多模态
- **亮点**：三层架构（Main Router → Multi-Tool Subgraph → Atomic Tools）、双阈值重排序
- **借鉴点**：MySQL Text2SQL 能力、多工具子图架构、混合检索设计

---

## 四、项目结构建议

```
AI_Customer_Service/
├── app/
│   ├── api/                 # FastAPI 路由
│   │   ├── chat.py          # 对话接口（SSE 流式）
│   │   ├── ticket.py        # 工单接口
│   │   └── admin.py         # 管理后台
│   ├── core/
│   │   ├── config.py        # 配置管理
│   │   └── security.py      # 鉴权
│   ├── agent/
│   │   ├── classifier.py    # 意图分类（3级）
│   │   ├── simple_handler.py    # 简单工单处理
│   │   ├── medium_handler.py    # 中等复杂度处理（Single Function Call）
│   │   ├── agent_loop.py        # 复杂场景 Agent Loop
│   │   ├── tools.py             # Agent 工具集
│   │   └── router.py            # 路由分发
│   ├── rag/
│   │   ├── embedding.py     # 文档向量化
│   │   ├── retriever.py     # 混合检索（BM25 + 向量 + RRF）
│   │   └── loader.py        # 知识库文档加载
│   ├── memory/
│   │   ├── short_term.py    # Redis 短期记忆
│   │   └── long_term.py     # ChromaDB 长期记忆
│   ├── models/              # SQLAlchemy ORM 模型
│   │   ├── ticket.py
│   │   ├── user.py
│   │   └── knowledge.py
│   └── schemas/             # Pydantic 请求/响应模型
├── data/
│   └── knowledge/           # 知识库原始文档 (md/txt/pdf)
├── scripts/
│   └── ingest_knowledge.py  # 知识库离线注入脚本
├── docker-compose.yml       # MySQL + Redis + ChromaDB 本地开发环境
├── requirements.txt
└── README.md
```

---

## 五、核心依赖清单（requirements.txt）

```
# AI Framework
langgraph==0.6.9
langgraph-prebuilt==1.0.4
langchain==1.3.1
langchain-core==1.4.0
langchain-openai>=0.3.0
langchain-community>=0.4.0

# Vector Database
chromadb==1.5.9

# Database
sqlalchemy==2.0.36
mysql-connector-python>=9.1.0
# 或 pymysql>=1.1.1

# Cache / Session
redis[hiredis]==7.2.0

# Web Framework
fastapi==0.136.3
uvicorn[standard]==0.34.0
pydantic>=2.0

# Retrieval
rank-bm25>=0.2.2

# Misc
python-dotenv>=1.0
httpx>=0.28
```

---

## 六、主要参考来源

- [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)
- [ChromaDB PyPI](https://pypi.org/project/chromadb/1.5.9/)
- [Redis PyPI](https://pypi.org/project/redis/7.2.0/)
- [FastAPI GitHub Releases](https://github.com/fastapi/fastapi/releases)
- [langgraph-customer-support-automation](https://github.com/mohsinsheikhani/langgraph-customer-support-automation)
- [langgraph_multi-agent-rag-customer-support](https://github.com/liangdabiao/langgraph_multi-agent-rag-customer-support)
- [langgraph-email-automation](https://github.com/kaymen99/langgraph-email-automation)
- [agentic-crm-support](https://github.com/iam4tart/agentic-crm-support)
- [customer-support-agent](https://github.com/baibai-awd/customer-support-agent)
- [GustoBot](https://github.com/skygazer42/GustoBot)
- [Building AI Agents for Customer Support Using LangGraph + ChromaDB](https://www.superteams.ai/blog/building-ai-agents-for-customer-support-using-langgraph-llama-3-1-and-chromadb)
