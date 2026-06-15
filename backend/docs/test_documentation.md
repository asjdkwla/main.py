# AI 智能客服系统 - 测试技术文档

## 总览

测试套件包含 **141 个用例**，分布在 5 个测试文件中，覆盖从单元测试到端到端管线的全部层级。使用 **pytest** 作为测试框架，**httpx** 进行 API 集成测试。

| 测试文件 | 用例数 | 覆盖层 | 依赖 |
|----------|--------|--------|------|
| `test_ai_service.py` | 18 | 单元 + 集成 (安全/分类/API/SSE) | 后端服务 (集成部分) |
| `test_rag.py` | 21 | 单元 (Embedding/ChromaDB/BM25/混合检索/加载器/RRF) | ChromaDB + BM25索引 |
| `test_tier2.py` | 25 | 组件 (分类路由/情感/转人工/工具调用/关键词) | LLM (部分) |
| `test_tier2_integration.py` | 17 | 集成 (Tier2完整管线 + 分类器路由验证) | LLM + 后端服务 |
| `test_tier3_loop.py` | 47 | 组件+集成 (Plan&Execute/多步/领域守卫/转人工/迭代/状态/Schema) | LLM + Redis |

---

## 测试文件详解

### 1. `test_ai_service.py` — 系统核心测试 (18用例)

混合测试文件，包含独立运行的单元测试和需要后端服务的集成测试。

#### 1.1 TestSecurity (2 用例) — 密码哈希 + JWT

```
test_hash_and_verify()
├─ hash_password("test_password_123") 生成 bcrypt hash
├─ 验证 hash ≠ 原文 (加盐)
├─ verify_password 正确密码 → True
└─ verify_password 错误密码 → False

test_jwt_token()
├─ create_access_token({"sub": "admin", "role": "admin"}) → JWT
├─ decode_access_token(token) → {"sub": "admin", "role": "admin"}
└─ decode_access_token("bad.token") → None (防篡改)
```

**测试要点**: bcrypt 不可逆性 + JWT 签发/解码/防篡改。不依赖任何外部服务。

#### 1.2 TestClassifier (3 用例) — 分类器逻辑

```
test_keyword_detection()
├─ 正向: "转人工"/"人工客服"/"我要找人工客服"/"人工"/"转接人工" → True
└─ 反向: "你好"/"退货" → False (非转人工关键词)

test_handoff_conditions()
├─ complaint → handoff (投诉类立即转)
├─ strong_negative → handoff (强负面情感)
├─ confidence=0.5 → handoff (低置信度 < 0.6)
├─ top_similarity=0.3 → handoff (知识缺口 < 0.5)
├─ 正常参数 → no handoff (不应触发)
└─ iteration=11 → handoff (迭代超过上限10)

test_classify_refund()
└─ LLM调用 classify("我要退款") → 返回 {category, complexity, confidence}
```

**测试要点**: 9个转人工关键词 + 6条handoff条件边界值 + LLM分类输出字段完整性。

#### 1.3 TestSentiment (1 用例) — 情感分析

```
test_sentiment_analysis()
└─ LLM调用 analyze_sentiment("你们的服务太差了") → 返回值 ∈ {positive, neutral, negative, strong_negative}
```

#### 1.4 TestAgentAPI (5 用例) — 人工服务端 API

```
test_login_admin()
├─ POST /api/agent/login {"employee_id":"admin","password":"admin"}
├─ 断言 200
├─ 断言 access_token 存在
└─ 断言 employee.role == "admin"

test_login_agent()
├─ POST /api/agent/login {"employee_id":"E001","password":"123456"}
├─ 断言 200
└─ 断言 employee.role == "agent"

test_login_invalid()
├─ POST /api/agent/login (错误密码)
└─ 断言 401 Unauthorized

test_me_endpoint()
├─ 先 login 获取 token
├─ GET /api/agent/me (Authorization: Bearer {token})
└─ 断言返回的 id 匹配

test_update_status()
├─ 先 login 获取 token
├─ PATCH /api/agent/status {"status":"online"}
└─ 断言 200
```

