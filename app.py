"""
智能客服智能体 — Streamlit 交互界面
===================================
基于 ReAct 架构的大模型智能客服，支持通义千问 & DeepSeek。
部署于 HuggingFace Spaces，获得公网访问链接。
"""

import streamlit as st
from agent import CustomerServiceAgent

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="智能客服智能体 - ReAct Agent",
    page_icon="🤖",
    layout="wide"
)

# ==================== 读取 API Key（Streamlit Secrets > 环境变量） ====================
def get_default_api_key():
    try:
        return st.secrets["DEEPSEEK_API_KEY"]
    except Exception:
        pass
    import os
    return os.environ.get("DEEPSEEK_API_KEY", "")


# ==================== 初始化 Agent ====================
if "agent" not in st.session_state:
    st.session_state.agent = CustomerServiceAgent(
        model="deepseek",
        api_key=get_default_api_key() or None,
        temperature=0.3
    )

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant",
         "content": "👋 您好！我是**天成电子 AI 智能客服智能体**。\n\n"
                    "我基于 **ReAct 架构**（Think → Act → Observe → Respond），"
                    "搭载**通义千问大模型**，可以自主决策、调用工具来为您服务。\n\n"
                    "| 能力 | 示例 |\n"
                    "|------|------|\n"
                    "| 📚 知识库检索 | 「耳机怎么配对？」 |\n"
                    "| 📦 订单查询 | 「查订单20260501」 |\n"
                    "| 📋 售后政策 | 「拆封了还能退货吗？」 |\n"
                    "| 🎫 转人工 | 「我要人工客服」 |\n\n"
                    "💡 左侧可切换模型、查看智能体思考过程。"}
    ]


# ==================== 侧边栏 ====================
with st.sidebar:
    st.header("⚙️ 智能体控制台")
    st.caption("开发者：2025314092-谭振鹏")

    st.divider()

    # 模型选择
    st.subheader("🤖 大模型引擎")
    model_choice = st.selectbox(
        "选择模型",
        ["deepseek", "qwen-max", "qwen-plus", "qwen-turbo"],
        format_func=lambda x: {
            "deepseek": "DeepSeek-V3（推荐）",
            "qwen-max": "通义千问-Max",
            "qwen-plus": "通义千问-Plus",
            "qwen-turbo": "通义千问-Turbo",
        }[x],
        index=0
    )

    # API Key
    api_key = st.text_input(
        "API Key（可选）",
        type="password",
        placeholder="默认使用内置 Key",
        help="通义千问 API Key：从阿里云百炼获取 | DeepSeek API Key：从 platform.deepseek.com 获取"
    )

    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.1,
                            help="越低越严谨，越高越有创造性")

    # 切换模型
    if st.button("🔄 应用模型设置", use_container_width=True):
        st.session_state.agent = CustomerServiceAgent(
            model=model_choice,
            api_key=api_key if api_key else None,
            temperature=temperature
        )
        st.success(f"已切换至 {model_choice}")
        st.rerun()

    st.divider()

    # 记忆管理
    st.subheader("🧠 对话记忆")
    agent = st.session_state.agent
    st.caption(f"已存储 {agent.get_memory_count()} 条消息")

    if st.button("🗑️ 清除记忆", use_container_width=True):
        agent.clear_memory()
        st.session_state.messages = [
            {"role": "assistant", "content": "对话记忆已清除，有什么可以帮您的？"}
        ]
        st.rerun()

    st.divider()

    # 技术栈
    st.subheader("🛠️ 技术栈")
    st.caption("**架构**: ReAct Agent（自研）")
    st.caption("**大模型**: 通义千问 / DeepSeek")
    st.caption("**检索**: ChromaDB 语义向量 + 关键词双引擎")
    st.caption("**工具**: 知识库检索 | 订单查询 | 产品信息 | 售后政策 | 转人工")
    st.caption("**部署**: HuggingFace Spaces")

    st.divider()
    st.caption("🏫 四川工商学院 · 大模型与智能体 · 期末考查")


