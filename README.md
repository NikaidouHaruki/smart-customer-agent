---
title: 智能客服智能体
emoji: 🤖
colorFrom: blue
colorTo: purple
sdk: streamlit
sdk_version: 1.30.0
app_file: app.py
pinned: false
---

# 🤖 智能客服智能体 — ReAct Agent

基于 **ReAct 架构**的智能客服智能体，搭载**通义千问大模型**，具备自主决策与工具调用能力。

## 架构

```
用户提问 → 🧠 Think → 🔧 Act → 👁️ Observe → 💬 Respond → 回复
                ↑___________________________|
                        (信息不足时循环)
```

## 能力

| 工具 | 功能 |
|------|------|
| 📚 search_knowledge_base | ChromaDB 语义向量 + 关键词双引擎知识库检索 |
| 📦 check_order | 订单状态与物流查询 |
| 🎧 get_product_info | 产品参数与规格查询 |
| 📋 check_after_sales_policy | 售后政策查询（退换货/保修/拆封） |
| 🎫 escalate_to_human | 升级转接人工客服 |

## 大模型

- **主力**: 通义千问 Qwen-Max（阿里云百炼）
- **备选**: DeepSeek-V3

## 技术栈

- **Agent 框架**: 自研 ReAct 循环
- **UI**: Streamlit
- **向量库**: ChromaDB
- **部署**: HuggingFace Spaces

## 开发者

2025314092-谭振鹏 · 四川工商学院 · 大模型与智能体期末考查