**测试要点**: 管理员/客服角色区分 + 401 鉴权拒绝 + Bearer Token 传递 + 状态更新。所有用例共享模式：login → 获取 token → 在后续请求中传递 Authorization header。

#### 1.5 TestAdminAPI (3 用例) — 管理端 API

```
test_employees_list()
├─ login → GET /api/admin/employees
└─ 断言 >= 2 名员工 + 200

test_employee_crud()
├─ login → POST /api/admin/employees (创建 E002)
├─ PATCH /api/admin/employees/E002 (修改姓名)
├─ 断言 name == "TestAgent2"
└─ DELETE /api/admin/employees/E002 (删除)

test_dashboard()
├─ login → GET /api/admin/analytics/overview
└─ 断言返回 total_tickets 字段 + 200
```

**测试要点**: CRUD 完整生命周期 (创建→修改→删除) + 仪表盘字段完整性 + 员工列表最小数量验证。

#### 1.6 TestChatAPI (8 用例) — 用户端 SSE 流式对话

```
test_create_session()
├─ POST /api/chat/session
├─ 断言 200
└─ 断言 session_id 存在

test_chat_stream_basic()
├─ 创建 session
├─ POST /api/chat/stream (SSE, timeout=60s)
├─ 断言 text/event-stream 中包含 "data: "
└─ 断言至少有一个 message/done/handoff 事件

test_chat_stream_refund()
└─ 同上，测试退款相关查询的SSE流

test_chat_stream_handoff()
├─ 发送 "转人工"
└─ 断言 SSE 响应中包含 handoff

test_chat_stream_complaint()
├─ 发送投诉消息 (负面情感)
└─ 断言 SSE 有有效事件

test_chat_history()
├─ 创建 session → GET /api/chat/history/{session_id}
└─ 断言返回 history 字段

test_handoff_api()
└─ 创建 session → POST /api/chat/handoff → 断言 200
```

**测试要点**: SSE 事件流解析 + 事件类型验证 (thinking/tool_call/message/handoff/done) + 转人工触发 + 历史记录存取。

---

### 2. `test_rag.py` — 检索增强生成测试 (21用例)

验证从嵌入到混合检索的完整 RAG 管线。

#### 2.1 TestEmbedding (3 用例) — 向量嵌入

```
test_embed_query_returns_vector()
├─ embed_query("如何申请发票")
├─ 断言: 返回 list
├─ 断言: len == 1024 (text-embedding-v4 维度)
└─ 断言: 全部为 float

test_embed_documents_batch()
├─ embed_documents(["文本1","文本2","文本3"])
└─ 断言: 3条结果，每条1024维

test_embed_documents_large_batch()
├─ embed_documents(15条文本)
└─ 断言: 15条结果 (Bailian限制10条/批，内部自动分批)
```

**测试要点**: 嵌入维度正确性 + Bailian API 10条/批上限的自动分批处理。

#### 2.2 TestVectorStore (3 用例) — ChromaDB 向量存储

```
test_collection_exists()
└─ get_vector_store() → collection 不为 None

test_similarity_search_returns_results()
├─ similarity_search("如何申请发票", k=3)
├─ 断言: ≥1 个结果
└─ 断言: 所有结果有 page_content 属性

test_similarity_search_empty_query()
├─ similarity_search("", k=3)
└─ 断言: 不抛异常，返回 list
```

**测试要点**: ChromaDB 集合可用性 + 语义检索返回相关文档 + 边界条件处理 (空查询)。

#### 2.3 TestBM25Index (3 用例) — 关键词索引

```
test_index_loaded()
├─ BM25Index() 初始化
├─ 断言: documents > 0 (知识库已注入)
└─ 断言: bm25 模型不为 None

test_search_returns_results()
├─ index.search("如何申请发票", k=3)
├─ 断言: 有结果
├─ 断言: 返回 (doc_id, score) 元组 (str + float)
└─ 断言: id 为文本字符串

test_empty_query_returns_results()
├─ index.search("", k=3)
└─ 断言: 返回 list (不崩溃)
```

