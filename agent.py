"""
智能客服智能体 — ReAct Agent 核心模块
=====================================
实现 Think → Act → Observe → Respond 自主决策循环。
支持通义千问 (Qwen) 和 DeepSeek 大模型。
"""

import re
import json
import requests
import time
from tools import (
    TOOL_REGISTRY, TOOLS_OPENAI_FORMAT,
    search_knowledge_base, check_order,
    get_product_info, check_after_sales_policy, escalate_to_human
)


class CustomerServiceAgent:
    """基于 ReAct 模式的智能客服智能体。

    自主决策循环：
        Think(意图分析) → Act(工具调用) → Observe(结果处理) → Respond(LLM生成回复)

    特性：
        - 5 个专业工具：知识库检索、订单查询、产品信息、售后政策、转人工
        - 双模型支持：通义千问 + DeepSeek
        - 对话记忆：多轮上下文保持
        - 本地兜底：API 不可用时自动降级
    """

    # 模型配置
    MODEL_CONFIGS = {
        "qwen-max": {
            "provider": "qwen",
            "url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
            "model": "qwen-max"
        },
        "qwen-plus": {
            "provider": "qwen",
            "url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
            "model": "qwen-plus"
        },
        "qwen-turbo": {
            "provider": "qwen",
            "url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
            "model": "qwen-turbo"
        },
        "deepseek": {
            "provider": "deepseek",
            "url": "https://api.deepseek.com/v1/chat/completions",
            "model": "deepseek-chat"
        }
    }

    # 默认从环境变量 / Streamlit Secrets 读取
    DEFAULT_API_KEY = None

    def __init__(self, model="qwen-max", api_key=None, temperature=0.3):
        """
        Args:
            model: 模型标识，如 "qwen-max", "deepseek"
            api_key: API 密钥，不提供则使用内置默认 Key
            temperature: 生成温度 (0.0-1.0)
        """
        self.model = model
        self.api_key = api_key or self.DEFAULT_API_KEY
        self.temperature = temperature
        self.config = self.MODEL_CONFIGS.get(model, self.MODEL_CONFIGS["qwen-max"])

        # 对话记忆
        self.memory = []  # [(role, content), ...]
        self.max_memory_turns = 10

        # 可用工具
        self.tools = TOOL_REGISTRY

    # ================================================================
    #  ReAct 主循环
    # ================================================================

    def run(self, user_input):
        """执行智能体主循环，返回 (response_text, thinking_steps)。

        thinking_steps 为列表，每项: {phase, icon, detail, ok}
        可供 Streamlit UI 渲染思考过程面板。
        """
        steps = []
        self._add_to_memory("user", user_input)

        # ── Phase 1: Think — 意图分类 ──
        step1 = self._think(user_input)
        steps.append(step1)

        # ── Phase 2: Act — 执行工具 ──
        step2 = self._act(user_input, step1["intent"])
        steps.append(step2)

        # ── Phase 3: Observe — 处理结果 ──
        step3 = self._observe(step2)
        steps.append(step3)

        # ── Phase 4: Decide — 是否需要更多信息 ──
        if step3.get("need_more"):
            step4 = self._act(user_input, step3.get("next_intent", step1["intent"]))
            steps.append(step4)
            step5 = self._observe(step4)
            steps.append(step5)
            combined_context = step3["context"] + "\n" + step5["context"]
        else:
            combined_context = step3["context"]

        # ── Phase 5: Respond — LLM 生成回复 ──
        step_final = self._respond(user_input, combined_context, steps)
        steps.append(step_final)

        # 记忆存储
        self._add_to_memory("assistant", step_final["response"])

        return step_final["response"], steps

    # ================================================================
    #  Think — 意图分析
    # ================================================================

    def _think(self, user_input):
        """分析用户意图，决定调用哪个工具。"""
        text = user_input.lower()

        # 规则 + 关键词快速分类（比 LLM 分类更快更准）
        if self._match_any(text, ["订单", "物流", "快递", "单号", "发货", "查一下20"]):
            intent = "order_query"
            detail = "识别到「订单/物流」关键词 → 意图：订单查询"
        elif self._match_any(text, ["退", "换货", "保修", "拆封", "激活", "无理由", "政策"]):
            intent = "policy_query"
            detail = "识别到「售后/政策」关键词 → 意图：售后政策查询"
        elif self._match_any(text, ["参数", "续航", "降噪", "配对", "蓝牙", "充电", "规格", "怎么样", "耳机", "平板", "键盘"]):
            if self._match_any(text, ["参数", "续航", "降噪", "蓝牙", "充电", "规格", "配对"]):
                intent = "product_query"
                detail = "识别到「产品参数」关键词 → 意图：产品信息查询"
            else:
                intent = "product_query"
                detail = "识别到「产品咨询」关键词 → 意图：产品信息+知识库检索"
        elif self._match_any(text, ["人工", "转人工", "客服电话", "投诉"]):
            intent = "escalate"
            detail = "识别到「转人工」关键词 → 意图：升级人工客服"
        else:
            intent = "knowledge_query"
            detail = "通用咨询 → 意图：知识库检索"

        return {
            "phase": "Think",
            "icon": "🧠",
            "detail": detail,
            "intent": intent,
            "ok": True
        }

    def _match_any(self, text, keywords):
        """判断文本是否包含任一关键词"""
        return any(kw in text for kw in keywords)

    # ================================================================
    #  Act — 工具调用
    # ================================================================

    def _act(self, user_input, intent):
        """根据意图选择并执行工具。"""
        tool_map = {
            "order_query": ("check_order", self._extract_order_id(user_input)),
            "product_query": ("search_knowledge_base", user_input),
            "policy_query": ("check_after_sales_policy", intent.replace("policy_query", "退换货") if intent == "policy_query" else user_input),
            "knowledge_query": ("search_knowledge_base", user_input),
            "escalate": ("escalate_to_human", "用户要求转人工客服"),
        }

        # 优化：对于 policy_query，从文本中提取具体政策类型
        if intent == "policy_query":
            policy_type = self._extract_policy_type(user_input)
            tool_name = "check_after_sales_policy"
            tool_args = policy_type
        elif intent == "product_query" and self._match_any(user_input.lower(), ["参数", "续航", "降噪", "配对", "蓝牙", "充电"]):
            # 产品参数查询 → 同时用知识库检索
            tool_name, tool_args = "search_knowledge_base", user_input
        else:
            tool_name, tool_args = tool_map.get(intent, ("search_knowledge_base", user_input))

        # 执行工具
        tool_func = self.tools.get(tool_name)
        try:
            if tool_name == "check_order":
                result, ok = tool_func(tool_args)
            elif tool_name == "escalate_to_human":
                result, ok = tool_func(user_input)
            else:
                result, ok = tool_func(tool_args)
        except Exception as e:
            result = f"工具调用异常: {str(e)}"
            ok = False

        return {
            "phase": "Act",
            "icon": "🔧",
            "detail": f"调用工具「{tool_name}」",
            "tool": tool_name,
            "args": str(tool_args)[:80],
            "result": result,
            "ok": ok,
            "intent": intent
        }

    def _extract_order_id(self, text):
        """从用户输入中提取订单号"""
        patterns = [
            r'订单号[：:\s]*([0-9]{8})',
            r'单号[：:\s]*([0-9]{8})',
            r'(?:查|查询|查一下)\s*([0-9]{8})',
            r'([0-9]{8})',
        ]
        for pat in patterns:
            m = re.search(pat, text)
            if m:
                return m.group(1)
        return "20260501"

    def _extract_policy_type(self, text):
        """从用户输入中提取政策类型"""
        policy_map = {
            "退": "退换货", "换货": "退换货", "无理由": "退换货",
            "保修": "保修", "维修": "保修",
            "拆封": "拆封", "激活": "拆封",
            "质量": "质量", "退款": "退款",
        }
        for keyword, ptype in policy_map.items():
            if keyword in text:
                return ptype
        return "退换货"

    # ================================================================
    #  Observe — 结果处理
    # ================================================================

    def _observe(self, act_step):
        """处理工具执行结果，判断是否需要进一步行动。"""
        result = act_step.get("result", "")
        ok = act_step.get("ok", False)

        if not ok:
            # 工具调用失败 → 降级为知识库检索
            fallback_result, _ = search_knowledge_base(act_step.get("args", ""))
            return {
                "phase": "Observe",
                "icon": "👁️",
                "detail": "工具返回异常，已降级为知识库检索",
                "context": fallback_result,
                "need_more": False,
                "ok": True
            }

        need_more = False
        next_intent = None

        # 判断是否需要补充信息
        if "未查到" in result or "未找到" in result or "未匹配" in result:
            need_more = True
            next_intent = "knowledge_query"

        return {
            "phase": "Observe",
            "icon": "👁️",
            "detail": f"获取到 {len(result)} 字符的检索结果",
            "context": result,
            "need_more": need_more,
            "next_intent": next_intent,
            "ok": True
        }

    # ================================================================
    #  Respond — LLM 生成最终回复
    # ================================================================

    def _respond(self, user_input, context, steps):
        """调用大模型生成最终回复，融合知识库上下文和对话历史。"""
        system_prompt = self._build_system_prompt(context)

        # 先尝试 LLM
        try:
            response_text = self._call_llm(system_prompt, user_input)
            return {
                "phase": "Respond",
                "icon": "💬",
                "detail": f"大模型 ({self.model}) 生成回复成功",
                "response": response_text,
                "ok": True
            }
        except Exception as e:
            # 降级：本地引擎
            return self._fallback_respond(user_input, context, str(e))

    def _build_system_prompt(self, context):
        """构建增强 System Prompt"""
        memory_text = self._format_memory()

        parts = [
            "你是「天成电子旗舰店」的 AI 智能客服智能体，由大模型驱动，具备自主决策能力。",
            "",
            "【你的能力】",
            "1. 📚 知识库检索：基于企业私有知识库回答产品参数、使用方法、售后政策",
            "2. 📦 订单查询：查询订单状态、物流信息",
            "3. 📋 政策咨询：解答退换货、保修等售后问题",
            "4. 🎫 转人工：当无法解答时升级至人工客服",
            "",
            "【回答规则】",
            "- 严格基于下方【检索到的知识】回答，不要编造信息",
            "- 知识库没有的内容，礼貌引导用户联系人工客服",
            "- 保持专业、友好、简洁的风格",
            "- 使用适当的 emoji 提升可读性",
        ]

        if memory_text:
            parts.insert(1, f"【对话历史】\n{memory_text}")

        if context and context.strip():
            parts.insert(3, f"【检索到的知识】\n{context}")

        parts.append("")
        parts.append("【身份标识】工号：2025314092-谭振鹏 | 智能体架构：ReAct | 模型：" + self.model)

        return "\n".join(parts)

    def _format_memory(self):
        """格式化对话记忆"""
        if not self.memory:
            return ""
        lines = []
        for role, content in self.memory[-6:]:
            role_text = "用户" if role == "user" else "客服"
            lines.append(f"{role_text}: {content[:200]}")
        return "\n".join(lines)

    def _call_llm(self, system_prompt, user_prompt):
        """调用大模型 API（支持 Qwen / DeepSeek）"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        data = {
            "model": self.config["model"],
            "messages": messages,
            "temperature": self.temperature,
            "tools": TOOLS_OPENAI_FORMAT,
            "tool_choice": "auto"
        }

        response = requests.post(
            self.config["url"],
            headers=headers,
            json=data,
            timeout=30
        )

        if response.status_code != 200:
            raise Exception(f"API 返回 {response.status_code}: {response.text[:200]}")

        resp_json = response.json()
        choice = resp_json["choices"][0]

        # 处理 Function Calling 响应
        if "tool_calls" in choice["message"] and choice["message"]["tool_calls"]:
            tool_call = choice["message"]["tool_calls"][0]
            func_name = tool_call["function"]["name"]
            func_args = json.loads(tool_call["function"]["arguments"])

            # 执行工具
            tool_func = self.tools.get(func_name)
            if tool_func:
                if func_name == "check_order":
                    tool_result, _ = tool_func(func_args.get("order_id", ""))
                elif func_name == "escalate_to_human":
                    tool_result, _ = tool_func(func_args.get("reason", ""))
                else:
                    tool_result, _ = tool_func(user_prompt)
            else:
                tool_result = f"未知工具: {func_name}"

            # 二次调用生成最终回复
            followup_msg = f"工具「{func_name}」的执行结果：\n{tool_result}\n\n请基于以上结果回答用户问题：「{user_prompt}」"
            followup_data = {
                "model": self.config["model"],
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": followup_msg}
                ],
                "temperature": self.temperature
            }
            followup_resp = requests.post(
                self.config["url"],
                headers=headers,
                json=followup_data,
                timeout=30
            )
            return followup_resp.json()["choices"][0]["message"]["content"]

        return choice["message"]["content"]

    # ================================================================
    #  Fallback — 本地兜底引擎
    # ================================================================

    def _fallback_respond(self, user_input, context, error_msg):
        """本地规则引擎 — LLM API 不可用时的兜底回复"""
        text = user_input.lower()

        if self._match_any(text, ["配对", "耳机", "蓝牙"]):
            reply = (
                "**天成X1智能降噪耳机 (TC-X1) 配对方法**：\n\n"
                "1. 将耳机放入充电盒中\n"
                "2. 打开充电盒盖子\n"
                "3. 长按盒子背部复位按键 3 秒，直到指示灯闪烁白灯\n"
                "4. 在手机蓝牙列表中搜索「TC-X1」进行配对\n\n"
                "📋 工号：2025314092-谭振鹏 | 本地引擎"
            )
        elif self._match_any(text, ["退", "换货", "7天", "无理由", "保修"]):
            reply = (
                "**天成电子售后服务政策**：\n\n"
                "- 7天无理由退换货（商品完好、未拆封激活）\n"
                "- 15天内非人为性能故障免费换新\n"
                "- 整机保修1年，主要部件保修2年\n\n"
                "📋 工号：2025314092-谭振鹏 | 本地引擎"
            )
        elif self._match_any(text, ["续航", "电池", "电量"]):
            reply = (
                "**天成X1 续航参数**：\n\n"
                "- 开启降噪单次续航：7小时\n"
                "- 配合充电盒最高：30小时\n"
                "- 支持快充：充电10分钟，听歌2小时\n\n"
                "📋 工号：2025314092-谭振鹏 | 本地引擎"
            )
        elif self._match_any(text, ["降噪"]):
            reply = (
                "**天成X1 降噪参数**：\n\n"
                "- 降噪深度：45dB 主动降噪 (ANC)\n"
                "- 蓝牙版本：Bluetooth 5.3\n"
                "- 充电接口：Type-C\n\n"
                "📋 工号：2025314092-谭振鹏 | 本地引擎"
            )
        elif context and context.strip() and "未匹配" not in context:
            reply = f"根据知识库信息：\n\n{context[:800]}\n\n⚠️ 当前运行在本地引擎模式（云端 API 暂时不可用：{error_msg[:100]}）。\n📋 工号：2025314092-谭振鹏 | 本地引擎"
        else:
            reply = (
                f"您好！我是天成电子 AI 智能客服（当前运行在本地引擎模式）。\n\n"
                f"我可以帮您解答：\n"
                f"📦 订单查询（如「查订单20260501」）\n"
                f"🎧 产品咨询（如「耳机怎么配对」「续航多久」）\n"
                f"📋 售后政策（如「拆封了能退吗」）\n\n"
                f"⚠️ 云端大模型暂时不可用，已启用本地引擎保障服务。\n"
                f"📋 工号：2025314092-谭振鹏 | 本地引擎"
            )

        return {
            "phase": "Respond",
            "icon": "⚠️",
            "detail": f"云端 API 不可用，本地引擎生成回复 ({error_msg[:60]})",
            "response": reply,
            "ok": True
        }

    # ================================================================
    #  记忆管理
    # ================================================================

    def _add_to_memory(self, role, content):
        """添加消息到对话记忆"""
        self.memory.append((role, content))
        if len(self.memory) > self.max_memory_turns * 2:
            self.memory = self.memory[-(self.max_memory_turns * 2):]

    def clear_memory(self):
        """清空对话记忆"""
        self.memory = []

    def get_memory_count(self):
        """获取记忆条数"""
        return len(self.memory)
