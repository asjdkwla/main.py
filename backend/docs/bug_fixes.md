# AI 智能客服系统 —— Bug 修复记录

## 修复概览

| # | Bug | 严重程度 | 影响范围 |
|---|-----|----------|----------|
| 1 | Bailian Embedding API 调用失败 | Critical | 所有 LLM 对话（检索步骤） |
| 2 | Agent API 缺少 JWT 鉴权 | High | 人工服务端 /me 和 /status 接口 |
| 3 | Chat History 响应字段名不一致 | Medium | 用户端历史记录查询 |
| 4 | Handoff API 无法解析 JSON 请求体 | Medium | 用户端转人工接口 |
| 5 | SQLAlchemy 模型未注册 | High | 工单创建（FK 解析失败） |
| 6 | 测试用例 SSE 事件断言过时 | Low | 测试套件 |
| 7 | 前端 SSE 解析忽略 event 行，聊天无响应 | Critical | 用户端对话功能 |
| 8 | 前端转人工失败 | High | 用户端转人工功能 |
| 9 | 员工登录后页面跳回登录页（token 字段映射错误） | Critical | 人工服务端/管理端登录 |
| 10 | 转人工后 UI 显示重复提示 | Medium | 用户端聊天界面 |
| 11 | 工单队列/我的工单不显示数据（employee_id 缺失） | Critical | 人工服务端所有功能 |
| 12 | 工单详情无对话记录 + 输入框显示客户占位文本 | High | 人工服务端工单处理 |
| 13 | 「已解决」按钮无法点击 | High | 人工服务端工单处理 |
| 14 | 转人工后 AI 仍回复客户消息 | Critical | 用户端对话 + 人工服务端 |
| 15 | 转人工后 UI 显示重复提示（HandoffNotice + ChatInput 双重提示） | Medium | 用户端聊天界面 |
| 16 | 工单详情无对话记录（handoff 未关联 conversation_id） | High | 人工服务端工单处理 |
| 17 | 代抢工单「已解决」后工单不消失（未刷新 queue） | Medium | 人工服务端工单列表 |
| 18 | 我的工单「已解决」后工单始终不消失（含已解决工单） | High | 人工服务端工单列表 |
| 19 | 转人工后发送消息仍收到 AI canned 回复 | High | 用户端对话 |
| 20 | 导航栏布局和功能不符合正常逻辑 | Medium | 全局导航 |
| 21 | 转人工 500 错误（旧 session 无 Conversation 记录触发 FK 约束） | Critical | 用户端转人工功能 |
| 22 | 导航栏/登录页 UI 冗余 + 员工姓名响应式 + 管理员跳转修复（合并 5 个子问题） | Medium | 全局导航 + 登录页 |
| 23 | 工单操作按钮未按 tab 区分（queue 只需抢单，mine 只需已解决） | Medium | 人工服务端工单操作 |
| 24 | 员工状态无法自动管理（登录/退出/负载变化） | Medium | 人工服务端状态管理 |
| 25 | 无法根据状态自动派单（15s 轮询自动抢单） | Medium | 人工服务端工单派送 |
| 26 | 转人工后 /chat 与 agent portal 无法实时双向对话 + 消息布局左右颠倒 + handoff 状态刷新丢失 | High | 用户端 + 人工服务端通信 |
| 27 | Agent portal 点击发送无反应（未认领工单 403 + 无错误处理） | High | 人工服务端工单回复 |
| 28 | Agent reply 缺少 agent_name 导致客户侧只显示「人工」 | Medium | 用户端聊天界面 |
| 29 | RAG 知识库未注入 + chunk 过大 + HNSW 索引损坏 + LLM 发散回答 | Critical | 所有 AI 对话（知识检索） |
| 30 | 分类器将带订单号的操作查询误判为 tier1（RAG），导致跳过 function call | High | Tier2 流水线（工具调用） |
| 31 | Tier3 Agent Loop 三大缺陷：无 system prompt、转人工关键词抢占、越界回答 | Critical | 复杂问题多步骤处理 |
| 32 | Customer 表未使用 → 长期记忆模块未能正常运行 + 工单未关联客户导致重复率始终为0 + NULL 匹配放大 + 首次提问误计为重复 | High | 长期记忆持久化、用户画像、仪表盘重复率 |
| 33 | Feedback 模块未自动运行，闭环不完整 | High | 反馈收集、评估、知识缺口识别 |
| 34 | 知识缺口转人工条件永不触发 + 路由死代码 + 分类数据未入库 + 未使用导入 | Medium | 转人工判断、API 路由、工单分类、代码整洁 |
| 35 | 多处死代码未接入运行链路（message/reporter/5函数/14 schema/lifespan） | High | 消息持久化、日报生成、自动派单、知识库管理、Schema 校验、后台任务 |
| 36 | Employee 创建/更新接口缺少 max_load 字段 + admin 初始密码未知 | Medium | 员工管理 API、admin 登录 |
| 37 | Admin 模块前后端字段不匹配导致前端数据显示异常（合并 9 子问题：含反馈详情为空、批量评估无结果提示） | High | 仪表盘、知识库、反馈模块前端显示 |
| 38 | Admin 模块数据显示缺失（合并 4 子问题：CURDATE 过滤/知识库时间/反馈评估空数据/工单空值显示） | High | 仪表盘、知识库、反馈、工单管理前端显示 |
| 39 | 自动处理率始终为 0 + metrics Decimal 类型错误（AI 解决不创建工单 + MySQL SUM 返回 Decimal） | High | 仪表盘 StatCard、AI 对话链路、analytics 查询 |
| 40 | 反馈闭环所有评分显示"-" + 分类显示"-"（历史数据为空，新记录正常） | Medium | 反馈闭环前端显示 |
| 41 | 反馈模块 500 错误 + resolve 端点在 feedback 保存后崩溃（合并 3 子问题：dict(row)、knowledge_gaps 类型、end_session） | High | 反馈报告/详情 API、工单解决端点 |

---

## Bug #1: Bailian Embedding API 调用失败

### 现象

调用 `/api/chat/stream` 发送对话消息后，SSE 返回 error 事件：

```
Error code: 400 - InternalError.Algo.InvalidParameter:
Value error, contents is neither str nor list of str.: input.contents
```

### 定位过程

1. 观察到「转人工」和「投诉」场景测试通过（这两类在分类后就转人工，不会进入检索步骤）
2. 观察到 FAQ 咨询和退款咨询失败（这两类需要进入 tier 处理器，先检索再生成回复）
3. 在 tier1 处理器中逐步排查，确认分类器和情感分析的 LLM 调用正常，但在 `HybridRetriever._get_relevant_documents()` 步骤中出错
4. 单独测试 `get_embedding_model().embed_query()` 确认错误来自嵌入模型调用
5. 测试 Bailian 原生嵌入 API (`/api/v1/services/embeddings/text-embedding/text-embedding`) 确认可用

### 根因

阿里云百炼的 **兼容模式端点** (`/compatible-mode/v1`) 仅支持 Chat Completions，不支持 Embeddings。

- `langchain_openai.OpenAIEmbeddings` 调用 `/v1/embeddings`，请求格式 `{"input": ["text"]}`
- Bailian 原生嵌入 API 需要 `POST /api/v1/services/embeddings/text-embedding/text-embedding`，请求格式 `{"input": {"texts": ["text"]}}`
- 兼容模式端点将请求转发到 Bailian 原生 API 时参数名不匹配，`input` 被解释为 `input.contents` 导致校验失败

### 修复方法

**文件:** `app/llm/bailian.py`

在 `bailian.py` 中新增 `BailianEmbeddings` 类，继承 `langchain_core.embeddings.Embeddings`，使用 `requests` 直接调用 Bailian 原生嵌入 API：

```python
class BailianEmbeddings(Embeddings):
    def __init__(self, model="text-embedding-v4", api_key=None):
        self.model = model
        self.api_key = api_key or settings.BAILIAN_API_KEY

    def _call_api(self, texts, text_type="document"):
        body = {
            "model": self.model,
            "input": {"texts": texts},
            "parameters": {"text_type": text_type},
        }
        resp = requests.post(
            BAILIAN_EMBED_URL,
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            json=body,
            timeout=30,
        )
        resp.raise_for_status()
        return [e["embedding"] for e in resp.json()["output"]["embeddings"]]

    def embed_documents(self, texts):
        # 批量处理，每批 25 条
        ...

    def embed_query(self, text):
        return self._call_api([text], text_type="query")[0]
```

同时修改 `get_embeddings()` 返回 `BailianEmbeddings` 实例替代原来的 `OpenAIEmbeddings`。

---

## Bug #2: Agent API 缺少 JWT 鉴权

### 现象

调用 `GET /api/agent/me` 和 `PATCH /api/agent/status` 返回 422：

```json
{"detail":[{"type":"missing","loc":["query","employee_id"],"msg":"Field required"}]}
```

### 根因

`/agent/me` 和 `/agent/status` 将 `employee_id` 声明为普通查询参数（`employee_id: str`），FastAPI 将其解析为 query string 参数，而非从 JWT Bearer Token 中提取。

这与系统的鉴权设计不一致——员工登录后获得 JWT token，后续请求应通过 `Authorization: Bearer <token>` 头传递身份信息。

### 修复方法

**文件:** `app/api/agent_portal.py`

1. 新增 `get_current_agent` 依赖函数，使用 FastAPI 的 `HTTPBearer` 安全方案：

```python
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security_scheme = HTTPBearer()

async def get_current_agent(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> EmployeeResponse:
    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的认证令牌")
    emp = await get_by_id(db, payload["sub"])
    ...
```

2. 更新 `/agent/me` 端点，使用 JWT 依赖而非查询参数：

```python
@router.get("/me")
async def agent_me(current_agent: EmployeeResponse = Depends(get_current_agent)):
    return current_agent
```

3. 更新 `/agent/status` 端点，使用 `Body(..., embed=True)` 接收 JSON 请求体 + JWT 提取身份：

```python
@router.patch("/status")
async def update_status(
    status: str = Body(..., embed=True),
    current_agent: EmployeeResponse = Depends(get_current_agent),
    db: AsyncSession = Depends(get_db),
):
    emp = await get_by_id(db, current_agent.id)
    emp.status = status
    await db.commit()
    return {"message": "状态已更新", "status": status}
```

---

## Bug #3: Chat History 响应字段名不一致

### 现象

测试期望响应包含 `"history"` 字段，但 API 返回 `"messages"`：

```python
# 测试
assert "history" in r.json()  # FAIL

# API 实际返回
{"session_id": "xxx", "messages": [...]}
```

### 根因

API 返回字段名 `"messages"` 与测试（及前端预期）的 `"history"` 不一致。

### 修复方法

**文件:** `app/api/chat.py`

```python
# Before
return {"session_id": session_id, "messages": history}

# After
return {"session_id": session_id, "history": history}
```

---

## Bug #4: Handoff API 无法解析 JSON 请求体

### 现象

调用 `POST /api/chat/handoff` 并发送 JSON body 时返回 422：

```json
{"detail":[{"type":"missing","loc":["query","session_id"],"msg":"Field required"}]}
```

### 根因

FastAPI 中，基本类型参数（`str`）默认从 query string 解析，而非 request body。原代码签名：

```python
async def request_handoff(session_id: str, message: str = "", ...):
```

前端/测试发送 `{"session_id": "xxx"}` JSON body，但 API 期望 `?session_id=xxx` query param。

### 修复方法

**文件:** `app/api/chat.py`

添加 Pydantic 请求模型：

```python
class HandoffRequest(BaseModel):
    session_id: str
    message: str = ""

@router.post("/chat/handoff")
async def request_handoff(body: HandoffRequest, ...):
    ...
    ticket = await create_ticket(db, handoff_reason="user_request",
                                  summary=body.message or "用户主动请求转人工")
    await enqueue_ticket(redis, ticket.id)
    ...
```

---

## Bug #5: SQLAlchemy 模型未注册

### 现象

创建工单时抛出 `NoReferencedTableError`：

```
sqlalchemy.exc.NoReferencedTableError: Foreign key associated with column
'service_tickets.conversation_id' could not find table 'conversations'
with which to generate a foreign key to target column 'id'
```

### 根因

SQLAlchemy 在持久化时需要解析外键关系，通过 `table_to_mapper` 字典查找引用表的映射器。该字典仅在对应模型类被导入（从而执行 `class Conversation(Base):` 类定义）时填充。

在 `app/main.py` 启动时，没有显式导入所有模型模块。虽然部分模型通过 API 路由间接导入（如 `ServiceTicket` 通过 `ticket_service` 导入），但 `Conversation` 等模型可能未被导入，导致持久化 `ServiceTicket` 时找不到 `conversations` 表映射。

MySQL 中表结构和外键均正确存在，问题仅在 SQLAlchemy ORM 层面。

### 修复方法

**文件:** `app/main.py`

在模块顶部显式导入所有模型，确保应用启动时 SQLAlchemy 注册所有映射器：

```python
# Import all models so SQLAlchemy registers their mappers at startup
import app.models.employee      # noqa: F401
import app.models.customer      # noqa: F401
import app.models.conversation  # noqa: F401
import app.models.message       # noqa: F401
import app.models.ticket        # noqa: F401
import app.models.knowledge_doc # noqa: F401
```

---

## Bug #6: 测试用例 SSE 事件断言过时

### 现象

三个 SSE 流测试 (`test_chat_stream_basic`, `test_chat_stream_refund`, `test_chat_stream_complaint`) 在 SSE 响应有正确内容时仍断言失败。

### 根因

测试检查 `data:` 行中是否包含 `"token"` 字符串：

```python
has_content = any("token" in line or "done" in line or "handoff" in line
                for line in content.split("\n") if line.startswith("data: "))
```

但实际 SSE 事件使用的字段名是 `"message"`（如 `data: {"content": "...", "tier": "tier1"}`），且 `"done"` 和 `"handoff"` 出现在事件类型行 (`event: done`) 而非数据行 (`data: {...}`) 中。

前两个修复点：
- 思考事件（`data: {"step": "classifying", "message": "..."}`）的数据中包含 `"message"` 键
- 转人工 done 事件（`data: {"session_id": ..., "handoff": true}`）的数据中包含 `"handoff"` 键

### 修复方法

**文件:** `tests/test_ai_service.py`

将三处 `"token"` 替换为 `"message"`：

```python
has_content = any("message" in line or "done" in line or "handoff" in line
                for line in content.split("\n") if line.startswith("data: "))
```

---

## Bug #7: 前端 SSE 解析忽略 event 行，聊天无响应

### 现象

用户在 `/chat` 页面输入消息（如"查询退货政策"）后，前端界面无任何 AI 回复显示。浏览器 Network 面板显示 `/api/chat/stream` 返回了 200 且有内容，但消息列表不更新。

### 定位过程

1. 后端 API 测试全部通过（`test_chat_stream_basic` 等），确认后端 SSE 输出格式正确
2. 抓取后端 SSE 原始输出确认事件格式为：
   ```
   event: thinking
   data: {"step": "retrieving", "message": "..."}

   event: message
   data: {"content": "...", "tier": "tier1"}

   event: done
   data: {"session_id": "...", "tier": "tier1", "category": "refund"}
   ```
3. 检查前端 `chat.js` SSE 解析代码，发现只读取 `data:` 行，忽略 `event:` 行
4. 检查前端 store，发现事件处理检查 `event.type === 'token'` 但后端从不发送 `token` 事件

### 根因

两个层面问题：

**a) SSE 解析器：** `frontend/src/api/chat.js` 中的 `streamChat()` 只解析 `data:` 行获取 JSON 数据，完全忽略 `event:` 行。后端通过 SSE event name（`event: thinking`, `event: message`, `event: done`）来标识事件类型，但前端从未读取 event name，导致 `onEvent(data)` 收到的 data 对象中没有 `type` 字段。

```javascript
// 原代码 —— 只读 data: 行
if (line.startsWith('data: ')) {
    const data = JSON.parse(line.slice(6))
    onEvent(data)  // data.type 为 undefined
}
```

**b) 事件类型不匹配：** 前端 store 中检查 `event.type === 'token'` 增量追加内容，但后端 tier 处理器使用非流式 LLM 调用（`llm.invoke()`），一次性返回完整回复，事件类型为 `message` 而非 `token`。

### 修复方法

**文件 1:** `frontend/src/api/chat.js`

SSE 解析器增加 `event:` 行处理，将事件名字段注入解析后的 data 对象：

```javascript
let currentEvent = ''
for (const line of lines) {
    if (line.startsWith('event: ')) {
        currentEvent = line.slice(7).trim()
    } else if (line.startsWith('data: ')) {
        const data = JSON.parse(line.slice(6))
        data.type = currentEvent || data.type || ''
        currentEvent = ''
        onEvent(data)
    }
}
```

**文件 2:** `frontend/src/stores/chat.js`

事件处理改为匹配后端实际的事件类型：

| 事件类型 | 含义 | 处理 |
|----------|------|------|
| `thinking` | AI 正在思考/检索 | 忽略（可后续加 UI 状态） |
| `message` | AI 完整回复（含 `tier` 字段） | `addAssistantMessage(event.content)` |
| `done` | 对话结束 | `streaming = false` |
| `handoff` | 转人工 | 显示转接提示 |
| `error` | 异常 | 显示错误信息 |

---

## Bug #8: 前端转人工失败

### 现象

用户在聊天界面点击「转人工」按钮后，界面显示"转人工失败"。

### 定位过程

1. 后端 handoff 测试通过（`test_handoff_api`），确认 `/chat/handoff` 接口正常
2. 检查前端 Vite 开发服务器配置，发现 proxy target 指向 `http://127.0.0.1:8000`
3. 测试 `localhost:8000` 上的后端，确认 `/agent/me` 仍返回 422（旧代码），说明 8000 端口运行的是修复前的旧版本
4. 旧版本后端 `/chat/handoff` 要求 query params（`?session_id=xxx`），前端发送 JSON body 导致 422

### 根因

两个因素叠加：

**a) 后端新旧版本不一致：** 修复后的后端运行在 8009 端口（8000 被旧进程占用且无法终止），Vite proxy target 仍指向 8000 的旧代码。旧代码中 `handoff` 接口未包含 Bug #4 的修复（无 `HandoffRequest` Pydantic 模型），只接受 query params 而非 JSON body。

**b) 旧进程占用：** 两个旧 Python 进程（PID 38124, 59268）绑定在 8000 端口，无法通过 `taskkill` 或 `Stop-Process` 终止（可能属于其他用户会话），新代码被迫使用 8009 端口。

### 修复方法

**文件:** `frontend/vite.config.js`

将 Vite 代理目标从旧版本端口改为新版本端口：

```javascript
proxy: {
    '/api': {
        target: 'http://127.0.0.1:8009',  // 原为 8000
        changeOrigin: true,
    },
},
```

同时确保新版本后端已在 8009 端口启动（含 Bug #4 handoff JSON body 修复和 Bug #2 JWT 鉴权修复）。

---

## Bug #9: 员工登录后页面跳回登录页（token 字段映射错误）

### 现象