**测试要点**: BM25 pickle 索引加载 + 返回格式 (doc_id + score 元组) + 空查询安全。

#### 2.4 TestHybridRetriever (8 用例) — 混合检索

```
setup_method()
└─ 每个测试前新建 HybridRetriever 实例

test_invoice_query()
├─ _get_relevant_documents("如何申请发票")
└─ 断言: 合并文本包含 "发票"

test_refund_query()
├─ _get_relevant_documents("我要退款")
└─ 断言: 合并文本含 "退款"/"退货"/"退换货"

test_password_query()
├─ _get_relevant_documents("忘记密码怎么办")
└─ 断言: 合并文本含 "密码"

test_order_status_query()
├─ _get_relevant_documents("如何查看订单状态")
└─ 断言: 合并文本含 "订单"

test_logistics_query()
├─ _get_relevant_documents("物流怎么查询")
└─ 断言: 合并文本含 "物流"/"快递"/"包裹"/"配送"

test_top_similarity_threshold()
├─ get_top_similarity("如何申请发票")
└─ 断言: > 0.3 (发票知识应命中)

test_unknown_topic_scores_low()
├─ get_top_similarity("火星上有生命吗")
└─ 断言: < 0.5 (无关话题触发知识缺口)

test_hybrid_returns_documents()
├─ _get_relevant_documents("如何申请发票")
└─ 断言: 返回 Document 对象 (有 page_content 属性)
```

**测试要点**: 5 类业务查询语义验证 (发票/退款/密码/订单/物流) + RRF融合效果 + 知识缺口阈值 (< 0.5) + 返回对象结构。

#### 2.5 TestLoader (3 用例) — 文档加载和分块

```
test_load_and_split_md()
├─ load_and_split(faq.md)
├─ 断言: ≥3 个 chunks
└─ 断言: 每个 chunk 含 source/chunk_id/chunk_index metadata

test_load_and_split_txt()
├─ 用 tempfile 创建临时 .txt
├─ load_and_split(tmp.name)
└─ 断言: ≥1 个 chunk

test_unsupported_type_raises()
├─ load_and_split("test.pdf")
└─ 断言: ValueError("Unsupported")
```

**测试要点**: Markdown 分块数量 + metadata 完整性 + 临时文件处理 + 不支持的文件类型抛出异常。

#### 2.6 TestRRFFusion (1 用例) — RRF 融合算法

```
test_rrf_fusion_ranks_consensus_higher()
├─ 创建 3 个 Document: A (两者都有) / B (仅向量) / C (仅BM25)
├─ 模拟 vector_results + bm25_results
├─ 调用 _rrf_fuse() 融合
└─ 断言: A 排名第一 (两路都出现 → 排名提升)
```

**测试要点**: RRF 算法的核心特性 —— 多路检索都出现的文档应比单路出现的排名更高。

---

### 3. `test_tier2.py` — Tier2 中等复杂度组件测试 (25用例)

验证分类路由、情感分析、转人工条件、7个工具函数、关键词检测。

#### 3.1 TestTier2Classification (6 用例) — 分类器路由

```
test_address_change_is_tier2()
├─ classify("修改订单12345的收货地址为上海市浦东新区")
└─ 断言: complexity == "tier2"

test_refund_request_is_tier2()
├─ classify("订单有问题要退款")
└─ 断言: complexity == "tier2"

test_order_lookup_is_tier1()
├─ classify("我的订单到哪了")
└─ 断言: complexity in ("tier1","tier2") — 无具体订单号

test_faq_query_is_tier1()
├─ classify("如何申请发票")
└─ 断言: complexity == "tier1"

test_complaint_is_tier3()
├─ classify("投诉客服态度很差")
└─ 断言: category == "complaint"

test_tier2_with_order_id_extracts_entities()
├─ classify("把订单ORD-12345的地址改成北京市海淀区中关村")
└─ 断言: entities 含 order_id 或 complexity 为 tier2+
```

**测试要点**: Tier1(FAQ) vs Tier2(含订单号操作) vs Tier3(投诉) 的路由区分 + 实体提取。

#### 3.2 TestSentiment (4 用例) — 情感分析

