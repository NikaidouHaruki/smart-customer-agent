"""
智能客服智能体 — 工具集模块
================================
为 CustomerServiceAgent 提供可调用的工具函数。
每个工具返回 (result_text, success_flag) 元组。
"""

import os
import re
import json
from datetime import datetime


# ============================================================
#  工具1：知识库检索 (RAG 引擎)
# ============================================================

def search_knowledge_base(query, kb_path="knowledge.txt", top_k=3):
    """从企业知识库中检索与 query 最相关的片段。

    优先使用 ChromaDB 语义检索，不可用时降级为关键词共现检索。
    """
    # 尝试 ChromaDB 语义检索
    try:
        from chromadb import PersistentClient
        client = PersistentClient(path="./chroma_db")
        collection = client.get_collection("ecolife_knowledge")
        if collection.count() > 0:
            results = collection.query(query_texts=[query], n_results=min(top_k, collection.count()))
            if results['documents'] and results['documents'][0]:
                chunks = results['documents'][0]
                result = "\n---\n".join(chunks)
                return result, True
    except Exception:
        pass

    # 降级：关键词共现检索
    return _keyword_search(query, kb_path, top_k)


def _keyword_search(query, filepath, top_k):
    """基于词频共现的关键词检索（兜底引擎）"""
    if not os.path.exists(filepath):
        return "知识库文件未找到", False

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    chunks = [c.strip() for c in content.split("\n\n") if c.strip()]
    if len(chunks) < 3:
        chunks = [c.strip() for c in content.split("\n") if c.strip() and len(c.strip()) > 20]

    words_q = set(re.findall(r'[一-龥|\w]+', query.lower()))
    scored = []
    for chunk in chunks:
        words_c = set(re.findall(r'[一-龥|\w]+', chunk.lower()))
        if not words_q or not words_c:
            continue
        score = len(words_q & words_c) / (len(words_q | words_c) ** 0.5)
        scored.append((score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    results = [c for s, c in scored[:top_k] if s > 0.05]
    if results:
        return "\n---\n".join(results), True
    return "未匹配到相关知识", False


# ============================================================
#  工具2：订单查询
# ============================================================

ORDER_DB = {
    "20260501": {
        "product": "天成X1智能降噪耳机",
        "status": "已发货",
        "logistic": "顺丰速运",
        "tracking_no": "SF142536789"
    },
    "20260502": {
        "product": "天成平板电脑 Pro",
        "status": "待发货",
        "logistic": "未生成",
        "tracking_no": "无"
    },
    "20260503": {
        "product": "无线机械键盘",
        "status": "已签收",
        "logistic": "中通快递",
        "tracking_no": "ZT789456123"
    }
}


def check_order(order_id):
    """查询客户订单信息。"""
    order_id = str(order_id).strip()
    if order_id in ORDER_DB:
        info = ORDER_DB[order_id]
        result = (
            f"📦 订单号：{order_id}\n"
            f"🛍️ 商品：《{info['product']}》\n"
            f"📊 状态：{info['status']}\n"
            f"🚚 物流：{info['logistic']}\n"
            f"📋 运单号：{info['tracking_no']}"
        )
        return result, True
    else:
        return f"未查到订单号 {order_id} 的记录，请核实后重试。", False


# ============================================================
#  工具3：产品信息查询
# ============================================================

def get_product_info(product_name):
    """从知识库中提取特定产品的参数信息。"""
    if not os.path.exists("knowledge.txt"):
        return "产品知识库未找到", False

    with open("knowledge.txt", "r", encoding="utf-8") as f:
        content = f.read()

    product_keywords = {
        "耳机": ["天成X1", "TC-X1", "蓝牙", "降噪", "续航", "充电", "配对"],
        "平板": ["平板电脑", "Pro"],
        "键盘": ["机械键盘", "无线"],
    }

    matched_key = None
    for key in product_keywords:
        if key in product_name:
            matched_key = key
            break

    if not matched_key:
        for key in product_keywords:
            if any(k in product_name for k in [key] + product_keywords[key]):
                matched_key = key
                break

    if not matched_key:
        return f"未找到「{product_name}」的产品信息。可查询的产品：耳机、平板、键盘。", False

    lines = content.split("\n")
    result_lines = []
    capture = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if matched_key in stripped or any(kw in stripped for kw in product_keywords.get(matched_key, [])):
            capture = True
        if capture and stripped.startswith("-"):
            result_lines.append(stripped)
        elif capture and not stripped.startswith("-") and result_lines:
            break

    if result_lines:
        return "\n".join(result_lines), True
    return f"未找到「{product_name}」的详细参数。", False


# ============================================================
#  工具4：售后政策查询
# ============================================================

POLICY_TOPICS = {
    "退换货": "7天无理由退换货",
    "退货": "7天无理由退换货",
    "退款": "质量问题退换货",
    "保修": "保修服务",
    "拆封": "特殊说明",
    "激活": "特殊说明",
    "质量": "质量问题退换货",
    "无理由": "7天无理由退换货",
}


def check_after_sales_policy(policy_type):
    """查询售后政策的具体条款。"""
    if not os.path.exists("knowledge.txt"):
        return "售后政策文件未找到", False

    with open("knowledge.txt", "r", encoding="utf-8") as f:
        content = f.read()

    matched_topic = None
    for key, topic in POLICY_TOPICS.items():
        if key in policy_type:
            matched_topic = topic
            break

    if not matched_topic:
        matched_topic = policy_type

    policy_section = content.split("【天成电子旗舰店 - 热门产品")[0]
    lines = policy_section.split("\n")
    result_lines = []

    for i, line in enumerate(lines):
        if matched_topic in line:
            result_lines.append(line.strip())
            for j in range(i + 1, min(i + 5, len(lines))):
                next_line = lines[j].strip()
                if next_line and (next_line[0].isdigit() or next_line.startswith("-")):
                    result_lines.append(next_line)
                elif next_line:
                    break
            break

    if result_lines:
        return "\n".join(result_lines), True

    return "未找到相关政策条款，建议转人工客服咨询。", False


# ============================================================
#  工具5：转人工
# ============================================================

def escalate_to_human(reason=""):
    """当智能体无法解决问题时，升级到人工客服。"""
    ticket_id = datetime.now().strftime("TK%Y%m%d%H%M%S")
    result = (
        f"🎫 工单编号：{ticket_id}\n"
        f"📝 升级原因：{reason if reason else '智能体无法准确回答的问题'}\n"
        f"⏰ 预计响应：工作时间 30 分钟内\n"
        f"📞 客服热线：400-888-XXXX"
    )
    # 记录升级日志
    log_entry = {
        "ticket_id": ticket_id,
        "reason": reason,
        "timestamp": datetime.now().isoformat()
    }
    try:
        existing = []
        if os.path.exists("escalation_log.json"):
            with open("escalation_log.json", "r", encoding="utf-8") as f:
                existing = json.load(f)
        existing.append(log_entry)
        with open("escalation_log.json", "w", encoding="utf-8") as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

    return result, True


# ============================================================
#  工具注册表
# ============================================================

TOOL_REGISTRY = {
    "search_knowledge_base": search_knowledge_base,
    "check_order": check_order,
    "get_product_info": get_product_info,
    "check_after_sales_policy": check_after_sales_policy,
    "escalate_to_human": escalate_to_human,
}

# OpenAI Function Calling 兼容格式
TOOLS_OPENAI_FORMAT = [
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "在企业私有知识库中检索与用户问题相关的片段，包括产品参数、售后政策、使用方法等。当用户询问产品信息、使用方法、政策条款时调用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "用户的问题或搜索关键词"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_order",
            "description": "根据订单号查询订单状态、物流信息、商品名称等。当用户询问订单、物流或快递时调用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string", "description": "8位订单号，如 20260501"}
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_product_info",
            "description": "查询特定产品的详细参数和规格信息。当用户询问产品参数、功能、规格时调用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string", "description": "产品名称，如'耳机'、'平板'、'键盘'"}
                },
                "required": ["product_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_after_sales_policy",
            "description": "查询售后服务政策的具体条款。当用户询问退换货、保修、拆封政策时调用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "policy_type": {"type": "string", "description": "政策类型，如'退换货'、'保修'、'拆封'"}
                },
                "required": ["policy_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_to_human",
            "description": "当智能体无法解决用户问题，或用户明确要求人工客服时，升级转接至人工客服。",
            "parameters": {
                "type": "object",
                "properties": {
                    "reason": {"type": "string", "description": "升级原因"}
                },
                "required": ["reason"]
            }
        }
    }
]