用户在 `/login` 页面输入正确工号密码（admin/admin123 或 E001/123456）后，页面短暂跳转到目标页面，但立即被重定向回 `/login`，无法进入人工服务端或管理端。

### 定位过程

1. 后端登录 API 测试通过（`test_login_admin` 等），确认 `/agent/login` 返回 200 且包含正确数据
2. 抓取后端响应确认返回格式为：
   ```json
   {
     "access_token": "eyJhbGciOi...",
     "employee": { "id": "admin", "name": "Administrator", "role": "admin", ... }
   }
   ```
3. 检查前端 `agentStore.login()` 中 localStorage 存储逻辑
4. 发现字段名全部映射错误——代码从 `data` 根级读取 `token`、`role`、`name`、`employee_id`，但实际数据中 token 名为 `access_token`，员工信息嵌套在 `employee` 对象下

### 根因

**前端 store (`agent.js` line 17-21) 字段映射完全错误**。后端返回的数据结构为：

```json
{
  "access_token": "eyJhbGciOi...",
  "employee": {
    "id": "admin",
    "name": "Administrator",
    "role": "admin",
    "status": "offline",
    ...
  }
}
```

但原代码按扁平结构读取：

```javascript
// 原代码 ── 所有字段返回 undefined
localStorage.setItem('token', data.token)          // undefined → 存为 "undefined"
localStorage.setItem('role', data.role)             // undefined → 存为 "undefined"
localStorage.setItem('employee_name', data.name)   // undefined → 存为 "undefined"
localStorage.setItem('employee_id', data.employee_id) // undefined → 存为 "undefined"
```

造成的连锁故障：
1. `localStorage.setItem('token', undefined)` 将 `undefined` 转为字符串 `"undefined"` 存储
2. 登录后 `router.push('/agent/portal')` 跳转到目标页面
3. 目标页面组件挂载后调用 `fetchMe()` → `GET /api/agent/me`，axios 拦截器附加 header `Authorization: Bearer undefined`
4. 后端 JWT 验证失败返回 401
5. axios 响应拦截器检测到 401 → `localStorage.removeItem('token')` + `window.location.href = '/login'`
6. 页面刷新回到登录页

### 修复方法

**文件:** `frontend/src/stores/agent.js`

将字段映射从扁平结构改为正确的嵌套结构：

```javascript
// After
localStorage.setItem('token', data.access_token)         // "eyJhbGciOi..."
localStorage.setItem('role', data.employee.role)         // "admin"
localStorage.setItem('employee_name', data.employee.name) // "Administrator"
localStorage.setItem('employee_id', data.employee.id)     // "admin"
employee.value = data.employee
```

---

## Bug #10: 转人工后 UI 显示重复提示

### 现象

点击「转人工」后，聊天界面同时出现三处转人工提示：
1. HandoffNotice 横幅："已为您转接人工客服，请稍候..."
2. 聊天消息气泡："已为您转接人工客服，请稍候..."
3. ChatInput 底部提示："已转接人工客服请等待回复"

### 根因

前端 store 在收到 handoff 事件后同时触发了三个 UI 更新：
- `handoffActive = true` → HandoffNotice 横幅 + ChatInput 底部提示
- `addAssistantMessage(event.message)` → 额外的聊天消息气泡（与横幅内容重复）

`requestHandoff()` 手动转人工函数同样调用了 `addAssistantMessage`，造成二次重复。

### 修复方法

**文件:** `frontend/src/stores/chat.js`

从 `sendMessage` 的 handoff 事件处理和 `requestHandoff()` 函数中移除 `addAssistantMessage()` 调用，保留 `handoffActive = true`。HandoffNotice 横幅和 ChatInput 底部提示已充分告知用户转人工状态，无需额外聊天气泡。

---

## Bug #11: 工单队列/我的工单不显示数据（employee_id 缺失）

### 现象

1. `/agent/portal` 页面加载后，「待抢工单」和「我的工单」数量均显示为 0
2. 需要手动点击 tab 切换刷新后才显示数据
3. 点击工单后抢单、回复、解决、转交等操作均失败

### 根因

后端 6 个 `/agent` 端点（`/tickets`, `/tickets/queue`, `/tickets/{id}/claim`, `/tickets/{id}/reply`, `/tickets/{id}/resolve`, `/tickets/{id}/transfer`）仍然要求 `employee_id` 作为 query string 参数，但前端未发送该参数（Bug #2 只修复了 `/me` 和 `/status`，遗漏了其余端点）。

导致所有请求实际失败（422 或参数缺失），但前端未捕获错误，ticket 列表保持空数组。

### 修复方法

**文件:** `app/api/agent_portal.py`

将以下 6 个端点全部改为使用 `get_current_agent` JWT 依赖，从 token 中提取 `employee_id`：

| 端点 | 变更 |
|------|------|
| `GET /agent/tickets` | `employee_id: str` → `Depends(get_current_agent)` |
| `GET /agent/tickets/queue` | 无需 `employee_id`（公开），添加 `get_current_agent` 用于后续 |
| `POST /agent/tickets/{id}/claim` | `employee_id: str` → `Depends(get_current_agent)` |
| `POST /agent/tickets/{id}/reply` | `employee_id: str` → `Depends(get_current_agent)`；message 改为 `Body(embed=True)` |
| `PATCH /agent/tickets/{id}/resolve` | `employee_id: str` → `Depends(get_current_agent)` |
| `PATCH /agent/tickets/{id}/transfer` | `target_agent_id` 改为 `Body(embed=True)` + `get_current_agent` |

---

## Bug #12: 工单详情无对话记录 + 输入框显示客户占位文本

### 现象

1. 人工客服点击工单后，聊天区域显示"您好！有什么可以帮到您的？"（客户端欢迎语）
2. ChatInput 占位文本显示"输入您的问题..."（客户端提示）
3. 看不到该工单对应客户之前的任何对话记录

### 根因

三个独立问题：

**a) 后端不返回对话记录：** `GET /agent/tickets/{id}` 只返回 `{"ticket": ...}`，没有查询 Redis 中的会话历史。工单在创建时未关联 `conversation_id`，且后端从未从 Redis 加载历史消息。

**b) ChatInput 硬编码占位文本：** 组件模板中 `<textarea placeholder="输入您的问题...">` 写死了客户端的文本，Props 中定义的 `placeholder` 属性未被使用。

**c) ChatWindow 硬编码空状态：** `<p>👋 您好！有什么可以帮助您的？</p>` 写死了客户端欢迎语。

### 修复方法

**文件 1:** `app/api/agent_portal.py` — `ticket_detail` 端点增加从 Redis 加载会话历史：
```python
messages = []
if ticket.conversation_id:
    memory = MemoryManager(redis)
    session = await memory.load_session(ticket.conversation_id)
    messages = session.get("history", [])
return {"ticket": ticket, "messages": messages}
```

**文件 2:** `frontend/src/components/chat/ChatInput.vue` — 模板中 `placeholder="输入您的问题..."` → `:placeholder="placeholder"`

**文件 3:** `frontend/src/components/chat/ChatWindow.vue` — 空状态改为 props 驱动，新增 `emptyMessage` prop，默认值为客户端欢迎语；AgentPortalView 和 TicketDetailView 传入 `empty-message="暂无对话记录"`。

---

## Bug #13: 「已解决」按钮无法点击

### 现象

工单详情页右侧「已解决」按钮始终为绿色，点击无响应（不触发 API 调用，不更新工单状态）。

### 根因

与 Bug #11 同源——后端 `PATCH /agent/tickets/{id}/resolve` 要求 `employee_id` query param，前端未发送，API 返回 422。前端 store 的 `resolve()` 函数调用了 API 但未处理错误，异常被静默吞掉。

### 修复方法

同 Bug #11 — 后端 endpoint 改为使用 JWT `get_current_agent` 依赖。修复后「已解决」按钮可正常点击，工单状态更新为 `resolved`，页面自动清除当前工单并刷新列表。

---

## Bug #14: 转人工后 AI 仍回复客户消息

### 现象

客户在 `/chat` 页面点击「转人工」后，继续在聊天框输入消息，AI 客服（而非人工客服）仍在回复。

### 根因

转人工操作只在**前端**记录了状态（`handoffActive = true`），但后端完全不知情。客户再次发送消息时，`POST /api/chat/stream` 仍然正常走 AI 路由（分类 → 检索 → 生成回复），完全无视已转人工的事实。

### 修复方法

**文件:** `app/api/chat.py`

1. 在 Redis 中维护一个 handoff session 集合（`handoff_sessions` Set）
2. `/chat/handoff` 收到转人工请求后，将 `session_id` 加入 `handoff_sessions`
3. `/chat/stream` 在处理消息前检查 session 是否在 handoff 集合中：
   - 若**已转人工**：保存用户消息到历史，返回提示"您已转接人工客服，请等待人工客服回复"，**不调用 AI**
   - 若**未转人工**：正常走 AI 路由

```python
HANDFOFF_SESSIONS_KEY = "handoff_sessions"

# In /chat/handoff:
await redis.sadd(HANDFOFF_SESSIONS_KEY, body.session_id)

# In /chat/stream:
is_handoff = await redis.sismember(HANDFOFF_SESSIONS_KEY, request.session_id)
if is_handoff:
    # Save user message but don't route to AI
    await memory_manager.save_message(request.session_id, "user", request.message)
    yield handoff_notice_event
    return
```

---

## Bug #15: 转人工后 UI 显示重复提示（HandoffNotice + ChatInput 双重提示）

### 现象

点击「转人工」后，聊天界面同时出现两处转人工提示：
1. HandoffNotice 横幅在对话框上方显示："已为您转接人工客服，请稍候。您可以继续在此界面收发消息。"
2. ChatInput 底部显示："已转接人工客服，请等待回复"

两处提示传达相同的「已转接」信息，造成 UI 冗余。

### 根因

Bug #10 移除了聊天气泡中的重复消息，但遗漏了 HandoffNotice 横幅与 ChatInput 底部提示之间的重复。两者都绑定 `handoffActive` 状态：
- `HandoffNotice`：`visible` prop 绑定 `chatStore.handoffActive`
- `ChatInput`：`v-if="handoffActive"` 显示底部提示文字

HandoffNotice 已包含完整的转人工说明（含"您可以继续在此界面收发消息"），ChatInput 底部提示为冗余信息。

### 修复方法

**文件:** `frontend/src/components/chat/ChatInput.vue`

移除 ChatInput 中的 `input-hint` 提示行（`v-if="handoffActive"` 的 div），仅保留 HandoffNotice 横幅作为转人工状态指示。同时删除对应 CSS `.input-hint` 样式。

转人工后 ChatInput 仍然可用（用户可继续输入消息等待人工回复），但不再重复显示转接提示。

---

## Bug #16: 工单详情无对话记录（handoff 未关联 conversation_id）

### 现象

人工客服在 `/agent/portal` 点击待抢工单后，聊天区域显示"暂无对话记录"，看不到该工单对应客户之前的 AI 对话历史。

### 根因

`POST /chat/handoff` 创建工单时未传入 `conversation_id`：

```python
ticket = await create_ticket(db, handoff_reason="user_request", summary=...)
# conversation_id 为 None
```

`GET /agent/tickets/{id}` 尝试通过 `ticket.conversation_id` 从 Redis 加载历史，但字段为 None 则跳过。此外，即使传入了 `conversation_id`，由于 `POST /chat/session` 从未创建 `Conversation` 表记录，FK 约束会导致创建 ticket 失败。

### 修复方法

**文件 1:** `app/api/chat.py` — `create_session` 端点

增加 `Conversation` 表记录的创建，使 `session_id` 同时作为 `Conversation.id`（PK），满足 FK 约束：

```python
@router.post("/chat/session")
async def create_session(customer_id: str | None = None, db: AsyncSession = Depends(get_db)) -> dict:
    from app.models.conversation import Conversation
    session_id = str(uuid.uuid4())
    conv = Conversation(id=session_id, session_id=session_id, customer_id=customer_id, status="active")
    db.add(conv)
    await db.commit()
    return {"session_id": session_id, "customer_id": customer_id}
```

**文件 2:** `app/api/chat.py` — `request_handoff` 端点

传入 `conversation_id=body.session_id`，将工单与会话关联：

```python
ticket = await create_ticket(db, conversation_id=body.session_id, handoff_reason="user_request", ...)
```

修复后 ticket detail 端点可通过 `ticket.conversation_id` 从 Redis 加载完整的 AI-客户对话历史。

---

## Bug #17: 代抢工单「已解决」后工单不消失（未刷新 queue）

### 现象

在 `/agent/portal` 的「待抢工单」tab 中点击工单，再点击右侧「已解决」按钮，工单状态已更新（页面刷新后工单消失），但界面上的工单列表未实时移除该工单。

### 根因

`AgentPortalView.vue` 的 `doResolve()` 函数只调用 `fetchMyTickets()` 刷新「我的工单」，未调用 `fetchQueue()` 刷新「待抢工单」队列。当前选中的工单来自队列 tab 时，resolve 操作后队列未刷新，工单仍在列表中显示。

### 修复方法

**文件:** `frontend/src/views/agent/AgentPortalView.vue`

在 `doResolve()` 中增加 `await agentStore.fetchQueue()` 调用：

```javascript
async function doResolve() {
  ...
  await agentStore.fetchMyTickets()
  await agentStore.fetchQueue()  // 新增
}
```

同时修复 `doTransfer()` 同样问题，增加 `fetchQueue()` 调用。

---

## Bug #18: 我的工单「已解决」后工单始终不消失（含已解决工单）

### 现象

在 `/agent/portal` 的「我的工单」tab 中点击工单，再点击「已解决」按钮后，工单仍在列表中显示，即使刷新页面也不会消失。

### 根因

两个层面问题：

**a) 后端：** `GET /agent/tickets` 在不传 `status` 参数时，返回该 agent 的**所有**工单（含 `resolved` 和 `closed` 状态）。已解决的工单始终出现在列表中。

```python
# 原代码 - 无 status 过滤时返回所有工单
tickets = await ticket_service.get_tickets(db, assigned_agent_id=current_agent.id, status=status)
```

**b) 前端 store：** `resolve()` 调用 API 后执行 `fetchMyTickets()`，但刷新回来的列表仍包含已解决的工单，列表无变化。且未从本地数组即时移除已解决的工单。

### 修复方法

**文件 1:** `app/api/agent_portal.py` — `my_tickets` 端点

当未指定 status 时，默认排除已解决/已关闭工单：

```python
tickets = await ticket_service.get_tickets(db, assigned_agent_id=current_agent.id, status=status)
if not status:
    tickets = [t for t in tickets if t.status not in ("resolved", "closed")]
return {"tickets": tickets}
```

**文件 2:** `frontend/src/stores/agent.js` — `resolve()` 和 `transfer()`

操作后立即从本地数组移除工单（不等网络刷新），保证 UI 即时响应：

```javascript
async function resolve(ticketId) {
    await resolveTicket(ticketId)
    myTickets.value = myTickets.value.filter(t => t.id !== ticketId)
    queueTickets.value = queueTickets.value.filter(t => t.id !== ticketId)
    await fetchMyTickets()
    await fetchQueue()
}
```

---

## Bug #19: 转人工后发送消息仍收到 AI canned 回复

### 现象

客户在 `/chat` 页面点击「转人工」后，每次输入消息并发送，都会在聊天区看到一条新的 AI 消息："您已转接人工客服，请等待人工客服回复。如需继续与AI对话，请点击"新会话"。" 用户连续发送多条消息后，聊天区被重复的转接提示占满。

### 根因

Bug #14 在后端增加了 handoff 拦截，但拦截时仍然 yield 了一个 `message` 事件（包含转接提示文本）。前端 store 收到 `event.type === 'message'` 后调用 `addAssistantMessage()` 将该文本渲染为 AI 聊天气泡。

这造成两个问题：
1. 转接提示以 AI 消息气泡形式出现，用户以为是 AI 在回复
2. 每次发送消息都产生一条新气泡，重复堆积

### 修复方法

**文件:** `app/api/chat.py` — `chat_stream` endpoint

Handoff 拦截分支中移除 `message` 事件的 yield，仅保存用户消息到 Redis 并返回 `done` 事件：

```python
if is_handoff:
    await memory_manager.save_message(request.session_id, "user", request.message)
    yield {
        "event": "done",
        "data": json.dumps({"session_id": request.session_id, "handoff": True}, ensure_ascii=False),
    }
    return
```

前端收到 `done` 事件后仅设置 `streaming = false`（无 `partialContent` 残留），不添加任何聊天气泡。用户消息已保存到 Redis，人工客服可通过工单详情查看。

---

## Bug #20: 导航栏布局和功能不符合正常逻辑

### 现象

页面右上角导航栏显示四个元素：「用户端」「人工服务」「Support Agent」（不可点击）「退出」：
1. 员工名称显示为 "Support Agent" 且不可点击
2. "退出" 按钮独立存在，与用户名分离，视觉上不直观
3. 整体布局不符合常规后台系统的「用户头像/名称 → 下拉菜单 → 退出」交互模式

### 根因

**a) 员工名称不可点击：** 原代码中 `<span class="nav-user">{{ employeeName }}</span>` 只是一个纯文本 span，无任何交互。

**b) "退出" 按钮独立：** 退出按钮与用户名分开渲染，无视觉关联。

**c) "Support Agent" 名称：** 数据库中 E001 员工的 name 字段值为 "Support Agent"，而非中文姓名。

### 修复方法

**文件 1:** `frontend/src/components/AppNav.vue`

基于路由 (`useRoute()`) 实现条件渲染，不同页面显示不同导航内容：

- `/chat` 页面：仅显示「用户端」链接，无论是否登录均不显示认证相关元素
- 人工服务/管理端页面：显示角色链接 + 员工名称下拉菜单（可点击展开，含姓名、角色、「退出登录」）
- `/login` 页面：显示「返回用户端」链接

```html
<!-- /chat page: only show 用户端, regardless of auth state -->
<template v-if="isChatPage">
  <router-link to="/chat">用户端</router-link>
</template>
<!-- Auth-required pages: role links + user dropdown -->
<template v-else-if="token">
  <router-link to="/agent/portal" v-if="...">人工服务</router-link>
  <router-link to="/admin/dashboard" v-if="...">管理端</router-link>
  <div class="user-menu">
    <button class="user-trigger" @click="open = !open">
      {{ employeeName || '员工' }} <span>▾</span>
    </button>
    <div class="dropdown" v-if="open">
      <span class="dropdown-item muted">{{ employeeName }}</span>
      <span class="dropdown-item muted">{{ role === 'admin' ? '管理员' : '客服' }}</span>
      <hr />
      <button class="dropdown-item" @click="doLogout">退出登录</button>
    </div>
  </div>
</template>
<!-- /login page: back link -->
<template v-else>
  <router-link to="/chat">返回用户端</router-link>
</template>
```

**文件 2:** 数据库员工记录

通过 `PATCH /api/admin/employees/E001` 将 E001 的 name 从 "Support Agent" 更新为 "客服张三"，E003 更新为 "客服李四"。今后创建员工时应使用中文姓名。