```
test_positive_sentiment()
├─ analyze_sentiment("非常感谢你的帮助")
└─ 断言: positive 或 neutral

test_negative_sentiment()
├─ analyze_sentiment("太慢了，包裹怎么还没到")
└─ 断言: negative 或 strong_negative

test_neutral_sentiment()
├─ analyze_sentiment("如何申请发票")
└─ 断言: neutral

test_strong_negative_detected()
├─ analyze_sentiment("你们这群骗子！！！退款！！")
└─ 断言: strong_negative
```

**测试要点**: 四种情感标签的准确区分 —— 中性FAQ / 负面物流 / 正面感谢 / 强负面投诉。

#### 3.3 TestHandoffConditions (4 用例) — 转人工条件

```
test_strong_negative_triggers_handoff()
├─ should_handoff(分类, "strong_negative", ...)
└─ 断言: (True, "strong_negative")

test_knowledge_gap_triggers_handoff()
├─ should_handoff(分类, "neutral", top_similarity=0.2, ...)
└─ 断言: (True, "knowledge_gap")

test_normal_query_no_handoff()
├─ should_handoff(分类, "neutral", top_similarity=0.6, ...)
└─ 断言: False (不应触发)

test_high_confidence_prevents_handoff()
├─ should_handoff(分类, "neutral", confidence=0.95, ...)
└─ 断言: False (高置信度不触发)
```

**测试要点**: 6 条件中关键 4 条的触发/不触发边界值 —— strong_negative 必然触发、低相似度触发知识缺口、正常参数不触发。

#### 3.4 TestTier2Tools (9 用例) — 7个工具函数

```
test_lookup_order()
├─ invoke({"order_id":"ORD-12345"})
└─ 断言: 包含 ORD-12345 + 已发货/顺丰/SF123456

test_get_order_status()
├─ invoke({"order_id":"ORD-67890"})
└─ 断言: 包含 ORD-67890 + 运输/送达

test_update_shipping_address()
├─ invoke({"order_id":"ORD-12345","new_address":"上海市浦东新区陆家嘴"})
└─ 断言: 包含 ORD-12345 + 新地址或修改关键词

test_initiate_refund()
├─ invoke({"order_id":"ORD-12345","reason":"商品质量问题"})
└─ 断言: 包含 ORD-12345 + 退款

test_check_return_policy_known()
├─ invoke({"product_category":"电子产品"})
└─ 断言: 包含 7天 或 退货

test_check_return_policy_unknown()
├─ invoke({"product_category":"未知类别"})
└─ 断言: 有输出 (不崩溃)

test_create_support_ticket()
├─ invoke({"summary":"订单延迟","priority":"high"})
└─ 断言: 包含 工单

test_transfer_to_human()
├─ invoke({"summary":"复杂投诉","reason":"用户要求"})
└─ 断言: 包含 HANDOFF (转人工标记)

test_all_tools_registered()
└─ 断言: len(ALL_TOOLS) == 7
```

**测试要点**: 逐工具验证 mock 行为正确性 —— 订单查询/状态/地址修改/退款/退换政策/建工单/转人工，覆盖成功和边界路径。

#### 3.5 TestTier2KeywordDetection (2 用例) — 关键词检测

```
test_handoff_keywords()
├─ "转人工"/"人工客服"/"转接人工" → True
└─ "修改地址"/"查询订单" → False

test_action_keywords_not_handoff()
├─ "我要修改收货地址" → False
├─ "帮我查一下订单状态" → False
└─ "如何开发票" → False
```

**测试要点**: 操作类关键词不应被误判为转人工请求 —— 确保"修改地址""查订单""开发票"等不会触发 handoff。

---

### 4. `test_tier2_integration.py` — Tier2 完整管线集成测试 (17用例)

使用真实 LLM 调用测试完整的 Tier2 处理流程。核心验证: 分类器正确将含订单号/实体的操作查询路由到 Tier2。

#### 4.1 TestTier2ClassifierRouting (9 用例) — 分类器路由

