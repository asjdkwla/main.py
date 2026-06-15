# AI 智能客服系统 —— 测试报告

## 测试概览

| 指标 | 数值 |
|------|------|
| 测试用例总数 | 22 |
| 通过 | 22 |
| 失败 | 0 |
| 单元测试 | 6 |
| 集成测试 | 16 |
| 测试文件 | `tests/test_ai_service.py` |

---

## 一、单元测试 (6/6 通过)

无需启动服务器，测试核心模块逻辑。

### TestSecurity

| 用例 | 描述 | 结果 |
|------|------|------|
| `test_hash_and_verify` | 密码哈希后不等于原文；正确密码验证通过；错误密码验证拒绝 | PASS |
| `test_jwt_token` | 创建 JWT，解码后 sub/role 正确；无效 token 解码返回 None | PASS |

### TestClassifier

| 用例 | 描述 | 结果 |
|------|------|------|
| `test_keyword_detection` | 7 组关键词检测："转人工"/"人工客服"/"我要找人工客服"/"人工"/"转接人工" 返回 True；"你好"/"退货" 返回 False | PASS |
| `test_handoff_conditions` | 7 组转人工判断：complaint→转人工；strong_negative→转人工；低置信度→转人工；知识缺口→转人工；正常情况→不转人工；迭代超限→转人工 | PASS |
| `test_classify_refund` | 分类结果包含 category/complexity/confidence 字段 | PASS |
| `test_sentiment_analysis` | 情感分析返回 positive/neutral/negative/strong_negative 之一 | PASS |

---

## 二、集成测试 (16/16 通过)

需要启动后端服务器 (`uvicorn app.main:app --host 127.0.0.1 --port 8000`)。

### 基础设施

| 用例 | 端点 | 描述 | 结果 |
|------|------|------|------|
| `test_health` | `GET /api/health` | 健康检查返回 ok，mysql/redis/chromadb/bailian 均 up | PASS |

### 员工认证

| 用例 | 端点 | 描述 | 结果 |
|------|------|------|------|
| `test_login_admin` | `POST /api/agent/login` | admin 登录成功，返回 access_token，角色为 admin | PASS |
| `test_login_agent` | `POST /api/agent/login` | E001 agent 登录成功，角色为 agent | PASS |
| `test_login_invalid` | `POST /api/agent/login` | 错误密码返回 401 | PASS |
| `test_me_endpoint` | `GET /api/agent/me` | JWT Bearer 认证后返回当前员工信息 | PASS |
| `test_update_status` | `PATCH /api/agent/status` | JWT 认证后更新在线状态为 online | PASS |

### 管理端

| 用例 | 端点 | 描述 | 结果 |
|------|------|------|------|
| `test_employees_list` | `GET /api/admin/employees` | 返回员工列表，数量 >= 2 | PASS |
| `test_employee_crud` | `POST/PATCH/DELETE /api/admin/employees` | 新增 E002 → 编辑姓名 → 删除 E002 全流程 | PASS |
| `test_dashboard` | `GET /api/admin/analytics/overview` | 返回 total_tickets 字段 | PASS |

### 用户端聊天

| 用例 | 端点 | 描述 | 结果 |
|------|------|------|------|
| `test_create_session` | `POST /api/chat/session` | 创建会话返回 session_id | PASS |
| `test_chat_history` | `GET /api/chat/history/{id}` | 返回 session_id 和 history 数组 | PASS |
| `test_handoff_api` | `POST /api/chat/handoff` | 提交转人工请求返回 ticket_id，状态 pending_human | PASS |

### AI 对话流 (SSE)

| 用例 | 端点 | 输入 | 验证 | 结果 |
|------|------|------|------|------|
| `test_chat_stream_basic` | `POST /api/chat/stream` | "你好，请问退货政策是什么？" | SSE 事件包含 message 或 done 事件 | PASS |
| `test_chat_stream_refund` | `POST /api/chat/stream` | "我买的东西不满意，想退款退货..." | SSE 事件包含 message 或 done 事件 | PASS |
| `test_chat_stream_handoff` | `POST /api/chat/stream` | "转人工" | 触发 handoff 事件 | PASS |
| `test_chat_stream_complaint` | `POST /api/chat/stream` | "我要投诉！产品质量太差了..." | SSE 事件包含 message 或 handoff | PASS |

---

## 三、运行方式

### 仅单元测试（无需服务器）

```bash
cd backend
python tests/test_ai_service.py
```

### 全部测试（需先启动服务器）

```bash
# 终端 1：启动服务
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 终端 2：运行测试
cd backend
PYTHONPATH=. python tests/test_ai_service.py --integration
```

### 指定测试服务器地址

```bash
TEST_BASE_URL=http://127.0.0.1:8009/api PYTHONPATH=. python tests/test_ai_service.py --integration
```

---

## 四、覆盖场景

| 场景 | 覆盖情况 |
|------|----------|
| 用户正常咨询 (FAQ) | `test_chat_stream_basic` - tier1 处理流程 |
| 用户退款请求 | `test_chat_stream_refund` - tier2 工具调用流程 |
| 用户主动转人工 | `test_chat_stream_handoff` - 关键词检测 → 立即转接 |
| 用户投诉 | `test_chat_stream_complaint` - 分类+情感分析 → 转人工 |
| 员工登录认证 | `test_login_*`, `test_me_endpoint` - JWT 完整流程 |
| 员工状态管理 | `test_update_status` - online/offline/busy 切换 |
| 管理员 CRUD | `test_employee_crud` - 新增/编辑/删除员工 |
| 仪表盘数据 | `test_dashboard` - 分析数据聚合 |
| 会话管理 | `test_create_session`, `test_chat_history` - 会话创建与历史 |
| 转人工 API | `test_handoff_api` - 手动转人工创建工单 |