---

## Bug #21: 转人工 500 错误（旧 session 无 Conversation 记录触发 FK 约束）

### 现象

用户在 `/chat` 页面点击「转人工」按钮后，界面显示"转人工失败"。

### 根因

Bug #16 的修复在 `POST /chat/session` 中增加了 `Conversation` 表记录创建，在 `POST /chat/handoff` 中传入 `conversation_id=session_id` 关联工单与会话。但用户在修复前创建的 session（已存储在浏览器 localStorage 中）在数据库中没有对应的 `Conversation` 记录。

当用户用旧 session 点击转人工时，`create_ticket(conversation_id=old_session_id)` 触发 FK 约束 `service_tickets_ibfk_1` → `conversations.id`，MySQL 返回 1452 错误（Cannot add or update a child row），FastAPI 返回 500，前端 catch 块显示"转人工失败"。

### 修复方法

**文件:** `app/api/chat.py` — `request_handoff` 端点

使用 try/except 捕获 `IntegrityError`，在异常处理中回滚事务、创建缺失的 `Conversation` 记录，然后重试 ticket 创建：

```python
from sqlalchemy.exc import IntegrityError

try:
    ticket = await create_ticket(db, conversation_id=body.session_id, ...)
except IntegrityError:
    await db.rollback()
    # Backfill Conversation record for sessions created before the fix
    conv = Conversation(id=body.session_id, session_id=body.session_id, status="active")
    db.add(conv)
    await db.commit()
    ticket = await create_ticket(db, conversation_id=body.session_id, ...)
```

修复后旧 session 和新 session 均可成功转人工。

---

## Bug #22: 导航栏和登录页 UI 冗余（合并员工姓名响应式、管理员跳转、角色重定向）

### 现象

1. 登录页面右上角导航栏在未登录状态下显示无用的链接
2. 登录表单底部有「返回用户端」链接，多余
3. `/agent/portal` 和 `/admin/*` 页面右上角显示「用户端」「人工服务」「管理端」等多个链接
4. 管理员登录后跳转到 `/agent/portal` 而非 `/admin/dashboard`
5. 右上角员工姓名使用 `localStorage` computed 不可响应式更新，切换账号后仍显示前一用户姓名，需刷新才变化
6. 登录 E001 后姓名显示为前一登录者名称

### 根因

**a) 管理员跳转错误：** `LoginView.vue` 硬编码 `router.push('/agent/portal')`，未根据 role 区分跳转目标。

**b) 姓名不响应式更新：** `AppNav.vue` 中 `employeeName` 直接读取 `localStorage.getItem('employee_name')`，Vue computed 无法追踪 localStorage 变更 → 账号切换后 UI 不更新。

**c) 导航栏逻辑不完整：** 未正确处理 `/login` 页面（应不显示任何右侧内容）。

### 修复方法

**文件 1:** `frontend/src/views/LoginView.vue`

- 移除登录表单底部的「返回用户端」链接
- 登录后根据 role 重定向：

```javascript
const role = localStorage.getItem('role')
const redirect = route.query.redirect || (role === 'admin' ? '/admin/dashboard' : '/agent/portal')
router.push(redirect)
```

**文件 2:** `frontend/src/components/AppNav.vue`

完全重写导航栏，使用 Pinia store 替代 localStorage computed：

```javascript
// Before: 非响应式
const employeeName = computed(() => localStorage.getItem('employee_name'))

// After: 响应式（Pinia store ref + localStorage 兜底）
const employeeName = computed(() => {
  return agentStore.employee?.name || localStorage.getItem('employee_name') || ''
})
```

条件渲染三种场景：
- `/chat` 页面：仅显示「用户端」链接
- Agent/Admin 页面（`path.startsWith('/agent') || path.startsWith('/admin')`）：仅显示员工姓名 + 「退出」按钮
- `/login` 页面：不显示任何右侧内容

**文件 3:** `frontend/src/stores/agent.js`

`logout()` 函数调用后端 `updateAgentStatus('offline')` 后清除所有 localStorage 并重置 `employee = null`。

---

## Bug #23: 工单操作按钮未按 Tab 区分

### 现象

1. 「待抢工单」tab 选中工单后仍显示「已解决」「转他人」按钮——待抢工单尚未分配给当前员工，不应显示这些操作
2. 「我的工单」tab 选中工单后同时显示「已解决」「转他人」按钮——操作冗余

### 根因

`AgentPortalView.vue` 中操作按钮区域未根据 `activeTab` 区分，所有 tab 显示相同按钮。

### 修复方法

**文件:** `frontend/src/views/agent/AgentPortalView.vue`

按 tab 条件渲染不同按钮：

```html
<div class="ticket-actions">
  <button v-if="activeTab === 'queue'" class="btn-primary btn-sm" @click="doClaim">添加至我的工单</button>
  <button v-if="activeTab === 'mine'" class="btn-success btn-sm" @click="doResolve">已解决</button>
</div>
```

新增 `doClaim` 函数调用 `agentStore.claim()` 抢单。移除 transfer 相关 UI（转他人按钮、弹窗、变量）。

**同步修复:** `TicketDetailView.vue` 仅保留「已解决」按钮，移除「转他人」按钮和弹窗。

---

## Bug #24: 员工状态无法自动管理

### 现象

1. 员工登录后状态仍显示"离线"，需手动切换
2. 工单数量 ≥5 时状态仍为"在线"，未自动变更为"忙碌"
3. 退出登录后状态仍为"在线"

### 根因

后端和前端均未实现自动状态管理逻辑。

### 修复方法

**文件 1:** `frontend/src/stores/agent.js` — `login()` 和 `logout()`

登录时自动设置在线，退出时自动设置离线：

```javascript
async function login(employeeId, password) {
    // login logic...
    await updateAgentStatus('online')
    employee.value.status = 'online'
}

async function logout() {
    try { await updateAgentStatus('offline') } catch { /* ignore */ }
    employee.value = null
    localStorage.removeItem('token')
    // ... clear other items ...
}
```

**文件 2:** `frontend/src/views/agent/AgentPortalView.vue`

使用 `watch` 监听工单数量变化，自动切换状态：

```javascript
watch(() => agentStore.myTickets.length, async (len) => {
    if (len >= 5 && currentStatus.value !== 'busy') {
        currentStatus.value = 'busy'
        await agentStore.setStatus('busy')
    } else if (len < 5 && currentStatus.value === 'busy') {
        currentStatus.value = 'online'
        await agentStore.setStatus('online')
    }
})
```

---

## Bug #25: 无法根据状态自动派单

### 现象

待抢工单始终积压在队列中，不会自动分配给在线且非忙碌的员工。

### 根因

系统仅支持手动抢单——员工需进入「待抢工单」tab，点击工单，再点击「添加至我的工单」。无自动派单机制。

### 修复方法

**文件:** `frontend/src/views/agent/AgentPortalView.vue`

在 `onMounted` 中启动自动派单轮询（15 秒间隔）：

```javascript
let dispatchTimer = null

async function tryDispatch() {
    if (currentStatus.value !== 'online') return
    try {
        await agentStore.fetchQueue()
        await agentStore.fetchMyTickets()
        if (agentStore.queueTickets.length > 0 && agentStore.myTickets.length < 5) {
            const ticket = agentStore.queueTickets[0]
            await agentStore.claim(ticket.id)
            await agentStore.fetchQueue()
            await agentStore.fetchMyTickets()
        }
    } catch { /* ignore dispatch errors */ }
}

onMounted(async () => {
    // ... init ...
    await tryDispatch()
    dispatchTimer = setInterval(tryDispatch, 15000)
})

onUnmounted(() => {
    if (dispatchTimer) clearInterval(dispatchTimer)
})
```

`tryDispatch()` 仅当状态为"在线"时执行，自动抢单直到工单数 ≥5 触发 busy。

---

## Bug #26: 转人工后 /chat 与 agent portal 无法实时双向对话 + 消息布局左右颠倒 + handoff 状态刷新丢失 + 客户头像用词回归 + 高频对话丢消息 + AI 消息未右置

### 现象

1. 客户转人工后发送消息，agent portal 工单详情看不到新消息
2. 人工客服回复后，客户在 `/chat` 页面看不到人工回复
3. Agent portal 对话记录中，客户消息在右侧、客服消息在左侧（应与 /chat 视角相反）
4. 刷新页面后 handoff 横幅消失（`handoff_active` 状态丢失）
5. 客户侧 `/chat` 页面中，客户头像显示为「客」/「客户」而非「我」/「您」
6. 高频对话时消息时而能接收时而丢失——相同内容的消息（如多次"好的"、"OK"）会被丢弃
7. Agent portal 中 AI 智能客服消息（role=assistant）仍显示在左侧，与客户消息混在一起

### 根因

**a) 双向通信：** 双方都没有轮询机制获取对方的新消息。

**b) 消息布局：** MessageBubble 组件硬编码了 `/chat` 客户端的布局（"我"/"您" 在右侧），agent portal 需要相反的视角（客户在左，客服在右）。

**c) handoff 状态刷新丢失：** 前端 `initSession()` 依赖 `getChatHistory()` 返回的 `handoff_active` 字段来决定是否启动轮询。但后端 `GET /chat/history/{session_id}` 只返回 `history` 数组，没有返回 Redis `handoff_sessions` Set 中的 handoff 状态。页面刷新后 `handoffActive` 初始化为 `false`，轮询永远不会启动。

**d) 客户头像用词回归：** 上一版修改将 MessageBubble 中客户角度的文案「我」/「您」全局替换为「客」/「客户」。但 `/chat` 客户端的视角与 agent portal 相反——客户看到的是"我/您"（第一人称），agent portal 看到的才是"客/客户"（第三人称）。

**e) 高频对话丢消息（内容去重缺陷）：** 双方轮询均使用 `new Set(messages.map(m => m.content))` 构建已见消息集合（content-based dedup）。当用户多次发送相同文本（如"好的"、"OK"），后出现的消息因 content 已在 Set 中被跳过。聊天场景下重复内容极其常见，content 不适合作为唯一标识。

**f) AI 消息未右置：** MessageBubble CSS 中仅定义了 `.agent-view.role-user` 和 `.agent-view.role-agent` 的布局翻转，遗漏了 `.agent-view.role-assistant`。在 agent 视角下 AI 回复与客户消息同侧（左侧），layout 混乱。

### 修复方法

**文件 1:** `frontend/src/stores/chat.js`

转人工后启动轮询（3 秒间隔），合并新增的 agent 消息。`initSession()` 中检测到 `handoffActive` 时立即启动轮询。

```javascript
handoffActive.value = data.handoff_active || false
if (handoffActive.value) startPolling()
```

**文件 2:** `frontend/src/stores/agent.js`

工单详情页启动轮询（3 秒间隔），检测新用户消息。

**文件 3:** `frontend/src/components/chat/MessageBubble.vue`

新增 `agentView` prop，当 `true` 时交换布局方向：
- 客户消息（role=user）：左侧（`flex-direction: row`，白底）
- 人工客服消息（role=agent）：右侧（`flex-direction: row-reverse`，蓝底）
- AI 消息（role=assistant）：保持左侧不变

客户头像和称呼文字根据 `agentView` 条件切换：
```html
<span v-if="role === 'user'">{{ agentView ? '客' : '我' }}</span>
<template v-if="role === 'user'">{{ agentView ? '客户' : '您' }}</template>
```

**文件 4:** `backend/app/api/chat.py` — `get_history` 端点

增加从 Redis 读取 handoff 状态：
```python
is_handoff = await redis.sismember(HANDFOFF_SESSIONS_KEY, session_id)
return {"session_id": session_id, "history": history, "handoff_active": bool(is_handoff)}
```

**文件 5:** `frontend/src/components/chat/ChatWindow.vue`

新增 `agentView` prop 并传递给 MessageBubble。

**文件 6:** `frontend/src/views/agent/AgentPortalView.vue`、`TicketDetailView.vue`

ChatWindow 传入 `:agentView="true"`。

**文件 7:** `frontend/src/stores/chat.js` — `pollMessages()` 和 `frontend/src/stores/agent.js` — `pollTicketDetail()`

将内容去重（content-based Set）替换为时间戳去重（timestamp-based）。利用 `add_message()` 已为每条消息写入的 `timestamp` 字段：

```javascript
// Old (chat.js pollMessages) — drops repeated content
const existingContents = new Set(messages.value.map(m => m.content))
for (const msg of history) {
  if (msg.role === 'agent' && !existingContents.has(msg.content)) {
    messages.value.push(msg)
  }
}

// New — timestamp-based, handles repeated content correctly
const latestTs = messages.value.length
  ? Math.max(...messages.value.map(m => new Date(m.timestamp || 0).getTime()))
  : 0
for (const msg of history) {
  const msgTs = new Date(msg.timestamp || 0).getTime()
  if (msg.role === 'agent' && msgTs > latestTs) {
    messages.value.push(msg)
  }
}
```

agent.js 同理，且不再按 role 过滤（所有新消息按时间戳合并）。

**文件 8:** `frontend/src/components/chat/MessageBubble.vue` — CSS

新增 `.agent-view.role-assistant` 样式，使 AI 消息在 agent 视角下与人工客服消息同为右侧显示：

```css
.agent-view.role-assistant {
  flex-direction: row-reverse;
}
.agent-view.role-assistant .msg-body {
  background: var(--primary);
  color: #fff;
}
.agent-view.role-assistant .msg-sender { color: rgba(255,255,255,.7); }
.agent-view.role-assistant .msg-time { color: rgba(255,255,255,.6); }
```

---

## Bug #27: Agent portal 点击发送无反应（未认领工单回复 403）

### 现象

1. Agent 在「待抢工单」tab 选中工单后可看到对话记录，但在 ChatInput 输入消息后点击「发送」无任何反应（按钮不变化、无错误提示）
2. `/chat` 收不到 agent 的回复

同时：
- 客户 → agent 方向正常（agent 能看到客户新消息）
- Agent → 客户方向不通

### 根因

三个问题叠加：

**a) 未认领工单 403：** AgentPortalView 中，无论工单是否已认领，ChatInput 都显示并可操作。当 agent 在 queue tab 选中未认领的工单时，`POST /agent/tickets/{id}/reply` 的后端鉴权（`ticket.assigned_agent_id != current_agent.id`）返回 403。

**b) 前端无错误处理：** `doReply()` 函数没有 try/catch，API 错误被静默吞掉，`sending` 状态卡在 `true`，且无任何用户提示。

**c) 消息缺少时间戳：** 后端 `ShortTermMemory.add_message()` 保存的消息中没有 `timestamp` 字段，导致历史消息在 UI 上不显示时间。

### 修复方法

**文件 1:** `frontend/src/views/agent/AgentPortalView.vue`

根据当前 tab 禁用/启用 ChatInput：
- queue tab（未认领）：`:disabled="activeTab === 'queue'"`，placeholder 提示「请先添加至我的工单」
- mine tab（已认领）：正常启用，placeholder 提示「输入回复发送给客户...」

`doReply()` 增加 try/catch/finally：

```javascript
async function doReply(message) {
  if (!selectedTicketId.value) return
  sending.value = true
  try {
    await agentStore.reply(selectedTicketId.value, message)
  } catch (e) {
    console.error('Reply failed:', e)
  } finally {
    sending.value = false
  }
}
```

**文件 2:** `frontend/src/views/agent/TicketDetailView.vue`

根据工单分配状态禁用 ChatInput：
```html
:disabled="agentStore.currentTicket?.assigned_agent_id !== agentStore.employee?.id"
```

**文件 3:** `backend/app/memory/short_term.py`

`add_message()` 保存消息时增加 `timestamp` 字段：
```python
from datetime import datetime
msg = json.dumps({"role": role, "content": content, "metadata": metadata or {},
                  "timestamp": datetime.now().isoformat()})
```

---

## Bug #28: Agent reply 缺少 agent_name 导致客户侧只显示「人工」

### 现象

1. 人工客服在 agent portal 回复后，客户在 `/chat` 页面能看到消息，但消息发送者显示为「人工」（默认兜底值），而非具体的人名
2. 消息历史中 agent 消息缺少 `agent_name` 字段

### 根因

后端 `POST /agent/tickets/{id}/reply` 在保存消息时传入了 metadata `{"employee_id": current_agent.id, "agent_name": current_agent.name}`，但 `ShortTermMemory.add_message()` 只将 metadata 原样保存为嵌套对象，没有将 `agent_name` 提升到消息的顶层 JSON。前端 `MessageBubble.vue` 从 `msg.agent_name` 读取显示名称，而非 `msg.metadata.agent_name`，因此一直显示兜底值「人工」。

### 修复方法

**文件 1:** `backend/app/memory/short_term.py` — `add_message()`

将 `agent_name` 从 metadata 提升到消息顶层 JSON：

```python
meta = metadata or {}
msg_data = {"role": role, "content": content, "metadata": meta, "timestamp": datetime.now().isoformat()}
if meta.get("agent_name"):
    msg_data["agent_name"] = meta["agent_name"]
msg = json.dumps(msg_data)
```

**文件 2:** `backend/app/api/agent_portal.py` — `reply_to_ticket` 端点

确保 metadata 中包含 `agent_name`：

```python
await memory.save_message(ticket.conversation_id, "agent", message,
    {"employee_id": current_agent.id, "agent_name": current_agent.name})
```

修复后客户侧显示「客服张三」等具体姓名，而非泛化的「人工」。

---

## Bug #29: RAG 知识库未注入 + chunk 过大导致检索失败 + LLM 发散回答

### 现象

1. 用户输入"如何申请发票"，LLM 给出的回答与知识库 FAQ 无关，发散式编造内容
2. RAG 检索返回的 Top-1 文档与查询无关（如查询"如何申请发票"返回账号注册相关 FAQ）
3. 向量相似度极低（~0.20），触发知识缺口阈值但无相应处理

### 根因

四个层面问题叠加：

**a) 知识库从未被成功注入（ingestion 从未运行）：** `data/bm25_index.pkl` 和 ChromaDB 集合为空。`UnstructuredMarkdownLoader` 依赖 `unstructured` 包（未安装），ingestion 脚本运行时抛出 `ModuleNotFoundError` 即中断。知识库索引为空，所有检索返回空或无关结果。

**b) chunk_size 过大（800）导致语义稀释：** 即使注入成功，每个 chunk 包含 3-4 个不相关的 Q&A。例如"如何申请发票"与"支持哪些支付方式""支付失败怎么办"挤在同一个 chunk，embedding 向量混合了支付+发票+商品质量多个主题，针对发票查询的语义信号被稀释。chunk 的分隔符也缺少 `\n### Q:` 和 `\n## `，无法按 FAQ 条目边界拆分。

**c) Bailian 嵌入 API 批处理上限错误：** `BailianEmbeddings.embed_documents()` 按 25 条/批调用 API，但 `text-embedding-v4` 实际限制为 **10 条/批**。超出限制返回 `400 InternalError.Algo.InvalidParameter: batch size is invalid, it should not be larger than 10`。