```
test_address_change_routed_to_tier2
├─ "帮我改订单ORD-12345的收货地址" → classify()
└─ 断言: complexity == "tier2"

test_refund_routed_to_tier2
├─ "退款订单ORD-67890" → classify()
└─ 断言: complexity == "tier2"

test_order_lookup_routed_to_tier2
├─ "查订单ORD-12345的物流详情" → classify()
└─ 断言: complexity == "tier2"

test_generic_faq_routed_to_tier1
├─ "如何查看订单状态" → classify()
└─ 断言: complexity == "tier1"

test_generic_refund_faq_routed_to_tier1
├─ "退货政策" → classify()
└─ 断言: complexity == "tier1"

test_invoice_faq_routed_to_tier1
├─ "如何申请发票" → classify()
└─ 断言: complexity == "tier1"

test_complex_policy_routed_to_tier2
├─ "大件家具退换货政策" → classify()
└─ 断言: complexity为tier2 (含具体商品类目)

test_order_with_chinese_address_to_tier2
├─ "订单ORD-55555改地址为杭州市西湖区" → classify()
└─ 断言: complexity == "tier2", category in ("logistics","other")

test_order_lookup_with_tracking_to_tier2
├─ "帮我查ORDER-99999的物流和快递单号" → classify()
└─ 断言: complexity == "tier2"
```

**测试要点**: 9 个查询覆盖关键边界 —— 有/无订单号的同类查询分别路由到 Tier2/Tier1。

#### 4.2 TestTier2FullPipeline (8 用例) — 完整处理流程

```
test_address_change_pipeline()
├─ handle_tier2("改地址到上海市浦东新区", entities={"order_id":"ORD-12345"})
├─ 断言: thinking → tool_call → message 事件顺序
├─ 断言: tool_call 的 tool 是 "update_shipping_address"
└─ 断言: address 参数包含中文地址 (未被编码)

test_refund_pipeline()
├─ handle_tier2("退款ORD-67890,商品破损")
├─ 断言: 工具调用 initiate_refund
└─ 断言: reason 参数保留

test_order_lookup_pipeline()
├─ handle_tier2("查物流ORD-12345")
├─ 断言: 工具调用 lookup_order 或 get_order_status
└─ 断言: message 事件含订单信息

test_return_policy_pipeline()
├─ handle_tier2("查询家具类退换货政策")
├─ 断言: 工具调用 check_return_policy
└─ 断言: category 参数 ≈ "家具"

test_no_tool_available_graceful()
├─ handle_tier2("操作无对应工具的问题")
└─ 断言: 不崩溃，返回 message 或 handoff 事件

test_event_structure()
├─ handle_tier2(有效查询)
├─ 断言: 每个事件有 {"event","data"} 结构
└─ 断言: thinking 事件的 data.step 字段

test_intent_to_tool_mapping()
├─ 验证 INTENT_TOOL_MAP 映射表
└─ "address_change"/"refund_request"/"return_policy"/"order_status" → 对应工具

test_memory_persistence()
├─ 用带 Redis 的 MemoryManager 调用 handle_tier2
└─ 断言: AI回复已保存到 session 历史
```

**测试要点**: 事件顺序 (thinking → tool_call → message) + 参数保留 (中文地址不被编码) + 优雅降级 (无匹配工具不崩溃) + 事件结构一致性 + 记忆持久化。

---

### 5. `test_tier3_loop.py` — Tier3 Plan & Execute 测试 (47用例)

最大的测试文件，验证 LangGraph Plan & Execute 架构的正确性。

#### 架构回顾

```
plan_node (LLM生成JSON计划)
  │
  ▼
executor_node (执行一个步骤 → 调用工具)
  │
  ▼
check_node (检查: 更多步骤? → 循环executor
                    | 全部完成? → summarize
                    | HANDOFF? → handoff
                    | 超限制? → 强制退出)
  │
  ▼
summarize_node (LLM编译结果 → 最终回复)
```

#### 5.1 TestTier3GraphStructure (9 用例) — 图结构验证 (不调用 LLM)