# ==================== 主界面 ====================
st.title("🤖 智能客服智能体")
st.caption("ReAct Agent · 通义千问大模型 · 自主决策 · 工具调用 — 2025314092-谭振鹏")

# Agent 架构说明
with st.expander("📐 智能体架构说明（ReAct 循环）", expanded=False):
    cols = st.columns(4)
    with cols[0]:
        st.markdown("#### 🧠 Think\n分析用户意图，决定行动方向")
        st.caption("订单查询 / 产品咨询 / 售后政策 / 转人工")
    with cols[1]:
        st.markdown("#### 🔧 Act\n选择并调用相应的工具")
        st.caption("知识库检索 | 订单查询 | 产品信息 | 售后政策 | 转人工")
    with cols[2]:
        st.markdown("#### 👁️ Observe\n处理工具返回结果，判断是否充分")
        st.caption("信息充足 → 生成回复 | 不足 → 补充查询")
    with cols[3]:
        st.markdown("#### 💬 Respond\n融合知识上下文，大模型生成回复")
        st.caption("Qwen-Max / Plus / Turbo | DeepSeek-V3")

st.divider()

# ==================== 聊天区域 ====================
chat_container = st.container()

with chat_container:
    for i, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

            # 如果是 AI 回复且有对应的思考步骤，展示思考过程
            if msg["role"] == "assistant" and f"thinking_{i}" in st.session_state:
                with st.expander("🔍 查看智能体思考过程", expanded=False):
                    steps = st.session_state[f"thinking_{i}"]
                    for step in steps:
                        icon = step.get("icon", "•")
                        phase = step.get("phase", "")
                        detail = step.get("detail", "")
                        ok = step.get("ok", True)
                        status_icon = "✅" if ok else "❌"
                        st.caption(f"{status_icon} {icon} **{phase}** — {detail}")

                        # 特殊展示
                        if phase == "Act" and step.get("tool"):
                            with st.container():
                                st.code(f"工具: {step['tool']}\n参数: {step.get('args', '')}", language="text")
                        elif phase == "Observe" and step.get("context"):
                            preview = step["context"][:300]
                            st.text(f"结果预览: {preview}...")

# ==================== 用户输入 ====================
if user_input := st.chat_input("请输入您的问题（如：耳机怎么配对？/ 查订单20260501 / 拆封了能退吗？）"):
    # 显示用户消息
    st.session_state.messages.append({"role": "user", "content": user_input})
    with chat_container:
        with st.chat_message("user"):
            st.write(user_input)

    # Agent 处理
    agent = st.session_state.agent

    # 切换模型（如果用户在侧边栏改了设置且点了应用）
    if api_key and agent.api_key != api_key:
        agent = CustomerServiceAgent(model=model_choice, api_key=api_key, temperature=temperature)
        st.session_state.agent = agent

    with chat_container:
        with st.chat_message("assistant"):
            # 实时展示思考过程
            thinking_placeholder = st.expander("🔍 智能体思考过程（实时）", expanded=True)

            response_text, thinking_steps = agent.run(user_input)

            # 展示思考步骤
            with thinking_placeholder:
                for step in thinking_steps:
                    icon = step.get("icon", "•")
                    phase = step.get("phase", "")
                    detail = step.get("detail", "")
                    ok = step.get("ok", True)
                    status = "✅" if ok else "❌"

                    if phase == "Act":
                        st.info(f"{icon} **{phase}** — {detail}")
                        if step.get("tool"):
                            st.code(f"📞 {step['tool']}({step.get('args', '')})")
                    elif phase == "Observe":
                        st.success(f"{icon} **{phase}** — {detail}")
                        if step.get("context"):
                            preview = step["context"][:250]
                            st.caption(f"📄 {preview}...")
                    elif phase == "Respond":
                        st.success(f"{icon} **{phase}** — {detail}")
                    else:
                        st.caption(f"{status} {icon} **{phase}** — {detail}")

            # 显示最终回复
            st.write(response_text)

    # 保存消息和思考过程
    msg_index = len(st.session_state.messages)
    st.session_state.messages.append({"role": "assistant", "content": response_text})
    st.session_state[f"thinking_{msg_index}"] = thinking_steps