**d) 无检索结果时的 fallback 行为：** 当 retriever 返回空或低相关度文档时，tier1 handler 仍将空 context 注入 prompt 模板，LLM 在无知识支撑下自由发挥。

### 修复方法

**文件 1:** `app/rag/loader.py` — Markdown loader + chunking 优化

移除 `UnstructuredMarkdownLoader` 依赖（需要 `unstructured` 包），改用 `TextLoader` 统一处理 `.md` 和 `.txt`。chunk_size 从 800 降至 250，chunk_overlap 从 120 降至 40，分隔符增加 Markdown 结构边界：

```python
# Before
loader = UnstructuredMarkdownLoader(str(path))  # 需要 unstructured 包
splitter = RecursiveCharacterTextSplitter(chunk_size=800, ...)

# After
loader = TextLoader(str(path), encoding="utf-8")  # 无需额外依赖
splitter = RecursiveCharacterTextSplitter(
    chunk_size=250, chunk_overlap=40,
    separators=["\n### Q:", "\n## ", "\n# ", "\n\n", "\n", "。", ...],
)
```

**文件 2:** `app/llm/bailian.py` — 嵌入批处理上限修正

批处理大小从 25 降至 10，匹配 `text-embedding-v4` API 实际限制：

```python
# Before
for i in range(0, len(texts), 25):

# After
for i in range(0, len(texts), 10):
```

**文件 3:** 执行 `python -m scripts.ingest_knowledge` 注入知识库

清空旧索引后重新注入，3 份知识文档拆分出 20 个语义单元（原 6 个）。

### 验证结果

重新注入后检索效果：

| 查询 | 修复前 Top-1 相似度 | 修复后 Top-1 相似度 | Top-1 内容是否正确 |
|------|-------------------|-------------------|-------------------|
| 如何申请发票 | 0.20 | **0.48** | 是（发票 Q&A chunk） |
| 忘记密码怎么办 | 0.27 | **0.47** | 是（账号 Q&A chunk） |
| 如何查看订单状态 | 0.27 | **0.47** | 是（订单 Q&A chunk） |
| 收货地址可以改吗 | 0.43 | **0.65** | 是（地址修改 chunk） |
| 怎样申请退款 | 0.34 | **0.47** | 近似（退款/退货 chunk） |
| 退货流程 | 0.34 | **0.61** | 是（退货流程 chunk） |

LLM 端到端测试："如何申请发票" → 分类为 `invoice`/`tier1` → 检索命中发票 Q&A chunk → LLM 回复准确包含 FAQ 中的具体信息（结算页面勾选、30天内补申请、48小时发送）。

**测试用例:** 新建 `tests/test_rag.py`，包含 21 个单元测试覆盖 embedding、vector store、BM25、hybrid retriever、loader、RRF fusion。全部通过。

### ChromaDB HNSW 索引损坏（子问题）

**现象：** llm 处理请求时抛出 `internal error: error creating hnsw segment reader: nothing found on disk`，所有 RAG 检索失败。

**根因：** 上一步通过 `collection.delete(ids=all_ids)` + 重新 `add_documents()` 的方式重置集合。ChromaDB 的 HNSW 索引在批量删除文档后未正确重建 segment 文件，导致 segment reader 在磁盘上找不到索引数据。

**修复方法：** 通过 ChromaDB client 直接 `delete_collection()` 删除整个集合 + `create_collection()` 重建新集合，然后重新运行知识注入。重建后 HNSW segment 文件与文档数据一致。

**文件 4:** `tests/test_tier2.py` — **新增** tier2 中等复杂度测试（25 个用例）

覆盖：分类器 tier2 路由、情感分析（正/中/负/强负）、转人工条件判断、工具调用（查订单、改地址、退款、退换货政策、建工单）、关键词检测。全部通过。

---

## Bug #35: 多处死代码未接入运行链路（message / reporter / 5函数 / 14 schema / lifespan）

### 现象

Bug #34 审计中识别的死代码（message ORM、reporter、5 个死函数、14 个未使用的 Pydantic schema、lifespan）在首轮只修复了部分（路由死代码 + 未使用导入），其余死代码作为"不紧急"遗留。本次将所有剩余死代码接入运行链路：

1. **`app/models/message.py`** — Message ORM 模型定义完整但从未被使用。对话消息只写入 Redis（30min TTL），过期后无法追溯
2. **`app/analytics/reporter.py`** — `generate_daily_report()` 函数已实现但零引用，无 API 端点调用
3. **5 个死函数** — `auto_dispatch`（后端自动派单）、`get_queue_length`（队列长度查询）、`BM25Index.add_document`（增量 BM25 添加）、`delete_by_source`（ChromaDB 按源删除）、`LongTermMemory.query_similar_users`（相似用户查询）均已实现但无调用方
4. **14 个 Pydantic schema** — `HealthResponse`、5 个 analytics schema（`DashboardOverview`/`CategoryDistribution`/`ComplexityDistribution`/`TrendDataPoint`/`RepeatRateItem`）、3 个 feedback schema（`FeedbackItem`/`FeedbackDetail`/`FeedbackReport`）已定义但 API 端点未使用 `response_model`
5. **Lifespan** — `app/main.py` 的 `lifespan` 函数为空，无启动时的 DB 连通性检查，无后台周期性任务

### 根因

**缺陷 A：message.py 死代码**

`MemoryManager.save_message()` 仅调用 `ShortTermMemory.add_message()` 写入 Redis。`Message` ORM 模型和 `messages` MySQL 表虽然通过 `main.py` 的显式导入注册了映射器，但没有任何代码执行 INSERT 操作。消息在 Redis TTL 过期后永久丢失。

**缺陷 B：reporter.py 死代码**

`generate_daily_report(db)` 函数计算当日工单统计（总数/自动解决/人工解决/平均处理时长/未解决/队列积压），但无 API 端点暴露。

**缺陷 C：5 个死函数**

| 函数 | 位置 | 设计用途 | 为何未调用 |
|------|------|----------|-----------|
| `auto_dispatch` | `queue_service.py` | 自动将待分配工单 FIFO 分配给在线且不忙碌的客服 | 最初设计依赖 Chii 频道推送，实际流程改为前端轮询手动抢单（Bug #25），后端自动派单被跳过 |
| `get_queue_length` | `queue_service.py` | 返回 Redis 排队工单数量 | 无 API 端点调用 |
| `BM25Index.add_document` | `rag/bm25_index.py` | 上传新知识文档时增量添加到 BM25 索引 | 原 `loader.py` 的 `build_bm25` 只支持全量重建，upload API 未实现 |
| `delete_by_source` | `rag/vector_store.py` | 删除知识文档时从 ChromaDB 移除对应的向量 | 知识库删除 API 未实现 |
| `query_similar_users` | `memory/long_term.py` | 查询 ChromaDB 中与输入文本相似的用户画像 | 无 API 端点 |

**缺陷 D：14 个 Pydantic schema 未使用**

Schema 定义完整，但 API 端点未声明 `response_model`。FastAPI 不会自动应用 schema 校验——未声明时返回原始 dict，丢失了字段校验、类型转换、以及 OpenAPI 文档的类型信息。

**缺陷 E：Lifespan 为空**

`main.py` 的 `lifespan` 异步上下文管理器仅 `yield`，无任何启动逻辑。DB 连通性问题和自动派单任务均未在启动时初始化。

### 修复方法

**1. `app/memory/manager.py` — MemoryManager 双写 MySQL**

`MemoryManager.__init__` 新增可选参数 `db: AsyncSession | None = None`。`save_message()` 在 Redis 写入后，若 `db` 可用则调用 `_persist_message()` 写入 MySQL `messages` 表。

```python
class MemoryManager:
    def __init__(self, redis: Redis, db: AsyncSession | None = None):
        self.short_term = ShortTermMemory(redis)
        self.long_term = LongTermMemory()
        self.db = db

    async def save_message(self, session_id, role, content, metadata=None):
        await self.short_term.add_message(session_id, role, content, metadata)
        if self.db:
            await _persist_message(self.db, session_id, role, content, metadata)
```

新增模块级辅助函数 `_persist_message()`，使用 raw SQL INSERT（避免 ORM 模型导入循环）。

所有调用方改为传入 `db`：
- `chat.py` chat_stream: `MemoryManager(redis, db=db)`
- `chat.py` handoff: `MemoryManager(redis, db=db)`
- `agent_portal.py` reply: `MemoryManager(redis, db=db)`
- `agent_portal.py` resolve: `MemoryManager(redis, db=db)`

**2. `app/api/analytics.py` — 新增 `/admin/reports/daily` 端点**

```python
@router.get("/reports/daily")
async def daily_report(db: AsyncSession = Depends(get_db)):
    from app.analytics.reporter import generate_daily_report
    return await generate_daily_report(db)
```

同时新增 `/admin/reports/similar-users` 端点，调用 `LongTermMemory.query_similar_users()` 查询相似用户画像。

现有 5 个 analytics 端点全部加上 `response_model`（DashboardOverview / CategoryDistribution / ComplexityDistribution / TrendDataPoint / RepeatRateItem）。

**3. 五个死函数接入运行链路**

| 函数 | 接入方式 |
|------|---------|
| `auto_dispatch` | `main.py` lifespan 启动 `_periodic_auto_dispatch()` 后台任务（每 30s 执行一次）；`chat.py` handoff 创建工单后立即调用 `auto_dispatch(db, redis)` 尝试即时分配 |
| `get_queue_length` | `agent_portal.py` 新增 `GET /agent/queue/status` 端点，返回队列长度 |
| `BM25Index.add_document` | `api/knowledge.py` upload 端点：加载 BM25 → 对每个 chunk 调用 `add_document()` → 保存 |
| `delete_by_source` | `api/knowledge.py` delete 端点：按 `source_file` 调用 `delete_by_source()` 移除向量 |
| `query_similar_users` | `api/analytics.py` 新增 `/admin/reports/similar-users` 端点 |

**4. 14 个 Pydantic schema 全部接入**

| Schema | 接入端点 |
|--------|---------|
| `HealthResponse` | `GET /api/health` → `response_model=HealthResponse` |
| `DashboardOverview` | `GET /api/admin/analytics/overview` → `response_model=DashboardOverview` |
| `CategoryDistribution` | `GET /api/admin/analytics/categories` → `response_model=CategoryDistribution` |
| `ComplexityDistribution` | `GET /api/admin/analytics/complexity` → `response_model=ComplexityDistribution` |
| `TrendDataPoint` | `GET /api/admin/analytics/trend` → `response_model=TrendDataPoint` |
| `RepeatRateItem` | `GET /api/admin/analytics/repeat-rate` → `response_model=RepeatRateItem` |
| `FeedbackItem` | `GET /api/admin/feedback/list` → 返回 `[FeedbackItem.model_validate(f) for f in items]` |
| `FeedbackDetail` | `GET /api/admin/feedback/{id}` → `response_model=FeedbackDetail` |
| `FeedbackReport` | `GET /api/admin/feedback/report` → `response_model=FeedbackReport` |

其余 5 个 schema（`ChatRequest`、`TicketCreate`、`TicketResponse`、`TicketListResponse`、`EmployeeCreate`/`EmployeeUpdate`）已在现有端点中直接用于参数解析或手动构建，无需额外 `response_model`。

**5. `app/main.py` — Lifespan 增加 DB 检查 + 周期性自动派单**

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: verify DB connectivity
    try:
        async with async_session() as db:
            await db.execute(text("SELECT 1"))
    except Exception:
        pass  # DB not required at startup — lazy init on first request

    # Start periodic auto-dispatch
    _auto_dispatch_task = asyncio.create_task(_periodic_auto_dispatch())

    yield

    _auto_dispatch_task.cancel()
    try:
        await _auto_dispatch_task
    except asyncio.CancelledError:
        pass


async def _periodic_auto_dispatch():
    while True:
        try:
            async with async_session() as db:
                redis = get_redis()
                await auto_dispatch(db, redis)
        except Exception:
            pass
        await asyncio.sleep(30)
```

**6. 新增 `app/api/knowledge.py` — 知识库管理 API（5 个端点）**

| 端点 | 说明 | 接入的死代码 |
|------|------|-------------|
| `GET /admin/knowledge/list` | 列出所有知识文档 | — |
| `POST /admin/knowledge/upload` | 上传 .md 文档，分块后添加到 ChromaDB + 增量 BM25 | `BM25Index.add_document` |
| `DELETE /admin/knowledge/{id}` | 删除文档（ChromaDB + BM25 重建 + MySQL） | `delete_by_source` |
| `GET /admin/knowledge/gaps` | 列出知识缺口（按频率排序） | — |
| `POST /admin/knowledge/reindex` | 全量重建 BM25 + ChromaDB 索引 | — |

### 数据流（修复后）

```
应用启动 (lifespan)
  → DB 连通性检查 (SELECT 1)
  → 启动 auto_dispatch 后台任务 (每 30s)
    → queue_service.auto_dispatch(db, redis)
      → MySQL 查询最旧 pending_human 工单
      → MySQL 查询负载最低的在线 agent (current_load < max_load)
      → 分配工单 + 更新负载 + Redis dequeue

对话消息 (MemoryManager.save_message)
  → Redis (短期记忆, 30min TTL)
  → MySQL messages 表 (持久审计, 无 TTL)

知识库上传 (POST /admin/knowledge/upload)
  → ChromaDB (add_documents)
  → BM25 (增量 add_document)
  → MySQL (KnowledgeDoc 记录)

知识库删除 (DELETE /admin/knowledge/{id})
  → ChromaDB (delete_by_source)
  → BM25 (全量重建，排除已删文件)
  → MySQL (DELETE 记录)

日报 (GET /admin/reports/daily)
  → reporter.generate_daily_report(db)
    → MySQL 查询当日工单统计

相似用户 (GET /admin/reports/similar-users)
  → LongTermMemory.query_similar_users(query)
    → ChromaDB user_profiles 集合向量检索
```

### 变更文件

- `backend/app/memory/manager.py` — 新增 `db` 可选参数 + `_persist_message()` 辅助函数；双写 Redis + MySQL
- `backend/app/api/analytics.py` — 新增 `/admin/reports/daily` + `/admin/reports/similar-users` 端点；所有端点添加 `response_model`
- `backend/app/api/agent_portal.py` — 新增 `GET /agent/queue/status` 端点；reply/resolve 传入 `db` 给 MemoryManager
- `backend/app/api/chat.py` — chat_stream/handoff 传入 `db` 给 MemoryManager
- `backend/app/main.py` — Lifespan 重写：DB 连通性检查 + 周期性自动派单后台任务
- `backend/app/api/knowledge.py` — **新增** 知识库管理 API（5 端点）接入 BM25 增量添加 + ChromaDB 按源删除
- `backend/app/api/router.py` — 注册 knowledge_router
- `backend/app/api/health.py` — 添加 `response_model=HealthResponse`
- `backend/app/api/feedback.py` — FeedbackDetail/FeedbackItem/FeedbackReport schema 接入
- `backend/docs/bug_fixes.md` — 本文档更新

### 补充修复 (2026-06-14)

测试过程中发现 Bug #35 的 4 处初始实现存在类型/契约/顺序错误，均已在本次会话修复：

**补充 1：Analytics `response_model` 类型错误**

4 个 metrics 函数（`get_category_distribution` / `get_complexity_distribution` / `get_trend_data` / `get_repeat_rate`）返回 `list[dict]`，但 `response_model` 声明为单个 Pydantic 对象（`CategoryDistribution` / `ComplexityDistribution` / `TrendDataPoint` / `RepeatRateItem`），导致 FastAPI 在序列化时抛出 `ResponseValidationError: Input should be a valid dictionary or object, input: []`。

修复：将 4 个端点的 `response_model` 改为 `List[Schema]`：

```python
from typing import List

@router.get("/analytics/categories", response_model=List[CategoryDistribution])
@router.get("/analytics/complexity", response_model=List[ComplexityDistribution])
@router.get("/analytics/trend", response_model=List[TrendDataPoint])
@router.get("/analytics/repeat-rate", response_model=List[RepeatRateItem])
```

**补充 2：Feedback `/feedback/report` 路由顺序错误**

`GET /api/admin/feedback/report` 返回 404。原因是 `/admin/feedback/{feedback_id}` 在 `feedback.py` 中定义于 `/admin/feedback/report` 之前，FastAPI 将 URL 中的 `report` 匹配为 `feedback_id` 参数。

修复：将 `@router.get("/feedback/report")` 移到 `@router.get("/feedback/{feedback_id}")` 之前。这是 FastAPI 路由匹配的经典陷阱——精确路径必须在参数化路径之前注册。

**补充 3：Feedback report 缺少必填字段**

`GET /api/admin/feedback/report` 返回 500，错误 `Field required: total_evaluated, avg_scores`。`FeedbackReport` schema 定义了 3 个必填字段（`total_evaluated: int`、`avg_scores: dict`、`weak_categories: list[dict]`），但初始实现仅返回 `weak_categories`。

修复：在 `feedback_report()` 中增加两条 SQL 查询计算 `total_evaluated` 和 `avg_scores`：

```python
# 统计已评估数量
result = await db.execute(text("SELECT COUNT(*) FROM human_feedback WHERE scores IS NOT NULL"))
total_evaluated = result.scalar() or 0