```
test_graph_compiles()
└─ build_tier3_graph() 返回 StateGraph 实例

test_graph_nodes_exist()
├─ 图节点列表
└─ 断言: plan/executor/summarize/handoff 四个节点都存在

test_graph_has_entry_point()
└─ 断言: 入口点是 plan 节点

test_all_tools_bound()
├─ 断言: len(ALL_TOOLS) == 7
└─ 断言: 名称集合匹配 (lookup_order/get_order_status/update_shipping_address
          /initiate_refund/check_return_policy/create_support_ticket/transfer_to_human)

test_planner_prompt_exists()
├─ 断言: PLANNER_PROMPT > 100 字符
├─ 断言: 包含 "is_customer_service"
└─ 断言: 7个工具名称都在 Prompt 中列出

test_summarize_prompt_exists()
├─ 断言: SUMMARIZE_PROMPT > 50 字符
├─ 断言: 包含 user_message 或 completed_tasks 占位符
└─ 断言: 包含任务编译指示

test_planner_prompt_has_domain_guard()
├─ 断言: 含 "is_customer_service"
└─ 断言: 含 "false" (拒绝非客服请求)

test_planner_prompt_specifies_json_format()
├─ 断言: 包含 "JSON" 或 "json"
└─ 断言: 包含 "plan" (计划结构字段)

test_planner_prompt_includes_handoff_instructions()
├─ 断言: 含 "transfer_to_human"
└─ 断言: 含 最后步骤 指示

test_summarize_prompt_has_template_vars()
├─ 断言: 含 "{user_message}"
└─ 断言: 含 "{completed_tasks}"
```

**测试要点**: StateGraph 结构完整性 + Prompt 质量（包含所有工具、领域守卫、JSON格式、转人工规则、模板变量）。这些是纯单元测试，不需要 LLM。

#### 5.2 TestTier3MultiStepLoop (4 用例) — 多步骤执行 (真实 LLM)

```
test_two_step_order_lookup_then_address_change()
├─ handle_tier3("查订单ORD-12345的物流，然后把地址改成北京市海淀区中关村")
├─ 断言: ≥2 次工具调用
├─ 断言: 包含 lookup_order/get_order_status
├─ 断言: 包含 update_shipping_address
└─ 断言: 最后事件为 message/handoff/done

test_two_step_check_then_refund()
├─ handle_tier3("先查ORD-67890状态，没发货就退款")
├─ 断言: ≥1 次工具调用
└─ 断言: 包含 lookup_order/get_order_status

test_three_step_order_invoice_address()
├─ handle_tier3("1.查物流 2.改地址广州 3.申请发票")
├─ 断言: ≥2 次工具调用
└─ 断言: 正常完成

test_four_step_complex()
├─ handle_tier3("1.查ORD-12345 2.退款ORD-67890 3.改地址杭州 4.建投诉工单")
├─ 断言: ≥2 次工具调用
└─ 断言: 正常完成
```

**测试要点**: 2/3/4 个任务的顺序执行 + 工具调用数量 >= 预期 + 用 `_get_tool_names()` / `_count_tool_calls()` 精确统计调用的工具名称和数量。

#### 5.3 TestTier3DomainGuard (3 用例) — 领域守卫 (真实 LLM)

```
test_off_topic_astronomy_rejected()
├─ handle_tier3("火星是什么")
├─ 断言: 回复含 客服/抱歉/无法 等拒绝语
└─ 断言: 不含 行星/太阳系/探测器 等天文内容

test_off_topic_coding_rejected()
├─ handle_tier3("帮我用Python写快速排序")
├─ 断言: 不含 "def " 函数定义
└─ 断言: 不含 "sort" 算法关键词

test_on_topic_still_works()
├─ handle_tier3("查订单ORD-12345的物流信息")
└─ 断言: 正常完成 (不误杀客服问题)
```

**测试要点**: plan_node 的 domain guard 功能 —— 非客服问题 plan=[] 直通 summarize_node 输出拒绝语；客服问题不受影响。

#### 5.4 TestTier3MixedHandoff (3 用例) — 混合转人工

