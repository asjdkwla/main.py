# 我要做一个ai智能客服的项目，要求复杂度适中。部分技术栈和需求如下：
1. 以python为主，使用langgraph、rag，agent使用react或plan/exe都可以
2. 向量数据库使用chormadb
3. 关系数据库使用mysql
4. 记忆模块方面，短期记忆（会话状态）存放redis，长期记忆（用户跨会话知识）存放向量数据库
5. RAG模块的检索采用混合检索
6. 对于用户的提问，将问题分为三类：
   1. 简单工单（如订单状态、政策查询等）：直接使用retrieval+template+一次llm call，不使用agent；
   2. 中等复杂度（如改地址、退货等）：使用single function calling + llm call
   3. 复杂场景：使用agent loop
   4. 如果agent判断处理不了，转人工
7. 一定要有让用户随时转人工的途径
# 你需要做的任务如下：
1. 在github上寻找是否有相似的项目，并补充其他具体技术栈与介绍，要求有具体版本。
2. 最终总结为一个.md文件存放在当前文件夹下
3. 别做多余操作