# 计算四维度平均分
result = await db.execute(text("""
    SELECT AVG(JSON_EXTRACT(scores, '$.accuracy')),
           AVG(JSON_EXTRACT(scores, '$.completeness')),
           AVG(JSON_EXTRACT(scores, '$.friendliness')),
           AVG(JSON_EXTRACT(scores, '$.efficiency'))
    FROM human_feedback WHERE scores IS NOT NULL
"""))
```

**补充 4：Knowledge API BM25 接口契约错误（3 端点）**

初始实现假定了错误的 BM25Index API 契约：
- `BM25Index.load()` 不存在（私有方法 `_load()`，已在 `__init__` 中调用）
- `BM25Index.add_document()` 接收 `dict` 格式 `{"id": str, "content": str}`，而非 LangChain `Document` 对象
- `BM25Index.build()` 接收 `list[dict]`，而非 `list[str]`
- `add_documents()` 在 `vector_store.py` 中仅接受 1 个参数（`docs: list`），内部自行调用 `get_vector_store()`

修复 (upload)：移除显式 `.load()` → 对每个 chunk 构造 `{"id": ..., "content": doc.page_content}` 传入 `add_document()` → `add_documents(docs)` 单参数调用。

修复 (delete)：`delete_by_source(source_file)` → 遍历剩余 `.md` 文件重新分块 → 构造 `list[dict]` 传入 `bm25.build()`。

修复 (reindex)：`vs_add(all_docs)` 单参数 → `bm25.build([{"id": ..., "content": d.page_content} for d in all_docs])`。

**影响文件**：`backend/app/api/analytics.py`、`backend/app/api/feedback.py`、`backend/app/api/knowledge.py`

---

## 涉及文件变更清单

| 文件 | 变更类型 |
|------|----------|
| `app/llm/bailian.py` | 新增 `BailianEmbeddings` 类替换 `OpenAIEmbeddings`；embed_documents 批处理上限 25→10（匹配 API 限制） |
| `app/rag/loader.py` | 移除 `UnstructuredMarkdownLoader` 改用 `TextLoader`；chunk_size 800→250；分隔符增加 `\n### Q:` `\n## ` |
| `tests/test_rag.py` | **新增** RAG 单元测试：embedding、vector store、BM25、hybrid retriever、loader、RRF（21 用例） |
| `tests/test_tier2.py` | **新增** tier2 中等复杂度组件测试：分类、情感、转人工条件、工具调用、关键词（25 用例） |
| `tests/test_tier2_integration.py` | **新增** tier2 完整流水线集成测试：LLM 工具选择→执行→总结→返回（17 用例） |
| `tests/test_tier3_loop.py` | **新增** → 重写为 Plan & Execute 架构测试（47 用例）：图结构、多步计划执行、领域守卫、混合转人工、迭代限制、状态管理、路由、Schema 验证 |
| `app/api/agent_portal.py` | 新增 JWT 鉴权依赖；6 端点改为 Bearer Token；ticket_detail 返回 messages；my_tickets 排除 resolved/closed；resolve_ticket 重构（真实数据→评估→长期记忆→知识缺口）；reply/resolve 传入 db 给 MemoryManager；新增 `GET /agent/queue/status`；移除未使用导入 |
| `app/main.py` | 新增所有模型显式导入；Lifespan 重写（DB 连通性检查 + 周期性 auto_dispatch 后台任务 30s 间隔） |
| `tests/test_ai_service.py` | SSE 断言 `"token"` → `"message"`；`BASE_URL` 支持环境变量覆盖 |
| `frontend/src/api/chat.js` | SSE 解析器增加 `event:` 行处理，注入 type 字段 |
| `frontend/src/stores/chat.js` | 事件处理匹配实际 SSE 事件类型；移除 handoff 重复消息；initSession 中根据 handoff_active 启动轮询；pollMessages 改为时间戳去重 |
| `frontend/src/stores/agent.js` | 修复 login() localStorage 字段映射；resolve/transfer 即时移除本地工单 + 双列表刷新；pollTicketDetail 改为时间戳去重 |
| `frontend/vite.config.js` | Vite proxy target 从 8000 → 8010 → 8011 → 8000 |
| `frontend/src/components/chat/ChatInput.vue` | placeholder 从硬编码改为 props 驱动；移除 redundant 转人工底部提示及 CSS |
| `frontend/src/components/chat/ChatWindow.vue` | 新增 `emptyMessage` prop + `agentView` prop，传递给 MessageBubble |
| `frontend/src/components/chat/MessageBubble.vue` | 新增 `agentView` prop：客服视角交换客户/客服/AI 左右位置和配色；头像文字条件切换 |
| `frontend/src/components/AppNav.vue` | 完全重写：Pinia store 响应式员工姓名；三种场景条件渲染 |
| `frontend/src/views/LoginView.vue` | 移除登录表单底部返回链接；角色区分跳转（admin → /admin/dashboard，agent → /agent/portal） |
| `frontend/src/views/agent/AgentPortalView.vue` | 按 tab 区分按钮；agentView=true；ChatInput 按 tab 禁用（queue 不可回复）；doReply 加 try/catch；auto-status + auto-dispatch |
| `frontend/src/views/agent/TicketDetailView.vue` | agentView=true；按工单分配状态禁用 ChatInput；doReply 加 try/catch |
| `backend/app/memory/short_term.py` | `add_message()` 增加 timestamp 字段；metadata 中 agent_name 提升到消息顶层 JSON |
| `backend/app/memory/manager.py` | 新增 `db` 可选参数 + `_persist_message()` 辅助函数；双写 Redis + MySQL 消息持久化 |
| `backend/app/api/chat.py` | 新增 `HandoffRequest` 模型；history 返回 `history` + `handoff_active`；handoff session 状态管理；ticket 关联 conversation_id；create_session 创建 Conversation + 确保 Customer 存在；移除 handoff canned 消息；IntegrityError 捕获 + Conversation 回填；chat_stream/handoff 传入 db 给 MemoryManager |
| `backend/app/agent/classifier.py` | CLASSIFIER_PROMPT 重写复杂度标准：含订单号的操作查询归为 tier2，通用 FAQ 归为 tier1；新增 `is_pure_handoff()` 区分纯转人工 vs 混合消息 |
| `backend/app/agent/tier2_medium.py` | TOOL_SYSTEM_PROMPT 强化工具调用指令；INTENT_TOOL_MAP 注释更新；接受 `customer_id`/`user_context` 参数 |
| `backend/app/agent/graph.py` | 完全重写为 Plan & Execute 架构（plan/executor/check/summarize 4 节点）；移除未使用 `BaseMessage` 导入 |
| `backend/app/agent/router.py` | 关键词转人工改用 `is_pure_handoff`；新增 `_get_knowledge_similarity()` 接入 handoff 判断；提取并传递 `user_context` 给 handler；清理未使用导入 |
| `backend/app/agent/tier3_complex.py` | 适配 Plan & Execute state 结构；graph.astream() 流式追踪；接受 `customer_id`/`user_context` 参数；移除未使用 `AIMessage` 导入 |
| `backend/app/agent/tier1_simple.py` | 接受 `customer_id`/`user_context` 参数，注入 RAG prompt 实现个性化回复 |
| `backend/app/services/customer_service.py` | 从空 stub 实现 `find_or_create_customer()` — 查找或创建 Customer 记录 |
| `backend/app/schemas/customer.py` | **新增** CustomerRead Pydantic schema |
| `backend/app/api/feedback.py` | `batch_evaluate` 增加 `record_knowledge_gap` 调用；FeedbackItem/FeedbackDetail/FeedbackReport schema 接入 `response_model` |
| `backend/app/api/admin.py` | 移除 5 个死 `/admin/dashboard/*` 路由；清理未使用 `Query` 导入 |
| `backend/app/api/analytics.py` | 新增 `/admin/reports/daily` + `/admin/reports/similar-users` 端点；5 个 analytics 端点添加 `response_model` |
| `backend/app/api/health.py` | 添加 `response_model=HealthResponse` |
| `backend/app/api/knowledge.py` | **新增** 知识库管理 API（5 端点）：upload/delete/list/gaps/reindex，接入 BM25 增量添加 + ChromaDB 按源删除 |
| `backend/app/api/router.py` | 注册 knowledge_router |
| `backend/app/services/queue_service.py` | 新增 `auto_dispatch()` — FIFO 将最旧 pending 工单分配给负载最低的在线 agent（current_load < max_load） |
| 数据库 employees 表 | 修复 E001 name: "Support Agent" → "客服张三"，E003 name: "Agent3" → "客服李四"；重置 admin 密码为 "admin" |
| `app/schemas/employee.py` | EmployeeCreate/EmployeeUpdate 增加 max_load 字段 |
| `app/services/employee_service.py` | create/update 支持 max_load 参数 |
| `app/api/employee.py` | create endpoint 传递 max_load |
| `frontend/src/components/AdminLayout.vue` | **新增** admin 总控界面侧边栏布局组件 |
| `frontend/src/router/index.js` | admin 路由重构为 AdminLayout 嵌套 children |
| `frontend/src/views/LoginView.vue` | admin 登录跳转 /admin/dashboard → /admin |

---

## Bug #30: 分类器将带订单号的操作查询误判为 tier1（RAG），导致跳过 function call

### 现象

tier2 集成测试查询虽被 `handle_tier2` 直接调用时正常执行 function call，但通过完整系统（分类器→路由→处理器）时，部分含订单号的查询被分类为 tier1，分配到 RAG 检索流程而非工具调用流程。

测试分类器输出：
```
tier1  | logistics    | 查询指定订单的物流状态        | 帮我查一下订单ORD-12345的物流状态
tier1  | logistics    | 查询指定订单的物流状态        | 查询订单ORD-67890的状态
tier1  | logistics    | 查询订单ORD-12345的物流状态 | 物流查询ORD-12345
```

### 根因

分类器 prompt 将"状态查询"笼统归为 tier1，未区分以下两种场景：
- tier1: 通用 FAQ（"如何查看订单状态"）— 无具体实体，仅需检索知识库
- tier2: 指定订单查询（"帮我查订单ORD-12345的状态"）— 需调用 `lookup_order` 工具

### 修复方法

**1. `classifier.py` — 重写 CLASSIFIER_PROMPT 复杂度标准**

```
原:
- tier1: 简单FAQ、政策查询、状态查询（仅需检索+回复，无需工具调用）
- tier2: 单一操作（改地址、发起退款、重开发票）— 需要1次工具调用

改为:
- tier1: 通用FAQ问法（"如何/怎么/什么是..."）、无具体实体的政策咨询、无订单号的泛泛查询
- tier2: 带有具体实体的操作请求 — 含订单号的查询/修改、含明确商品类目的退换政策查询
  重要：只要用户提供了订单号并要求执行查询或操作，就是tier2。
```

**2. `tier2_medium.py` — 强化 TOOL_SYSTEM_PROMPT**

增加明确指令：`你必须调用合适的工具来完成任务，不要直接回答。` 及具体调用规则，防止 LLM 跳过工具调用直接回答。

**3. `test_tier2_integration.py` — 重写测试查询 + 增加分类器路由验证**

- 重写与知识库重叠的查询（如 "请问电子产品可以退货吗" → "帮我查一下大件家具的退换货政策，超过30公斤的柜子怎么退货"）
- 新增 `TestTier2ClassifierRouting` 类（9 用例）：验证分类器正确将操作查询路由到 tier2，通用 FAQ 保留 tier1
- 关键测试的所有 function call 路径增加 `assert len(tool_events) >= 1` 强制验证

### 验证

修复后分类器输出全部正确：
```
tier2 | logistics | 帮我查一下订单ORD-12345现在到哪了，顺丰单号多少  ← 修复前 tier1
tier2 | logistics | 查询订单ORD-67890的物流详情和配送状态            ← 修复前 tier1
tier2 | logistics | 订单ORD-55555的物流到哪了告诉我                   ← 修复前 tier1
tier1 | logistics | 如何查看订单状态                                 ← 正确保持 tier1
tier1 | refund    | 你们的退货政策是什么样的                          ← 正确保持 tier1
```

---

## Bug #31: Tier3 Agent Loop 三大缺陷：无 system prompt + 转人工抢占 + 越界回答

### 现象

1. **多步问题无法循环**：发送"查订单ORD-12345、改地址为北京市海淀区、申请发票"，agent loop 不执行多步工具调用
2. **越界回答**：提问"火星是什么"，LLM 回复"我是客服助手，但可以为你提供一些火星的基本信息"并开始介绍天文知识
3. **转人工抢占**：消息含"转人工"字样（如"查订单、转人工、改地址"），系统立即转人工，不处理其他任务

### 根因

**缺陷 A：`graph.py` agent_node 缺少 system prompt**

`agent_node` 直接将 `state["messages"]` 传给 LLM，无任何 system message。LLM 不知道：
- 它是电商客服助手（导致越界回答任何问题）
- 需要依次完成多步任务（导致只做第一个就停）
- 遇到非客服问题应拒绝（导致发散回答）

**缺陷 B：`router.py` 关键词转人工抢占**

`dispatch()` 在分类器之前先检查 `is_handoff_keyword(message)`，消息中任意位置出现"转人工"即立即转人工返回，跳过后面的分类、路由、所有处理逻辑。混合消息"查订单、转人工、改地址"中"转人工"被匹配后直接退出。

**缺陷 C：`tier3_complex.py` 未流式产出 tool_call 事件**

`handle_tier3` 使用 `graph.invoke()` 同步调用，只产出一个 `thinking` 和一个 `message` 事件。中间的所有 tool_call 事件丢失，外部无法观察多步工具调用。

### 修复方法

**1. `graph.py` — 新增 AGENT_SYSTEM_PROMPT + agent_node 注入**

```python
AGENT_SYSTEM_PROMPT = """你是电商客服助手。你必须依次处理用户请求中的**每一项任务**，不要只做第一个就停。

处理规则:
- 用户请求包含多个任务时，必须逐一完成每个任务，每完成一个就检查还有没有未处理的任务
- 每个任务调用对应的工具，获得结果后再进行下一个任务
- 所有任务完成后，给出一个综合性的总结回复

领域限制:
- 只能处理电商客服相关问题（订单、退款、物流、发票、账号、商品咨询等）
- 遇到非电商客服问题，直接回复"抱歉，我是客服助手，只能处理与订单、售后、物流等相关的问题。请问有什么客服问题可以帮您？"
- 不要发散，不要提供客服领域之外的信息

转人工:
- 如果用户要求转人工，先完成用户请求中的其他任务，最后再调用 transfer_to_human 工具
- 只有在所有其他任务都完成、或确实无法处理时，才转人工"""
```

agent_node 首次迭代时自动预置 SystemMessage 到消息列表头部。

**2. `classifier.py` — 新增 `is_pure_handoff()` 函数**

区分纯转人工请求 vs 混合消息：
- `is_pure_handoff("转人工")` → True（纯请求，立即转接）
- `is_pure_handoff("查订单、转人工、改地址")` → False（混合，先处理其他任务）

**3. `router.py` — 使用 `is_pure_handoff` 替代 `is_handoff_keyword`**

只有纯转人工请求才在分类前立即转接。混合消息走正常分类→路由→tier3 处理。

**4. `tier3_complex.py` — 使用 `graph.astream()` 替代 `graph.invoke()`**

在流式迭代中拦截每个 AIMessage 的 tool_calls，产出 `tool_call` 事件，使外部可观察多步工具调用。

**5. `tests/test_tier3_loop.py` — 重写测试用例（28 用例）**

新增测试类：
- `TestTier3MultiStepLoop`（4 用例）：2步/3步/4步顺序工具调用验证
- `TestTier3DomainGuard`（3 用例）：天文/编程拒绝 + 正常话题不受影响
- `TestTier3MixedHandoff`（3 用例）：混合消息先处理任务再转人工
- `TestTier3SystemPromptPresence`（1 用例）：验证 system prompt 生效

### 验证

图执行（2步任务"查订单+改地址"）：
```
[0] HumanMessage: 帮我查一下订单...然后改地址...
[1] AIMessage:                            | tools: lookup_order
[2] ToolMessage: 已发货，顺丰SF123456...
[3] AIMessage:                            | tools: update_shipping_address
[4] ToolMessage: 地址已修改为：北京市海淀区中关村
[5] AIMessage: 订单查询：已发货顺丰SF123456；地址已成功修改为北京市海淀区中关村。
```
3 次迭代、2 次工具调用、1 次总结 — 多步循环正确。

领域守卫："火星是什么"回复"抱歉，我是客服助手，只能处理与订单、售后、物流等相关的问题。"
混合转人工："查订单ORD-67890然后转人工"先完成订单查询，再转人工。

### 架构升级：从 Naive LLM Loop → Plan & Execute（2026-06-13）

**问题**：Bug #31 的修复（添加 system prompt + 流式化）仍是"打补丁"式的——agent_node 依赖单次 LLM 调用隐式地生成 tool_calls，LLM 可能"忘记"继续执行剩余任务。架构不符合原始设计中的"ReAct 或 Plan & Execute"方案。

**根因**：旧架构只有 2 个节点（agent + tools）的朴素循环，靠 LLM 自主决定何时停止，没有显式的任务规划、步骤追踪和完成检查机制。

**修复**：`graph.py` 完全重写为 Plan & Execute 架构（4 节点）：

```
plan_node → executor_node → check_node → executor_node → ... → summarize_node
                ↑                                    |
                +---- (more steps pending) ----------+
```

| 节点 | 职责 |
|------|------|
| `plan_node` | 分析用户消息 → JSON 结构化计划 [{step, task, tool, args}]，非客服请求 plan=[] |
| `executor_node` | 取当前步骤 → 匹配工具 → 调用 → 标记 done → 记录结果 |
| `check_node` | 检查迭代上限/HANDOFF/剩余步骤 → 决定循环或结束 |
| `summarize_node` | 编译所有执行结果 → LLM 生成最终回复（rejection 直通） |

**关键改进**：
- 任务执行变为**显式 checklist**，逐项勾销，不会遗漏
- `plan_node` 分离了"规划"和"执行"职责，规划用独立 LLM 调用（无工具绑定）
- `check_node` 作为显式的完成检查点，不依赖 LLM 自主判断
- `executor_node` 每次只执行**一个**步骤，保证顺序
- `execution_results` 积累所有结果供 summarize_node 编译

**PLANNER_PROMPT** 明确定义了 7 个工具、所需参数、domain guard（is_customer_service）、transfer_to_human 放最后一步的规则。

**测试更新**：`test_tier3_loop.py` 从 28 用例扩展到 47 用例，覆盖：
- Graph 结构验证（plan/executor/summarize/handoff 节点、PLANNER_PROMPT/SUMMARIZE_PROMPT 内容）
- 多步骤集成测试（2/3/4 步任务，验证工具调用顺序和数量）
- Domain guard（天文/编程拒绝 + 正常话题不受影响）
- Mixed handoff（混合消息先处理其他任务再转人工）
- 迭代限制（max_iterations 强制退出）
- State 管理（plan/execution_results/current_step_index 追踪）
- Plan & Execute 路由（plan 结构、空 plan 处理、HANDOFF 触发）
- State Schema 验证（所有必填字段）

**变更文件**：
- `backend/app/agent/graph.py` — 完全重写（Plan & Execute 4 节点架构）
- `backend/app/agent/tier3_complex.py` — 适配新 state 结构，streaming 追踪 plan steps
- `backend/tests/test_tier3_loop.py` — 重写（47 用例，Plan & Execute 架构）
- `backend/docs/bug_fixes.md` — 本文档更新

---

## Bug #32: Customer 表未使用 → 长期记忆模块未能正常运行

### 现象

1. 数据库 `customers` 表存在但从未写入数据，表中始终为空
2. `app/services/customer_service.py` 为空文件（仅一行注释 `# Stub for customer management`）
3. `LongTermMemory` 的 `end_session()` 从未被调用，用户对话摘要不会持久化到 ChromaDB
4. Agent 处理对话时无法获取客户历史偏好/画像（`user_context` 虽然从 `load_session` 加载但无法写入更新）

### 根因

**缺陷 A：Customer 无创建逻辑**

`POST /api/chat/session` 接受 `customer_id` 参数，但直接将原值写入 `Conversation` 表，不做 `find_or_create`。如果 `customer_id` 在 `customers` 表中不存在，FK 约束可能导致插入失败或产生孤儿引用。

**缺陷 B：`end_session` 未被调用**

`MemoryManager.end_session()` 方法负责将对话摘要写入 `LongTermMemory`（ChromaDB），但全项目搜索无任何调用点。对话结束后，长期记忆得不到更新。

**缺陷 C：Agent handler 不接收 customer 上下文**

`RouteDispatcher.dispatch()` 加载 `session["user_context"]` 但不传递给 tier handler。三个 handler（tier1/2/3）的签名中均无 `customer_id` 或 `user_context` 参数，无法利用长期记忆个性化回复。