```
test_mixed_handoff_processes_other_tasks_first()
├─ handle_tier3("查订单ORD-67890的物流，然后转人工")
├─ 断言: 先调用 lookup_order/get_order_status
└─ 断言: 最终正常完成

test_pure_handoff_still_works()
├─ is_pure_handoff("转人工") → True
├─ is_pure_handoff("人工客服") → True
└─ is_pure_handoff("转接人工") → True

test_mixed_not_pure_handoff()
├─ is_pure_handoff("查订单、转人工、改地址") → False
├─ is_pure_handoff("先查物流再转人工") → False
└─ is_pure_handoff("转人工，然后查订单") → False
```

**测试要点**: `is_pure_handoff()` 区分纯转人工 vs 混合消息 —— 混合消息走 Plan&Execute 先处理任务再转人工。

#### 5.5 TestTier3IterationLimit (3 用例) — 迭代上限

```
test_max_iterations_enforced()
├─ graph.invoke(iteration_count=9, max_iterations=10)
└─ 断言: 结果 iteration_count <= 10

test_low_max_iterations_triggers_early_exit()
├─ graph.invoke(max_iterations=1, 复杂5步消息)
└─ 断言: iteration_count <= 1 (早期退出)

test_handoff_requested_flag_exists()
└─ 断言: 结果含 handoff_requested 字段
```

**测试要点**: check_node 在达到 max_iterations 时强制退出 + handoff 标记追踪。

#### 5.6 TestTier3StateManagement (6 用例) — 状态管理

```
test_iteration_count_increments()
├─ graph.invoke(iteration_count=0)
└─ 断言: iteration_count >= 1 (已递增)

test_plan_is_created()
├─ graph.invoke(客服问题)
└─ 断言: plan 为 list (plan_node 已创建)

test_execution_results_populated()
├─ graph.invoke(客服问题)
└─ 断言: execution_results 为 list

test_messages_accumulate()
├─ graph.invoke(客服问题)
└─ 断言: len(messages) > 1 (HumanMessage + AIMessage + ToolMessage)

test_session_id_preserved()
├─ graph.invoke(session_id="preserved_42")
└─ 断言: result["session_id"] == "preserved_42"

test_plan_steps_have_required_fields()
├─ graph.invoke(多步问题)
├─ 遍历 plan 中每个步骤
└─ 断言: 含 step/task/tool/args/status 字段 (status ∈ {pending, done})
```

**测试要点**: AgentState 所有字段贯穿图执行保持完整性 + plan 步骤结构验证。

#### 5.7 TestTier3PlanExecution (7 用例) — Plan & Execute 执行流

```
test_graph_invoke_produces_valid_result()
├─ graph.invoke(基础查询)
└─ 断言: 结果含 messages/plan/execution_results/current_step_index

test_empty_plan_still_completes()
├─ graph.invoke(plan=[])
└─ 断言: plan_node 会创建 plan (不崩溃)

test_current_step_index_tracks_progress()
├─ graph.invoke(多步消息)
└─ 断言: current_step_index <= len(plan) (不越界)

test_multi_step_message_creates_multi_step_plan()
├─ graph.invoke("查订单+改地址+退款")
└─ 断言: plan 为 list (类型正确)

test_off_topic_creates_empty_plan()
├─ graph.invoke("火星离地球有多远")
└─ 断言: plan 为 list (可能是空的)

test_handoff_triggered_by_execution_results()
├─ graph.invoke("转人工")
└─ 断言: 结果含 handoff_requested + handoff_reason

test_graph_routes_to_summarize_for_non_cs()
├─ graph.invoke("who won the world cup in 2022")
└─ 断言: messages 有输出 (不崩溃)
```

**测试要点**: 图执行结果结构完整性 + plan_node 自动填充能力 + 步骤索引追踪 + 非客服/转人工路由。

#### 5.8 TestTier3ToolExecution (3 用例) — 工具执行

```
test_transfer_to_human_tool_output()
└─ transfer_to_human.invoke(...) → 包含 "HANDOFF"

test_single_order_lookup()
├─ handle_tier3(简单查订单)
├─ 断言: ≥2 个事件
└─ 断言: 最后事件 message/handoff/done

test_tool_executor_finds_and_invokes_matching_tool()
├─ graph.invoke(查订单)
└─ 断言: execution_results 为 list (executor_node 查找工具名并调用)
```