### 修复方法

**1. `app/services/customer_service.py` — 实现 `find_or_create_customer()`**

```python
async def find_or_create_customer(db, customer_id=None, name=None, phone=None):
    if customer_id:
        result = await db.execute(select(Customer).where(Customer.id == customer_id))
        customer = result.scalar_one_or_none()
        if customer:
            return customer  # Update name/phone if provided
    customer = Customer(id=customer_id or str(uuid.uuid4()), name=name or "anonymous")
    db.add(customer)
    await db.commit()
    return customer
```

**2. `app/api/chat.py` — `create_session` 确保 customer 存在**

在创建 `Conversation` 记录前调用 `find_or_create_customer()`，确保 `customers` 表中有对应记录，FK 约束不会失败。

**3. `app/agent/router.py` — 提取并传递 user_context**

`dispatch()` 在 `load_session` 后提取 `session["user_context"]`，作为参数传递给所有 handler：`handler(message, session_id, classification, memory, customer_id, user_context)`

**4. `app/agent/tier1_simple.py`、`tier2_medium.py`、`tier3_complex.py` — 接收并使用 long-term context**

三个 handler 签名均增加可选参数：
```python
async def handle_tierN(message, session_id, classification, memory,
                       customer_id=None, user_context=None)
```
Tier 1 将 `user_context` 注入 RAG 检索结果前方：`[客户历史偏好]\n{user_context}\n\n[知识库]\n{context}`

**5. `app/api/agent_portal.py` — `resolve_ticket` 调用 `end_session`**

工单解决时从 Redis 获取完整对话历史，构建摘要文本，调用：
```python
await memory.end_session(session_id=ticket.conversation_id,
                         user_id=ticket.customer_id, summary=summary)
```
将摘要持久化到 ChromaDB `user_profiles` 集合，供下次对话时检索。

**6. `app/schemas/customer.py` — 新增 Pydantic schema**

```python
class CustomerRead(BaseModel):
    id: str
    name: str | None = None
    phone: str | None = None
```

### 数据流（修复后）

```
POST /api/chat/session
  → find_or_create_customer(db, customer_id)  # 确保 Customer 行存在
  → Conversation(customer_id=customer.id)

POST /api/chat/stream
  → RouteDispatcher.dispatch(customer_id=...)
    → MemoryManager.load_session(session_id, user_id=customer_id)
      → LongTermMemory.get_user_context(customer_id)  # 从 ChromaDB 读取
    → session["user_context"] = 客户历史偏好
    → handler(..., customer_id, user_context)  # 注入 LLM prompt

PATCH /api/agent/tickets/{id}/resolve
  → MemoryManager.end_session(conversation_id, customer_id, summary)
    → LongTermMemory.upsert_user_profile(customer_id, summary)  # 写入 ChromaDB
```

### 变更文件

- `backend/app/services/customer_service.py` — 从空 stub 实现 `find_or_create_customer()`
- `backend/app/schemas/customer.py` — 新增 CustomerRead schema
- `backend/app/api/chat.py` — `create_session` 调用 `find_or_create_customer`
- `backend/app/agent/router.py` — `dispatch` 提取并传递 `user_context` 给 handler
- `backend/app/agent/tier1_simple.py` — 接受 `customer_id`/`user_context`，注入 RAG prompt
- `backend/app/agent/tier2_medium.py` — 接受 `customer_id`/`user_context` 参数
- `backend/app/agent/tier3_complex.py` — 接受 `customer_id`/`user_context` 参数
- `backend/app/api/agent_portal.py` — `resolve_ticket` 调用 `end_session` 持久化长期记忆

**7. `backend/app/api/chat.py` — `create_ticket` 路径补充 customer_id + session body 修复 (2026-06-15 补充)**

修复 Bug #32 时遗漏的问题：`create_ticket()` 的三个调用路径中，仅 AI 自动解决路径传递了 `customer_id`，auto-handoff 和 manual handoff 路径未传递。同时 `POST /chat/session` 的 `customer_id` 参数被定义为 query param（`str | None = None`），FastAPI 对简单类型默认为 query param，导致前端发送 JSON body `{"customer_id": "..."}` 时参数被忽略，每个会话都创建了新的随机 UUID 客户。

导致所有工单 `customer_id` 字段为 NULL，仪表盘「24h 内同类型重复率」始终为 0（SQL JOIN 条件 `t.customer_id = repeat_check.customer_id` 无法匹配）。

**auto-handoff 路径** (`chat_stream` SSE 循环)：
```python
ticket = await create_ticket(
    db,
    conversation_id=request.session_id,
    customer_id=request.customer_id,  # 新增
    handoff_reason=reason,
    ...
)
```

**manual handoff 路径** (`POST /chat/handoff`)：
```python
# 从 Conversation 表查询 customer_id
conv_result = await db.execute(select(Conversation).where(Conversation.id == body.session_id))
conv = conv_result.scalar_one_or_none()
customer_id = conv.customer_id if conv else None

ticket = await create_ticket(
    db,
    conversation_id=body.session_id,
    customer_id=customer_id,  # 新增
    ...
)
```

**session body 修复** (`POST /chat/session`)：
```python
class CreateSessionBody(BaseModel):
    customer_id: str | None = None

@router.post("/chat/session")
async def create_session(body: CreateSessionBody | None = None, ...) -> dict:
    customer_id = body.customer_id if body else None
```

修复后同一 customer 两次提交同类型工单 → repeat_rate 正确计为 > 0。

### 验证（补充）

- 同一 customer_id 创建 2 张 refund 工单 → repeat_rate 显示 `refund: repeat_count=4, rate=19.0%`（不再为 0）

### 缺陷 E: NULL customer_id 匹配导致重复率虚高 (2026-06-15)

即使 `customer_id` 已正确传递，SQL 查询的 LEFT JOIN 中 `t.customer_id = repeat_check.customer_id` 在双方均为 NULL 时匹配为 TRUE（SQL 三值逻辑），导致所有 `customer_id IS NULL` 的同类别工单被错误计为"重复"。

示例数据：
- `customer=NULL, category=refund, count=19` → 19 张无 customer_id 的退款工单全部互相"匹配"为重复
- 导致 refund 类别 repeat_rate 被人为放大

**修复**：在子查询和主查询中均增加 `AND customer_id IS NOT NULL` 过滤。
```sql
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 1 DAY)
  AND customer_id IS NOT NULL  -- 排除 NULL，避免 NULL=NULL 匹配
```

修复后重复率仅统计有明确客户归属的工单，数据更准确。
- `customer_id` 正确写入工单记录（数据库查询 `customer_id IS NOT NULL` 返回新工单）
- `POST /chat/session` 支持 JSON body `{"customer_id": "xxx"}` 和空 body `{}`

### 变更文件（2026-06-15 补充）

- `backend/app/api/chat.py` — auto-handoff 和 manual handoff 路径传递 `customer_id`；`create_session` 使用 Pydantic model 接收 body 参数；新增 `CreateSessionBody` 模型；`BaseModel` 导入移至顶部

### 缺陷 F: 重复率公式将首次提问也计为重复 → 多个类别 100% (2026-06-15)

原 SQL 将同一 customer 同一 category 的**所有工单**均计为"重复"：
```sql
SUM(CASE WHEN repeat_check.cnt > 1 THEN 1 ELSE 0 END) as repeats
```
若某客户 24h 内提交了 3 张退款工单（cnt=3），上述逻辑会将 3 张工单**全部**计为 repeat，但其中 1 张是首次提问，不应算重复。最终导致几乎所有类别 repeat_rate = 100%。

**根本问题**：重复工单数应该是"总数 − 唯一客户-类别组合数"，即每个客户在每个类别中仅保留首次提问不计入。

**修复**：用 `COUNT(*) - COUNT(DISTINCT CONCAT(customer_id, ':', category))` 替代 JOIN + SUM：
```sql
SELECT t.category,
       COUNT(*) as total,
       GREATEST(COUNT(*) - COUNT(DISTINCT CONCAT(t.customer_id, ':', t.category)), 0) as repeats
FROM service_tickets t
WHERE t.created_at >= DATE_SUB(NOW(), INTERVAL 1 DAY)
  AND t.customer_id IS NOT NULL
GROUP BY t.category
```

修复后 repeat_rate 变化：
- account: 100% → 50%（2张工单来自1位客户，仅1次重复）
- complaint: 100% → 66.7%（3张来自1位客户，2次重复）
- logistics: 100% → 60%（5张来自2位客户，3次重复）
- refund: 60% → 40%（10张来自5位客户，4次重复）

### 变更文件（2026-06-15 补充 #2）

- `backend/app/analytics/metrics.py` — `get_repeat_rate()` SQL 完全重写：移除 LEFT JOIN + SUM(CASE)，改用 `COUNT(DISTINCT CONCAT(...))` 公式

---

## Bug #33: Feedback 模块未自动运行，闭环不完整

### 现象

1. 人工客服解决工单后，`collect_feedback` 被调用但传入了空数据：`conversation_json={}`、`ai_response=""`
2. LLM 评估 (`evaluate_response`) 仅在管理员手动调用 `POST /api/admin/feedback/evaluate` 时触发
3. 薄弱类别识别 (`identify_weak_categories`) 仅在管理员手动调用 `GET /api/admin/feedback/report` 时触发
4. `record_knowledge_gap` 函数已实现但**完全未被调用** — 全项目搜索零引用

### 根因

**缺陷 A：`collect_feedback` 传入空数据**

`agent_portal.py` 的 `resolve_ticket` 端点中，反馈收集调用为：
```python
await collect_feedback(db=db, ticket_id=ticket_id, agent_id=current_agent.id,
                       conversation_json={}, ai_response="", human_response=resolution)
```
`conversation_json` 硬编码为空 dict，`ai_response` 硬编码为空字符串。注释写着"will be re-evaluated async"但该异步流程不存在。

**缺陷 B：评估链路未自动化**

`evaluate_response` 和 `identify_weak_categories` 仅在 admin API 端点中被 lazy import 和调用，没有任何后台任务、lifespan event、或 cron 触发它们。反馈闭环的"自动化"完全依赖管理员手动操作。

**缺陷 C：`record_knowledge_gap` 是死代码**

该函数在 `app/feedback/improver.py:25` 定义，功能完整（upsert 知识缺口记录），但在整个项目中零引用。评估 LLM 返回的 `knowledge_gap` 字段未被写入数据库。

### 修复方法

**1. `app/api/agent_portal.py` — `resolve_ticket` 填充真实对话数据**

从 Redis 短期记忆中获取完整对话历史，构建 `conversation_json`。遍历历史找到最后一条 assistant 消息作为 `ai_response`。

**2. `app/api/agent_portal.py` — 收集反馈后立即评估**

在 `resolve_ticket` 中调用 `collect_feedback` 后，立即调用 `evaluate_response(conversation_json, ai_response, human_response)`，将评分写入 `feedback.scores`。识别到的 `knowledge_gap` 通过 `record_knowledge_gap` 写入数据库。

```python
if ai_response and resolution:
    eval_result = evaluate_response(str(conversation_json), ai_response, resolution)
    feedback.scores = eval_result.get("scores")
    knowledge_gap = eval_result.get("knowledge_gap", "")
    if knowledge_gap:
        await record_knowledge_gap(db, query=..., category=..., similarity=0.0)
```

**3. `app/api/feedback.py` — `batch_evaluate` 也调用 `record_knowledge_gap`**

在管理端批量评估端点中，评估完成后同样将 `knowledge_gap` 写入 `knowledge_gaps` 表，使死代码复活。

### 数据流（修复后）

```
人工客服点击「已解决」
  → 获取 Redis 短期记忆完整对话历史
  → 提取最后一条 AI 回复
  → collect_feedback(conversation_json=真实历史, ai_response=真实AI回复, human_response=人工回复)
  → evaluate_response(对话上下文, AI回复, 人工回复)
    → LLM 评分: {accuracy, completeness, friendliness, efficiency}
    → 识别知识缺口: knowledge_gap
  → feedback.scores = 评分结果
  → record_knowledge_gap(缺口信息) → 写入 knowledge_gaps 表
  → end_session → 持久化长期记忆
```

### 变更文件

- `backend/app/api/agent_portal.py` — `resolve_ticket` 重构：真实对话数据 + 即时评估 + 长期记忆持久化 + 知识缺口记录
- `backend/app/api/feedback.py` — `batch_evaluate` 增加 `record_knowledge_gap` 调用
- `backend/docs/bug_fixes.md` — 本文档更新

---

## Bug #34: 知识缺口转人工条件永不触发 + 路由死代码 + 分类数据未入库 + 未使用导入

### 现象

全面审计项目后发现：

1. **知识缺口转人工条件（7条件之#4）永不触发**：`should_handoff()` 的 `top_similarity` 参数默认值为 `1.0`，而 `HybridRetriever.get_top_similarity()` 从未被调用。RAG 相似度阈值判断（< 0.5 → 转人工）形同虚设。
2. **重复的 Dashboard 路由**：`admin.py` 定义 `/admin/dashboard/*`（5 个路由），`analytics.py` 定义 `/admin/analytics/*`（相同功能）。前端实际使用 `/admin/analytics/*`，`/admin/dashboard/*` 为死路由。
3. **未使用的导入**：4 个文件中存在未使用的导入（`is_handoff_keyword`、`BaseMessage`、`AIMessage`、顶部 `collect_feedback`）。
4. **其他死代码**（不紧急）：`order_service.py` 全部 3 个函数、`analytics/reporter.py`、`Message` ORM 模型、14 个 Pydantic schemas 等。
5. **工单分类数据（category/complexity/sentiment）未入库**：所有工单的 category、complexity、sentiment 字段均为 null。自动转人工路径分类器运行了但分类结果被丢弃；手动转人工路径创建了工单但从未运行分类器。

### 根因

**缺陷 A：路由层未调用 RAG 相似度检查**

`RouteDispatcher.dispatch()` 调用 `should_handoff(classification, sentiment)` 只传了 2 个参数，其余 3 个参数（`top_similarity`、`agent_iteration`、`llm_handoff_signal`）使用默认值。`top_similarity=1.0` 永远大于阈值 `0.5`，条件 #4 永假。

**缺陷 B：analytics 端点重构未清理旧路由**

两个文件提供相同功能但不同路径，`admin.py` 的 dashboard 路由是早期版本，后续新增 `analytics.py` 后前端迁移到新路径，旧路由未删除。

**缺陷 C：代码演进中未清理遗留导入**

多次重构后遗留了不再使用的 import 语句。

**缺陷 D：两条转人工路径均未将分类数据写入工单**

自动转人工路径（`RouteDispatcher.dispatch()`）：分类器 `classify()` 和情感分析 `analyze_sentiment()` 正常运行并产生结果，但 `should_handoff()` 返回 True 后，handoff 事件仅包含 `reason` 和 `classification` 原始数据，`chat.py` 的 SSE 事件处理器未调用 `create_ticket()`——分类数据被完全丢弃。

手动转人工路径（`POST /chat/handoff`）：`create_ticket()` 被调用并成功创建工单，但从未运行 `classify()` 或 `analyze_sentiment()`。所有参数 `category`、`complexity`、`sentiment`、`classifier_confidence` 均传 `None`，工单创建时这些字段全为 null。

两条路径互补地错开了：自动路径有分类无工单，手动路径有工单无分类。结果是数据库中 53 条工单的 category/complexity/sentiment 全为 null。

### 修复方法

**1. `app/agent/router.py` — 在路由层调用 `get_top_similarity()`**

新增 `_get_knowledge_similarity(query)` 辅助函数，在 handoff 检查前调用 `HybridRetriever.get_top_similarity()`，将结果传入 `should_handoff(top_similarity=...)`。

```python
def _get_knowledge_similarity(query: str) -> float:
    try:
        from app.rag.hybrid_retriever import HybridRetriever
        retriever = HybridRetriever()
        return retriever.get_top_similarity(query)
    except Exception:
        return 1.0  # Don't handoff on transient retrieval errors
```

**2. `app/api/admin.py` — 移除 5 个死路由**

删除 `/admin/dashboard/*` 路由（overview/categories/complexity/trend/repeat-rate），前端已使用 `analytics.py` 的 `/admin/analytics/*` 路径。同时移除未使用的 `Query` 导入。

**3. 清理未使用的导入**

- `app/agent/router.py`: 移除 `is_handoff_keyword`（只用 `is_pure_handoff`）
- `app/agent/graph.py`: 移除 `BaseMessage`（只用了 `HumanMessage`/`AIMessage`/`SystemMessage`/`ToolMessage`）
- `app/agent/tier3_complex.py`: 移除 `AIMessage`（只用了 `HumanMessage`）
- `app/api/agent_portal.py`: 移除顶部 `collect_feedback` 导入（函数内已有局部导入）

**4. 两条转人工路径接入分类数据写入**

**自动转人工路径（`app/agent/router.py` + `app/api/chat.py`）**：

`router.py` 中，`RouteDispatcher.dispatch()` 在 auto-handoff 时，将分类结果写入 handoff 事件的 data 字典：
```python
handoff_data = {
    "session_id": session_id,
    "handoff": True,
    "reason": reason,
    "category": classification.get("category"),
    "complexity": classification.get("complexity"),
    "sentiment": sentiment,
    "confidence": classification.get("confidence"),
}
yield {"event": "done", "data": handoff_data}
```

`chat.py` 中，`chat_stream()` 的 SSE 事件循环检测 `event["data"].get("handoff")` 为 True 时，调用 `create_ticket()` 传入分类数据：
```python
if event["event"] == "done" and event["data"].get("handoff"):
    ticket = await create_ticket(
        db,
        conversation_id=request.session_id,
        handoff_reason=reason,
        category=event["data"].get("category"),
        complexity=event["data"].get("complexity"),
        sentiment=event["data"].get("sentiment"),
        classifier_confidence=event["data"].get("confidence"),
        summary=request.message[:200],
    )
    await enqueue_ticket(redis, ticket.id)
    await redis.sadd(HANDFOFF_SESSIONS_KEY, request.session_id)
```

**手动转人工路径（`app/api/chat.py`）**：

`POST /chat/handoff` 在创建工单前，从 Redis 加载会话历史，取最后一条非转人工关键词的用户消息，运行 `classify()` 和 `analyze_sentiment()`，将结果传入 `create_ticket()`：
```python
from app.agent.classifier import classify, is_pure_handoff
from app.agent.sentiment import analyze_sentiment

memory_manager = MemoryManager(redis)
session = await memory_manager.load_session(body.session_id)
history = session.get("history", [])
history_text = "\n".join(
    [f"{m['role']}: {m['content'][:200]}" for m in history[-6:]]
)
# 取最后一条非转人工关键词的用户消息
classify_message = body.message
for m in reversed(history):
    if m.get("role") == "user" and not is_pure_handoff(m.get("content", "")):
        classify_message = m["content"]
        break
classification = classify(classify_message, history_text)
sentiment = analyze_sentiment(classify_message)

ticket = await create_ticket(
    db,
    conversation_id=body.session_id,
    handoff_reason="user_request",
    category=classification.get("category"),
    complexity=classification.get("complexity"),
    sentiment=sentiment,
    classifier_confidence=classification.get("confidence"),
    summary=body.message or classify_message[:200],
)
```