**测试要点**: HANDOFF 标记 + 单工具场景 + executor_node 的工具查找能力。

#### 5.9 TestTier3FullPipeline (3 用例) — 完整管线

```
test_thinking_event_emitted()
├─ handle_tier3(投诉消息)
├─ 断言: 恰好 1 个 "thinking" 事件
└─ 断言: data.step == "planning"

test_pipeline_completes()
├─ handle_tier3(投诉, 多次迭代)
├─ 断言: ≥2 个事件
└─ 断言: 最后事件 message/handoff/done

test_memory_persists_response()
├─ handle_tier3(查订单, 带Redis MemoryManager)
├─ 等待完成
├─ 从 Redis 读取 session 历史
└─ 断言: assistant 消息存在且非空
```

**测试要点**: thinking 事件仅在初始 emitted 一次 + 管线完整完成 + AI 回复持久化到 Redis。

#### 5.10 TestTier3StateSchema (3 用例) — State Schema

```
test_state_has_plan_fields()
└─ 断言: AgentState.__annotations__ 含 plan/execution_results/current_step_index

test_state_has_messages_field()
└─ 断言: 含 messages

test_state_has_session_and_iteration_fields()
└─ 断言: 含 session_id/iteration_count/max_iterations/handoff_requested/handoff_reason
```

**测试要点**: AgentState TypedDict 包含 Plan & Execute 架构所需的所有字段。

---

## 测试基础设施

### 辅助工具

- **`_run()`**: 将异步生成器转为同步执行的辅助函数。`_run(async_gen)` → `asyncio.run(_collect())`，返回事件列表
- **`_make_classification()`**: 创建测试用分类结果 dict，缺省 tier3+complaint
- **`_make_memory()`**: 创建带 Redis 连接的 MemoryManager 实例
- **`_base_state()`**: 构建最小完整 AgentState，提供 Plan & Execute 所有必需字段的默认值
- **`_count_tool_calls()`**: 统计事件列表中 `tool_call` 事件数量
- **`_get_tool_names()`**: 提取事件列表中所有 `tool_call` 事件的工具名称

### 运行方式

```bash
cd backend

# 运行全部测试
python -m pytest tests/ -v

# 运行单个测试文件
python -m pytest tests/test_rag.py -v

# 运行特定类
python -m pytest tests/test_tier3_loop.py::TestTier3GraphStructure -v

# 运行特定用例
python -m pytest tests/test_ai_service.py::TestSecurity::test_hash_and_verify -v

# 带完整输出
python -m pytest tests/ -v -s

# 只运行不依赖 LLM 的测试 (跳过标记为 asyncio 的集成测试)
python -m pytest tests/ -v -k "not asyncio"
```

### 环境依赖

测试运行需要以下基础设施可用：
- MySQL (localhost:3306) — `customer_service` 数据库已建表
- Redis (localhost:6379) — 短期记忆 + 工单队列
- ChromaDB (localhost:8001) — 向量检索 + 长期记忆，知识库已注入
- 后端服务 (localhost:8000) — 仅集成测试需要 (TestAgentAPI/TestAdminAPI/TestChatAPI)
- 阿里云百炼 API Key — 仅 LLM 相关测试需要 (classify/sentiment/tier2/tier3)

### 测试隔离

| 测试类型 | 隔离策略 |
|----------|----------|
| 单元测试 (Security/Graph/Prompt/Schema) | 无外部依赖，直接函数调用 |
| 组件测试 (Tier2 tools/Tier3 state) | mock 数据或直接工具调用 |
| LLM 测试 (classifier/sentiment/tier2/tier3) | 依赖百炼 API，真实 LLM 调用 |
| API 集成测试 (test_ai_service.py 集成部分) | 依赖运行中的后端服务 (httpx) |
| 基础设施测试 (RAG) | 依赖 ChromaDB + BM25 索引已初始化 |