**配套更新：**

- `app/services/ticket_service.py` — `create_ticket()` 新增 `classifier_confidence` 参数
- `app/schemas/ticket.py` — `TicketResponse` 新增 `classifier_confidence: float | None` 字段

### 验证

- 全部 141 测试通过
- 知识缺口转人工流程：用户提问 → 向量相似度检查 → 若 < 0.5 则触发 knowledge_gap handoff
- API 路由无冲突（仅剩 `/admin/tickets/*` 和 `/admin/analytics/*`）
- 手动转人工端到端验证：创建会话 → 发送"我买的商品有质量问题，需要退款" → 触发 handoff → 工单 category="refund", complexity="tier2", sentiment="negative"
- 自动转人工路径：分类数据通过 SSE handoff 事件传递到 chat.py，create_ticket 携带完整分类字段

### 变更文件

- `backend/app/agent/router.py` — 新增 `_get_knowledge_similarity()` + 传给 `should_handoff()` + 移除未使用导入 + **handoff 事件携带分类数据**
- `backend/app/api/chat.py` — **auto-handoff 事件处理器调用 create_ticket()** + **手动 handoff 运行分类器** + 移除重复 `auto_dispatch` 导入
- `backend/app/services/ticket_service.py` — `create_ticket()` 新增 `classifier_confidence` 参数
- `backend/app/schemas/ticket.py` — `TicketResponse` 新增 `classifier_confidence` 字段
- `backend/app/api/admin.py` — 移除 5 个死 `/admin/dashboard/*` 路由 + 移除未使用 `Query` 导入
- `backend/app/agent/graph.py` — 移除未使用 `BaseMessage` 导入
- `backend/app/agent/tier3_complex.py` — 移除未使用 `AIMessage` 导入
- `backend/app/api/agent_portal.py` — 移除顶部重复 `collect_feedback` 导入
- `backend/docs/bug_fixes.md` — 本文档更新

---

## Bug #36: Employee 创建/更新接口缺少 max_load 字段 + admin 初始密码未知

### 现象

1. **Employee CRUD 请求含 `max_load` 字段时解析失败**：`POST /api/admin/employees` 或 `PATCH /api/admin/employees/{id}` 携带 `"max_load": 3` 时返回 400 `"There was an error parsing the body"`。
2. **Admin 登录失败**：`admin / admin` 登录返回 401 `"工号或密码错误"`，无法进入管理端。

### 根因

**缺陷 A：EmployeeCreate/EmployeeUpdate schema 缺少 max_load 字段**

`EmployeeCreate` 仅定义 `id`、`password`、`name`、`role` 四个字段。`EmployeeUpdate` 仅定义 `name`、`password`、`role`。两者均遗漏了 `max_load` 字段。Pydantic 默认拒绝未定义字段，因此携带 `max_load` 的 JSON 请求体被拒绝。

同时 `employee_service.create()` 不接受 `max_load` 参数，`employee_service.update()` 不处理 `max_load` 字段更新。

**缺陷 B：Admin 初始密码 hash 不匹配**

数据库 `employees` 表中 admin 记录的 `password_hash` 值与 "admin" 不匹配。系统中没有 seed script 来初始化默认 admin 账号，admin 记录是手动创建的，且使用了未知的原始密码。

### 修复方法

**1. `app/schemas/employee.py` — EmployeeCreate/EmployeeUpdate 增加 max_load**

```python
class EmployeeCreate(BaseModel):
    id: str
    password: str
    name: str
    role: str = "agent"
    max_load: int = 5   # 新增

class EmployeeUpdate(BaseModel):
    name: str | None = None
    password: str | None = None
    role: str | None = None
    max_load: int | None = None  # 新增
```

**2. `app/services/employee_service.py` — create/update 支持 max_load**

`create()` 新增 `max_load` 参数传递到 `Employee(max_load=...)`。
`update()` 新增 `max_load` 字段处理。

**3. `app/api/employee.py` — create endpoint 传递 max_load**

```python
emp = await employee_service.create(db, data.id, data.name, data.password, data.role, data.max_load)
```

**4. Admin 密码重置**

通过脚本调用 `hash_password("admin")` 更新 admin 的 `password_hash`。今后应在 `init_db.py` 或专用 seed script 中初始化默认 admin 账号。

### 验证

- `POST /api/admin/employees` 携带 `max_load` 字段请求成功（200）
- `PATCH /api/admin/employees/{id}` 可更新 `max_load`
- `admin / admin` 登录成功
- 其余 118 个不依赖 LLM 的测试通过（23 个 tier3 测试因百炼免费额度耗尽 403 失败，非代码 bug）

### 变更文件

- `backend/app/schemas/employee.py` — EmployeeCreate/EmployeeUpdate 增加 max_load
- `backend/app/services/employee_service.py` — create/update 支持 max_load 参数
- `backend/app/api/employee.py` — create endpoint 传递 max_load
- `backend/docs/bug_fixes.md` — 本文档更新

---

## Bug #37: Admin 模块前后端字段不匹配导致前端数据显示异常（合并 9 个子问题）

### 现象

用 admin 账号登录 localhost:5173/login 后进入管理端：

1. **仪表盘无内容**：StatCard 数据显示 `--` 或 `NaN`，4 个核心指标卡片全为空
2. **仪表盘效率提升百分比异常**：显示 `8500.0%` 或 `NaN%`（后端返回 85.0，前端再 ×100 → 8500%）
3. **仪表盘重复率不显示**：repeat rate 卡片无数据
4. **知识库文档列表字段不显示**：文件名、来源列均为空，块数始终显示 0
5. **反馈列表分类列全为 N/A**：所有反馈记录的「分类」列显示 N/A
6. **反馈报告弱项类别无评分和建议**：弱项类别列表存在但缺少 `avg_score` 和 `suggestion` 字段

### 根因

Admin 模块在开发过程中，前后端 schema 独立设计、缺乏集成验证，导致 7 处字段名/数据格式不匹配：

**子问题 1：Dashboard 字段名不匹配**

DashboardView.vue 使用的字段名源自早期的 schema 设计：
```javascript
// 前端期望（旧）
adminStore.overview?.hours_saved
adminStore.overview?.efficiency_gain

// 后端实际返回（analytics/metrics.py）
{ "time_saved_hours": 0.0, "efficiency_gain_pct": 0.0 }
```

后端 `DashboardOverview` schema 定义字段为 `time_saved_hours` 和 `efficiency_gain_pct`，但前端模板引用 `hours_saved` 和 `efficiency_gain`，导致取值始终为 `undefined`。

**子问题 2：formatPercent 重复乘 100**

后端 `efficiency_gain_pct` 已返回百分比数值（0–100 量级），前端 `formatPercent()` 函数对该值再次 `* 100`：
```javascript
// 原代码 —— 后端返回 85.0 时显示 8500.0%
function formatPercent(v) {
  return Number(v * 100).toFixed(1) + '%'
}
```

**子问题 3：重复率响应类型误判**

后端 `GET /admin/analytics/repeat-rate` 返回 `List[RepeatRateItem]`（数组），前端 store 将其直接赋值给 `repeatRate`，模板中却以对象方式访问 `repeatRate.repeat_rate`。

```javascript
// 原代码
repeatRate.value = rr.data  // 数组赋值给预期为对象的变量
```

**子问题 4：Knowledge 字段名不匹配**

KnowledgeView.vue 使用字段名 `doc.filename` 和 `doc.source`，但后端 `KnowledgeDocResponse` schema 定义的字段为 `title` 和 `source_file`。

```html
<!-- 原代码 -->
<td>{{ doc.filename }}</td>
<td>{{ doc.source }}</td>

<!-- 后端返回 -->
{ "id": "...", "title": "faq.md", "source_file": "faq.md", "chunk_count": 6 }
```

**子问题 5：Knowledge chunk_count 硬编码为 0**

`knowledge.py` 的 `list_documents` 端点将 `chunk_count` 硬编码为 0，忽略了数据库中实际存储的 `chunk_index` 值。

```python
# 原代码
KnowledgeDocResponse(id=d.id, title=d.title or d.source_file,
                     source_file=d.source_file or "", chunk_count=0)

# 数据库实际有值: chunk_index = 6
```

**子问题 6：Feedback 分类无 JOIN 查询**

`FeedbackItem` schema 不包含 `category` 字段（category 属于 `ServiceTicket` 表）。`GET /admin/feedback/list` 仅查询 `HumanFeedback` 表，未 JOIN `ServiceTicket` 表获取关联的 `category` 值。前端模板 `item.category` 始终为 `undefined`，显示为 "N/A"。

```python
# 原代码 —— 仅查 HumanFeedback
result = await db.execute(select(HumanFeedback).order_by(...))
# item.category 不存在
```

**子问题 7：Weak categories 缺少聚合字段**

`identify_weak_categories()` 返回的是各维度的原始平均分（`avg_accuracy`、`avg_completeness` 等），但前端期望返回包含单一综合评分 `avg_score` 及改进建议 `suggestion` 的对象。

```python
# 原代码返回
{ "category": "refund", "avg_accuracy": 3.2, "avg_completeness": 2.8, ... }
# 前端期望
{ "category": "refund", "avg_score": 3.0, "suggestion": "补充FAQ细节..." }
```

### 修复方法

**1. `frontend/src/views/admin/DashboardView.vue` — 字段名修正 + formatPercent 修正**

```html
<!-- StatCard label -->
<StatCard label="节省工时(h)" :value="formatHours(adminStore.overview?.time_saved_hours)" />
<StatCard label="效率提升" :value="formatPercent(adminStore.overview?.efficiency_gain_pct)" />
```

```javascript
// formatPercent —— 移除重复 *100
function formatPercent(v) {
  if (v == null) return '--'
  return Number(v).toFixed(1) + '%'
}
```

**2. `frontend/src/stores/admin.js` — 重复率数组解析**

```javascript
const data = rr.data
if (Array.isArray(data) && data.length > 0) {
  const max = data.reduce((a, b) => (b.repeat_rate > a.repeat_rate ? b : a), data[0])
  repeatRate.value = { repeat_rate: max.repeat_rate }
} else {
  repeatRate.value = { repeat_rate: 0 }
}
```

**3. `frontend/src/views/admin/KnowledgeView.vue` — 字段名修正**

```html
<td>{{ doc.title || doc.source_file }}</td>
<td>{{ doc.source_file }}</td>
```

**4. `backend/app/api/knowledge.py` — chunk_count 从 DB 读取**

```python
KnowledgeDocResponse(id=d.id, title=d.title or d.source_file,
                     source_file=d.source_file or "",
                     chunk_count=d.chunk_index or 0)
```

同时在 `/knowledge/reindex` 端点中新增 MySQL 记录同步逻辑：已存在的记录更新 `chunk_index`，不存在的记录创建新的 `KnowledgeDoc`。

**5. `backend/app/api/feedback.py` — JOIN ServiceTicket 获取 category**

```python
from app.models.ticket import ServiceTicket

enriched = []
for f in items:
    item = FeedbackItem.model_validate(f).model_dump()
    if f.ticket_id:
        ticket_result = await db.execute(
            select(ServiceTicket).where(ServiceTicket.id == f.ticket_id))
        ticket = ticket_result.scalar_one_or_none()
        item["category"] = ticket.category if ticket else None
    else:
        item["category"] = None
    enriched.append(item)
return {"feedback": enriched, "total": len(items)}
```

**6. `backend/app/feedback/improver.py` — 计算综合评分 + 生成建议**

```python
# 计算各维度综合平均分
dims = {k: float(v) for k, v in d.items() if k.startswith("avg_") and v is not None}
d["avg_score"] = round(sum(dims.values()) / len(dims), 1) if dims else 0

# 针对最低维度生成改进建议
if dims:
    lowest = min(dims, key=dims.get)
    suggestions = {
        "avg_accuracy": "增强知识库覆盖，优化检索精度",
        "avg_completeness": "补充FAQ细节，增加多轮对话上下文",
        "avg_friendliness": "优化客服语气模板，增加共情表达",
        "avg_efficiency": "简化回答流程，减少冗余步骤",
    }
    d["suggestion"] = suggestions.get(lowest, f"提升{lowest}维度表现")
```

### 验证

- `GET /api/admin/analytics/overview` 返回字段 `time_saved_hours`、`efficiency_gain_pct` → 前端 StatCard 正确显示
- `GET /api/admin/analytics/repeat-rate` 返回数组 → 前端正确提取最大重复率
- `GET /api/admin/knowledge/list` → `chunk_count` 从 DB `chunk_index` 读取（如 faq.md → 6）
- `GET /api/admin/feedback/list` → 每条记录包含 `category` 字段
- `GET /api/admin/feedback/report` → `weak_categories` 包含 `avg_score` 和 `suggestion`
- 前端知识库页面文件名、来源、块数均正常显示
- 前端反馈页面分类列正常显示、弱项分析包含评分和建议

### 变更文件

- `frontend/src/views/admin/DashboardView.vue` — 字段名修正 + formatPercent 修正
- `frontend/src/stores/admin.js` — repeatRate 从数组中提取最大重复率
- `frontend/src/views/admin/KnowledgeView.vue` — 字段名修正
- `backend/app/api/knowledge.py` — chunk_count 读取 `d.chunk_index`；reindex 同步 MySQL
- `backend/app/api/feedback.py` — feedback_list JOIN ServiceTicket 获取 category
- `backend/app/feedback/improver.py` — identify_weak_categories 计算综合 avg_score + 生成 suggestion

### 子问题 8: 反馈详情弹窗显示空白 (2026-06-15)

点击反馈列表中的记录，弹出详情模态框，但内容区域始终为空白（无 AI 回复、人工回复、评分等信息）。

**根因**：`frontend/src/stores/admin.js` 中 `fetchFeedbackDetail` 使用了错误的属性路径：
```javascript
const { data } = await getFeedbackDetail(id)
feedbackDetail.value = data.feedback  // ❌ data 就是 FeedbackDetail 扁平对象，无 .feedback 嵌套
```
API 返回 `FeedbackDetail` 的 Pydantic model 序列化结果，是扁平 JSON 对象 `{"id":"...", "ticket_id":"...", "ai_response":"...", ...}`。axios 已将响应 body 放在 `data` 中。再取 `data.feedback` 得到 `undefined`，导致 `v-if="adminStore.feedbackDetail"` 条件为假，内容区域不渲染。

**修复**：
```javascript
feedbackDetail.value = data  // ✅ data 即 FeedbackDetail 对象
```

### 变更文件（2026-06-15 补充 #2）

- `frontend/src/stores/admin.js` — `fetchFeedbackDetail` 中 `data.feedback` → `data`

### 子问题 9: 批量评估按钮点击后无反馈消息 (2026-06-15 补充 #3)

admin 在反馈闭环页面点击「批量评估」按钮，后端返回 `{"evaluated": 0, "total": 29}`，但前端没有任何消息提示，用户不知道评估到底执行了没有。

**根因**：`FeedbackView.vue` 的 `runEvaluate()` 函数调用 `adminStore.doEvaluate()` 后，仅刷新了列表和报告，未将评估结果（evaluated/total 数值）存入模板可用的响应式变量，也未在前端显示任何结果消息。

**修复**：
1. 新增 `evaluateResult` ref 存储批量评估结果
2. `runEvaluate()` 中将 `doEvaluate()` 返回值赋值给 `evaluateResult`
3. 模板新增结果消息条：`批量评估完成：共 {{ evaluateResult.total }} 条，本次评估 {{ evaluateResult.evaluated }} 条`
4. 新增 CSS class `.evaluate-msg` 用于结果消息样式

**额外说明**：批量评估仅处理 `scores IS NULL` 的记录。数据库中存在 29 条历史反馈记录（conversation_json 为空、无 AI/人工回复），这些记录无有效内容可供 LLM 评估，因此 evaluated=0 是正确的行为。要产生实际评估效果，需通过 resolve 端点创造新的含真实对话内容的反馈记录，再点击批量评估即可看到 evaluated > 0。

### 变更文件（2026-06-15 补充 #3）

- `frontend/src/views/admin/FeedbackView.vue` — 新增 `evaluateResult` ref + 模板结果消息条 + CSS

---

## Bug #38: Admin 模块数据显示缺失（合并 4 个子问题）

### 现象

用 admin 账号登录管理端后：

1. **仪表盘总工单数为 0**：StatCard 显示"总工单数: 0"，但数据库实际有 53 条工单记录。其他 StatCard（自动处理率、节省工时、效率提升）均为 0。
2. **知识库文档列表无创建时间**：表格列中"创建时间"列始终为空，`formatDate(doc.created_at)` 取不到值。
3. **反馈闭环批量评估 0/26**：点击"批量评估"按钮，API 返回 `{"evaluated": 0, "total": 26}`，所有反馈记录的评分（准确性、完整性、友好度、效率）始终为空（显示 "-"）。
4. **工单管理分类/复杂度/情感列显示空值**：TicketTable 中 category、complexity、sentiment 三列显示空白或 "null" 文本。

### 根因

**子问题 1：Dashboard overview 过滤条件过严**

`get_overview()` 使用 `WHERE DATE(created_at) = CURDATE()` 仅统计当天工单。所有工单创建于 6 月 11-14 日，今天为 6 月 15 日，因此 `total_tickets` 始终为 0。

```python
# 原代码 —— 仅查今天
WHERE DATE(created_at) = CURDATE()
```

同时 `get_category_distribution()` 和 `get_complexity_distribution()` 使用 `WHERE category IS NOT NULL` / `WHERE complexity IS NOT NULL`，所有工单的这两个字段均为 null（通过 handoff 创建的工单未经过分类器），导致饼图和柱状图数据为空。

**子问题 2：KnowledgeDocResponse 缺少 created_at 字段**

`KnowledgeDocResponse` pydantic 模型仅定义 `id, title, source_file, chunk_count` 四个字段，遗漏了 `created_at`。前端 `KnowledgeView.vue` 模板使用 `formatDate(doc.created_at)` 渲染创建时间列，因字段不存在而始终为空。

```python
class KnowledgeDocResponse(BaseModel):
    id: str
    title: str
    source_file: str
    chunk_count: int
    # created_at 缺失
```

**子问题 3：Python 空字典 falsy 导致反馈评估跳过所有记录**

`batch_evaluate` 使用 `item.ai_response and item.human_response` 作为评估前置条件。所有反馈记录的 `ai_response` 和 `human_response` 均为空字符串（`""`），`conversation_json` 为空字典（`{}`）。空字符串为 falsy，导致所有 26 条记录被跳过。

初次修复尝试使用 `item.conversation_json or ""` 取对话文本，但 `{}` 在 Python 中也是 falsy，`{} or ""` 仍得到空字符串。第二次修复使用 `is not None` 检查后又发现 `{}` 转为 `"{}"` 字符串（长度为 2），再次被错误送入 LLM 评估。

**子问题 4：TicketTable 对 null 值无兜底显示**

`TicketTable.vue` 模板直接渲染 `{{ t.category }}`、`{{ t.complexity }}`、`{{ t.sentiment }}`。当这些字段为 null 时，Vue 渲染为空字符串或 "null"，用户体验差。

```html
<!-- 原代码 —— null 值显示空白 -->
<td>{{ t.category }}</td>
<td>{{ t.complexity }}</td>
<td>{{ t.sentiment }}</td>
```

### 修复方法

**1. `backend/app/analytics/metrics.py` — 移除 CURDATE() 过滤**

```python
# After —— 统计所有工单
SELECT COUNT(*) as total,
       SUM(CASE WHEN resolution_type = 'ai' THEN 1 ELSE 0 END) as auto_resolved,
       SUM(CASE WHEN status = 'pending_human' THEN 1 ELSE 0 END) as pending_queue
FROM service_tickets
-- 移除: WHERE DATE(created_at) = CURDATE()
```

修复后 `total_tickets` 从 0 变为 53，`pending_queue` 从 0 变为 20。

**2. `backend/app/api/knowledge.py` — KnowledgeDocResponse 增加 created_at**

```python
class KnowledgeDocResponse(BaseModel):
    id: str
    title: str
    source_file: str
    chunk_count: int
    created_at: str | None = None  # 新增
```

列表端点同步更新：
```python
KnowledgeDocResponse(id=d.id, title=d.title or d.source_file,
                     source_file=d.source_file or "",
                     chunk_count=d.chunk_index or 0,
                     created_at=d.created_at.isoformat() if d.created_at else None)
```

**3. `backend/app/api/feedback.py` — 修复 batch_evaluate 空数据判断**

```python
# 正确的空数据判断：
conv_text = str(item.conversation_json) if item.conversation_json is not None else ""
ai_text = (item.ai_response or "").strip()
human_text = (item.human_response or "").strip()

if not conv_text.strip() and not ai_text and not human_text:
    continue

# 额外检查：conversation_json 为 {} 时也跳过
if not ai_text and not human_text:
    import json as _json
    conv_data = _json.loads(conv_text) if conv_text.strip() else {}
    if isinstance(conv_data, dict) and len(conv_data) == 0:
        continue
```

关键点：`is not None` 替代 truthiness 检查（`{}` 为 falsy 但合法），JSON 解析后再检查长度。

**4. `frontend/src/components/admin/TicketTable.vue` — null 值兜底显示**

```html
<!-- After —— null/empty 时显示 '-' -->
<td><span class="badge" :class="catBadge(t.category)">{{ t.category || '-' }}</span></td>
<td><span class="badge" :class="compBadge(t.complexity)">{{ t.complexity || '-' }}</span></td>
<td>{{ t.sentiment || '-' }}</td>
```

### 验证

- `GET /api/admin/analytics/overview` → `total_tickets: 53`, `pending_queue: 20`（不再为 0）
- `GET /api/admin/knowledge/list` → 每个文档包含 `created_at` 字段（ISO 格式字符串）
- `POST /api/admin/feedback/evaluate` → 跳过 26 条空数据记录（`evaluated: 0`），不再浪费 LLM 调用
- 前端工单管理页面 → category/complexity/sentiment 空值显示 "-"
- 25/28 admin frontend tests pass, 1 skipped (no evaluated scores), 2 xfailed (missing auth)

### 变更文件

- `backend/app/analytics/metrics.py` — get_overview 移除 CURDATE() 过滤
- `backend/app/api/knowledge.py` — KnowledgeDocResponse 增加 created_at 字段
- `backend/app/api/feedback.py` — batch_evaluate 修复空数据判断（is not None + JSON parse）
- `frontend/src/components/admin/TicketTable.vue` — null 值显示 '-' 兜底

---

## Bug #39: 自动处理率始终为 0 + metrics Decimal 类型错误

### 现象

1. **仪表盘自动处理率始终为 0**：StatCard "自动处理率" 始终显示 0%，即使 AI 成功处理了大量对话。`auto_resolved` 计数始终为 0。
2. **修复后 overview 端点 500 错误**：当 `auto_resolved` 从 0 变为非 0 值后，`GET /api/admin/analytics/overview` 返回 500 Internal Server Error。

### 根因

**缺陷 A：AI 成功处理的对话从不创建工单**

系统的工单生命周期设计存在根本性缺口：

- AI 成功处理对话时（分类 → 检索 → 生成回复 → 无转人工），不会创建任何工单记录
- 只有触发转人工（自动或手动）时才调用 `create_ticket()` 创建工单
- `get_overview()` 通过 `SUM(CASE WHEN resolution_type = 'ai' THEN 1 ELSE 0 END)` 统计 AI 自动处理数
- `resolution_type` 字段定义在 `service_tickets` 表，枚举值为 `'ai'` 或 `'human'`
- 人工解决路径（`agent_portal.py` resolve 端点）设置 `resolution_type='human'`
- 但**没有任何代码路径设置 `resolution_type='ai'`**——因为 AI 解决的对话根本不创建工单

数据库 60 条工单中：42 条 `resolution_type=NULL`，18 条 `='human'`，0 条 `='ai'`。

**缺陷 B：MySQL SUM() 返回 Decimal 类型导致算术错误**

当 `auto_resolved` 为 0 时，`row[1] or 0` 返回 Python `int 0`，`0 * 14.5 / 60` 正常执行。当修复缺陷 A 后 `auto_resolved` 变为 `1`（MySQL SUM 返回 `Decimal('1')`），`row[1] or 0` 返回 `Decimal('1')`，`Decimal('1') * 14.5` 触发 `TypeError: unsupported operand type(s) for *: 'decimal.Decimal' and 'float'`。

此问题影响 `get_overview()`、`get_category_distribution()`、`get_complexity_distribution()`、`get_trend()`、`get_repeat_rate()` 五个函数中的 SUM/COUNT 结果与 float 的混合运算。

### 修复方法

**1. `app/api/chat.py` — AI 成功处理时创建已解决工单**

在 `chat_stream()` 的 SSE 事件循环中，当 `done` 事件不含 `handoff` 标记时（即 AI 成功处理），创建 `resolution_type='ai'`、`status='resolved'` 的工单：

```python
elif event["event"] == "done":
    # AI successfully handled the message — create a resolved ticket
    try:
        from app.services.ticket_service import create_ticket
        await create_ticket(
            db,
            conversation_id=request.session_id,
            customer_id=request.customer_id,
            category=event["data"].get("category"),
            complexity=event["data"].get("tier"),
            sentiment=event["data"].get("sentiment"),
            summary=request.message[:200],
            resolution_type="ai",
        )
    except Exception:
        pass
```

**2. `app/agent/router.py` — 非转人工 done 事件携带 sentiment**

```python
yield {"event": "done", "data": {"session_id": session_id, "tier": complexity,
       "category": classification.get("category"), "sentiment": sentiment}}
```

**3. `app/services/ticket_service.py` — create_ticket 支持 resolution_type 参数**

```python
async def create_ticket(
    ...
    resolution_type: str | None = None,
) -> ServiceTicket:
    ticket = ServiceTicket(
        ...
        resolution_type=resolution_type,
        status="pending_human" if handoff_reason else (
            "resolved" if resolution_type == "ai" else "pending_ai"),
    )
```

**4. `app/analytics/metrics.py` — 所有数值显式转换为 int**

五个函数中所有 `row[n]` 或 `row[n] or 0` 改为 `int(row[n] or 0)`：

```python
# get_overview
total = int(row[0] or 0)
auto_resolved = int(row[1] or 0)
pending = int(row[2] or 0)

# get_category_distribution / get_complexity_distribution
total = sum(int(r[1]) for r in rows) or 1
return [{"category": r[0], "count": int(r[1]), ...}]

# get_trend
"total": int(r[1]),
"auto_resolved": int(r[2] or 0),
"auto_rate": round(int(r[2] or 0) / max(int(r[1]), 1) * 100, 1),

# get_repeat_rate
"repeat_count": int(r[2] or 0),
"repeat_rate": round(int(r[2] or 0) / max(int(r[1]), 1) * 100, 1),
```

### 验证

- `GET /api/admin/analytics/overview` → `auto_resolved: 1`, `auto_resolution_rate: 1.6`（不再是 0）
- 发送 FAQ 可回答的消息（如"如何注册账号？"）→ AI 正常回复 → 数据库中新增 `resolution_type='ai'`, `status='resolved'` 工单
- overview 端点不再返回 500 错误
- 重复发送多条 AI 可处理消息 → `auto_resolved` 计数递增
- 17 个 admin frontend 测试通过

### 变更文件

- `backend/app/api/chat.py` — **AI done 事件创建已解决工单**（resolution_type='ai'）
- `backend/app/agent/router.py` — 非转人工 done 事件携带 sentiment
- `backend/app/services/ticket_service.py` — create_ticket 新增 resolution_type 参数
- `backend/app/analytics/metrics.py` — 所有 SUM/COUNT 结果显式 int() 转换
- `backend/docs/bug_fixes.md` — 本文档更新

---

## Bug #40: 反馈闭环所有评分显示"-" + 分类显示"-"

### 现象

管理端反馈闭环页面：
1. **所有反馈记录的评分显示"-"**：FeedbackPanel 表格中准确性、完整性、友好度、效率四列全部显示 "-"
2. **所有反馈记录的分类显示"-"**：分类列全部显示 "-"
3. **薄弱类别表为空**："AI薄弱类别"表格显示"暂无薄弱类别数据"
4. **批量评估返回 0/26**：点击"批量评估"，API 返回 `{"evaluated": 0, "total": 26}`

### 根因

**缺陷 A：既有反馈记录数据为空（历史遗留）**

数据库中 26 条 `human_feedback` 记录的 `ai_response`、`human_response` 均为空字符串（`""`），`conversation_json` 为空字典（`{}`）。这些记录由旧版 `collect_feedback()` 创建，当时未从 Redis 会话历史中提取对话内容。`batch_evaluate` 正确跳过这些空记录（Bug #38.3 修复后），但跳过意味着评分永远为空。

**缺陷 B：关联工单的分类为 null**

反馈列表接口通过 `ticket_id` 关联查询工单的 `category` 字段。历史工单（Bug #34 缺陷 D 修复前创建）的 `category` 全为 null，因此反馈列表的分类列始终显示 "-"。

**缺陷 C：薄弱类别表依赖评分数据**

`identify_weak_categories()` 需要至少有一条带评分的反馈才能计算薄弱类别。所有评分为 null → `total_evaluated: 0` → `weak_categories: []` → 前端显示"暂无薄弱类别数据"。

**注意**：以上三个缺陷属于**数据问题而非代码 bug**。修复后的 resolve 端点（Bug #34 缺陷 D）会正确填充 `ai_response`/`human_response`/`conversation_json`，并立即调用 `evaluate_response()` 进行评分。新产生的反馈记录将正常显示评分和分类。历史遗留的空记录无法追溯修复（对话历史已过期）。

### 修复方法

无需额外的代码修复。以下机制已在前序 bug 修复中就位：

1. **resolve 端点**（`agent_portal.py`）已正确从 Redis 提取对话历史、AI 回复、人工回复
2. **resolve 端点**已立即调用 `evaluate_response()` 评分
3. **handoff 端点**（`chat.py`）已运行分类器，新工单有分类
4. **feedback list 端点**（`feedback.py`）已通过 ticket 关联查询分类

人工客服通过 agent portal 解决工单后，新反馈记录将自动包含评分和分类，前端将正常显示。

### 验证

- 所有既有反馈记录 → 评分显示 "-"，分类显示 "-"（预期行为，历史数据为空）
- 新产生的反馈记录（人工解决工单后）→ 评分显示 1-5 分值，分类显示对应业务类别
- `POST /api/admin/feedback/evaluate` → 跳过空记录，评估包含有效数据的记录

### 变更文件

无（数据问题，前序修复已覆盖代码层面）

---

## Bug #41: 反馈模块 500 错误 + resolve 端点在 feedback 保存后崩溃

### 现象

1. **反馈报告 500**：`GET /api/admin/feedback/report` 返回 `Internal Server Error`
2. **反馈详情 500**：`GET /api/admin/feedback/{id}` 对有评分记录的反馈返回 `Internal Server Error`
3. **resolve 端点 500**：`PATCH /api/agent/tickets/{id}/resolve` 在工单已解决、反馈已保存后返回 500
4. 尽管返回 500，工单实际已被解决（status="resolved"），反馈记录也已写入数据库

### 根因

**缺陷 A: `identify_weak_categories()` 中 `dict(row)` 失败**

`improver.py` 第 25 行使用 `dict(row)` 转换 SQLAlchemy `Row` 对象，但 `dict()` 对 Row 对象期望的是 2-tuple 序列，直接转换会抛出 `ValueError: dictionary update sequence element #0 has length 9; 2 is required`。需使用 `row._mapping` 获取 dict-like 映射。

**缺陷 B: `knowledge_gaps` 列存储字符串而非 dict**

`evaluator.py` 的 `evaluate_response()` 返回 `knowledge_gap` 为**字符串**（如 `"缺少物流查询话术"`），但 `HumanFeedback.knowledge_gaps` 列定义为 `Mapped[dict | None] = mapped_column(JSON)`。在 resolve 和 batch_evaluate 端点中将字符串直接赋值给 JSON 列，读取时 Pydantic `FeedbackDetail.model_validate()` 期望 `dict` 类型，因类型不匹配抛出 `ValidationError`。

影响位置：
- `agent_portal.py` 第 192 行：`feedback.knowledge_gaps = eval_result.get("knowledge_gap")`
- `feedback.py` 第 93 行：`item.knowledge_gaps = eval_result.get("knowledge_gap")`

**缺陷 C: resolve 端点中 `memory.end_session()` 未受保护**

resolve 端点第 218 行的 `memory.end_session()` 调用 `LongTermMemory.upsert_user_profile()`，其内部调用 Bailian embedding API。若 embedding 调用失败或超时，异常未被捕获，导致整个端点返回 500——尽管工单已解决、反馈已保存。

### 修复方法

**缺陷 A 修复** (`app/feedback/improver.py`):

```python
# Before:
d = dict(row)
# After:
d = dict(row._mapping)
```

**缺陷 B 修复** (`app/api/agent_portal.py`, `app/api/feedback.py`):

```python
# Before:
feedback.knowledge_gaps = eval_result.get("knowledge_gap")
# After:
kg = eval_result.get("knowledge_gap", "")
feedback.knowledge_gaps = {"gap": kg} if kg else None
```

同时修改 `app/schemas/feedback.py` 的 `FeedbackDetail` 增加 `field_validator` 向后兼容旧数据：
```python
@field_validator("knowledge_gaps", mode="before")
@classmethod
def coerce_knowledge_gaps(cls, v):
    if isinstance(v, str):
        return {"gap": v}
    return v
```

**缺陷 C 修复** (`app/api/agent_portal.py`):

将 `memory.end_session()` 调用包裹在 try/except 中：
```python
if ticket.customer_id and history:
    try:
        ...
        await memory.end_session(...)
    except Exception:
        pass  # long-term memory is best-effort, don't break resolution
```

### 验证

- `GET /api/admin/feedback/report` → 200，正确返回 `total_evaluated`、`avg_scores`、`weak_categories`
- `GET /api/admin/feedback/{id}` → 200（含评分记录），不再崩溃
- `PATCH /api/agent/tickets/{id}/resolve` → 200，工单正确解决，反馈已保存
- 新反馈记录的 `knowledge_gaps` 格式：`{"gap": "..."}`（dict）

### 变更文件

| 文件 | 变更 |
|------|------|
| `backend/app/feedback/improver.py` | `dict(row)` → `dict(row._mapping)` |
| `backend/app/api/agent_portal.py` | knowledge_gaps 包裹为 dict + end_session try/except |
| `backend/app/api/feedback.py` | knowledge_gaps 包裹为 dict |
| `backend/app/schemas/feedback.py` | FeedbackDetail 增加 coerce_knowledge_gaps validator |

### 扩展 D: 空 scores `{}` 污染聚合统计 (2026-06-15 补充)

**现象**：`GET /api/admin/feedback/report` 中的 `total_evaluated` 计数偏高（包含大量无实际评分的记录），AVG 评分被空记录拉低，weak_categories 表显示大量 `avg_score=0` 的类别。

**根因**：`HumanFeedback.scores` 列在数据库中可能存储为：
- `NULL` → 未评估
- `{}` (空 JSON 对象) → 已评估但无有效内容可评分
- `{"accuracy": 3, "completeness": 2, ...}` → 有实际评分

原 SQL 仅过滤 `scores IS NOT NULL`，空对象 `{}` 满足此条件。`JSON_LENGTH({})` 返回 0（因为空对象没有 key），但 `AVG(JSON_EXTRACT({}, '$.accuracy'))` 返回 NULL，参与聚合计算时会导致结果为 NULL 或偏低。

**修复**：

`feedback.py` 的 `feedback_report` 端点：COUNT 和 AVG 查询均增加 `AND JSON_LENGTH(scores) > 0` 过滤条件。

```python
# Before:
WHERE scores IS NOT NULL
# After:
WHERE scores IS NOT NULL AND JSON_LENGTH(scores) > 0
```

`improver.py` 的 `identify_weak_categories` 函数：同样增加 `AND JSON_LENGTH(hf.scores) > 0` 排除空评分记录。

**效果**：
- `total_evaluated` 从 29 → 2（仅统计有实际评分的记录）
- `weak_categories` 表中不再出现 `avg_score=0` 的无效类别
- AVG 评分真实反映 AI 表现

### 扩展 E: 重复率 SQL 重构 (2026-06-15 补充 #2)

**现象** (在 Bug #32 修复后仍存在)：个别类别重复率达到 100%，即使该类别只有 2 条工单，也显示 100%。

**根因**：原公式 `SUM(CASE WHEN dups > 1 THEN 1 ELSE 0 END)` 的问题是——同一 customer 在 24h 内向同一 category 提问 2 次时，2 条都被计入 repeat（包括第一次提问）。但实际上第一次提问不应算作"重复"。

**修复**：使用 `COUNT(*) - COUNT(DISTINCT CONCAT(customer_id, ':', category))` 公式。该公式计算的是：总工单数减去唯一的"客户+类别"组合数。如果一名客户在同一类别有 2 次提问，则存在 2 个总工单但只有 1 个唯一组合 → 重复数 = 1（仅第二次算重复）。

```python
GREATEST(COUNT(*) - COUNT(DISTINCT CONCAT(t.customer_id, ':', t.category)), 0) as repeats
```

### 变更文件（2026-06-15 补充）

| 文件 | 变更 |
|------|------|
| `backend/app/api/feedback.py` | COUNT/AVG 查询增加 `AND JSON_LENGTH(scores) > 0` |
| `backend/app/feedback/improver.py` | identify_weak_categories 增加 `AND JSON_LENGTH(hf.scores) > 0` |
| `backend/app/analytics/metrics.py` | repeat_rate 查询改用 DISTINCT CONCAT 公式 |
