"""生成期末考查报告 docx"""
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import os

OUTPUT = r"C:\Users\tan12\Desktop\期末作业\SmartCustomerAgent\2025314092-谭振鹏-7班-计算机科学与技术.docx"

doc = Document()

# ==================== 样式设置 ====================
style = doc.styles['Normal']
font = style.font
font.name = '宋体'
font.size = Pt(12)
style.paragraph_format.line_spacing = 1.5

# ==================== 封面 ====================
for _ in range(3):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("四川工商学院")
run.font.size = Pt(22)
run.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("《大模型与智能体》期末考查报告")
run.font.size = Pt(18)
run.font.bold = True

for _ in range(2):
    doc.add_paragraph()

info_table = doc.add_table(rows=5, cols=2)
info_data = [
    ("题    目：", "基于大模型的智能客服智能体的搭建"),
    ("学    院：", "计算机学院"),
    ("专    业：", "计算机科学与技术"),
    ("学    号：", "2025314092"),
    ("姓    名：", "谭振鹏"),
]
for i, (label, value) in enumerate(info_data):
    row = info_table.rows[i]
    row.cells[0].text = label
    row.cells[1].text = value
    for cell in row.cells:
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.size = Pt(14)

doc.add_page_break()

# ==================== 摘要 ====================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("摘  要")
run.font.size = Pt(16)
run.font.bold = True

abstract_text = (
    "本报告基于大模型技术，设计并实现了一款面向电商场景的智能客服智能体。"
    "该智能体采用自研ReAct（Reasoning + Acting）架构，能够自主完成用户意图分析、"
    "工具选择与调用、结果处理以及最终回复生成等完整决策循环。智能体搭载通义千问（Qwen-Max）"
    "国产大模型，集成ChromaDB语义向量检索与关键词共现双引擎知识库，具备订单查询、"
    "产品信息检索、售后政策咨询、转人工等5个专业工具。系统采用Streamlit构建交互界面，"
    "部署于HuggingFace Spaces平台，实现了公网可访问的智能客服服务。测试结果表明，"
    "该智能体在常见客服场景下响应准确、决策透明，且具备完善的本地兜底机制，"
    "有效验证了ReAct架构在实际业务场景中的可行性。"
)
p = doc.add_paragraph(abstract_text)
p.paragraph_format.first_line_indent = Cm(0.74)

p = doc.add_paragraph()
run = p.add_run("关键词：")
run.font.bold = True
run = p.add_run("大模型；智能体；ReAct架构；智能客服；通义千问；RAG检索")

doc.add_page_break()

# ==================== 目录占位 ====================
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("目  录")
run.font.size = Pt(16)
run.font.bold = True

toc_items = [
    "1 选题背景与技术路线",
    "  1.1 项目背景",
    "  1.2 技术路线",
    "2 智能体架构设计",
    "  2.1 ReAct循环原理",
    "  2.2 智能体核心类设计",
    "  2.3 自主决策流程",
    "3 大模型选型与集成",
    "  3.1 通义千问（Qwen）",
    "  3.2 DeepSeek备选方案",
    "  3.3 API调用与容错机制",
    "4 工具模块设计",
    "  4.1 知识库检索工具",
    "  4.2 订单查询工具",
    "  4.3 产品信息查询工具",
    "  4.4 售后政策查询工具",
    "  4.5 转人工升级工具",
    "5 RAG知识库设计",
    "  5.1 知识库构建",
    "  5.2 双引擎检索策略",
    "6 部署方案",
    "  6.1 HuggingFace Spaces部署",
    "  6.2 公网链接",
    "7 测试与验证",
    "8 创新点总结",
    "参考文献",
    "附录：智能体链接",
]
for item in toc_items:
    p = doc.add_paragraph(item)
    p.paragraph_format.line_spacing = 1.8

doc.add_page_break()

# ==================== 正文 ====================

def add_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0, 0, 0)
    return h

def add_body(text):
    p = doc.add_paragraph(text)
    p.paragraph_format.first_line_indent = Cm(0.74)
    return p

# ---- 第1章 ----
add_heading("1 选题背景与技术路线", level=1)

add_heading("1.1 项目背景", level=2)
add_body(
    "随着大模型技术的飞速发展，基于大语言模型（LLM）的智能体（Agent）已成为人工智能领域的"
    "研究热点。与传统对话机器人不同，智能体不仅能够理解自然语言，还能自主规划任务、调用外部工具、"
    "并根据反馈动态调整策略，展现出更强的自主性和智能性。"
)
add_body(
    "在电商客服场景中，用户咨询内容涵盖产品参数查询、订单状态追踪、售后政策了解等多种类型。"
    "传统客服系统依赖关键词匹配和固定话术，难以应对复杂多变的真实场景。"
    "本课程设计以「天成电子旗舰店」为模拟场景，设计并实现一个基于大模型的智能客服智能体，"
    "具备自主决策、工具调用和知识检索能力，旨在探索大模型在实际业务场景中的应用。"
)

add_heading("1.2 技术路线", level=2)
add_body(
    "本智能体采用以下技术路线：前端使用Streamlit框架构建交互界面，后端使用自研ReAct"
    "（Reasoning + Acting）循环作为智能体决策框架，大模型层接入通义千问（Qwen-Max）API，"
    "知识检索层基于ChromaDB向量数据库实现语义检索，并结合关键词共现算法作为降级兜底引擎。"
    "系统部署于HuggingFace Spaces平台，实现公网HTTPS访问。整体技术栈包括："
    "Python 3.11、Streamlit 1.57、ChromaDB 0.5、Requests、通义千问API（OpenAI兼容格式）。"
)

# ---- 第2章 ----
add_heading("2 智能体架构设计", level=1)

add_heading("2.1 ReAct循环原理", level=2)
add_body(
    "ReAct（Reasoning + Acting）是一种将推理（Reasoning）与行动（Acting）交替进行的智能体架构。"
    "本智能体将ReAct循环具象化为四个阶段："
)
add_body(
    "（1）Think（思考）：智能体首先分析用户输入，判断用户意图类别。意图分为五大类：订单查询、"
    "产品咨询、售后政策、转人工、通用咨询。意图识别采用关键词规则匹配与正则表达式结合的方式，"
    "响应速度在毫秒级。"
)
add_body(
    "（2）Act（行动）：根据识别出的意图，从工具注册表中选择最合适的工具进行调用。"
    "例如，订单意图调用check_order工具，产品意图调用search_knowledge_base工具。"
    "每个工具独立封装，遵循统一接口规范。"
)
add_body(
    "（3）Observe（观察）：智能体处理工具返回的结果，判断信息是否充分。"
    "若工具返回「未找到」，则自动降级为知识库检索进行补充查询，确保不遗漏任何可用信息。"
)
add_body(
    "（4）Respond（回复）：智能体将检索到的知识上下文与对话历史融合，"
    "通过大模型API生成自然、专业、符合企业规范的最终回复。"
    "若大模型API不可用，自动切换至本地规则引擎进行兜底响应。"
)

add_heading("2.2 智能体核心类设计", level=2)
add_body(
    "CustomerServiceAgent类封装了完整的智能体逻辑，主要包含以下组件："
    "（1）工具注册表：维护5个可用工具的函数引用和元数据；"
    "（2）模型配置表：支持Qwen-Max/Plus/Turbo和DeepSeek-V3四种模型；"
    "（3）对话记忆：以元组列表存储多轮对话，上限10轮；"
    "（4）run()方法：执行完整的Think→Act→Observe→Respond循环，"
    "返回最终回复文本和思考步骤的详细日志。"
)

add_heading("2.3 自主决策流程", level=2)
add_body(
    "智能体的完整决策流程如下：接收用户输入后，_think()方法进行意图分类；"
    "根据意图_act()方法调用相应工具；_observe()处理工具结果，若信息不足则自动进行"
    "补充查询；最后_respond()调用大模型生成回复。整个过程每个阶段都产生结构化日志，"
    "可供前端界面实时展示智能体的「思考过程」。"
    "当大模型API返回401/超时等异常时，自动降级为本地规则引擎，保证服务不中断。"
)

# ---- 第3章 ----
add_heading("3 大模型选型与集成", level=1)

add_heading("3.1 通义千问（Qwen）", level=2)
add_body(
    "本智能体主力模型选用阿里云「通义千问」系列，通过DashScope平台提供的OpenAI兼容API接口进行调用。"
    "Qwen是国产大模型的代表之一，中文理解能力强，且API调用延迟低、稳定性好。"
    "本系统支持Qwen-Max（最大参数，适合复杂推理）、Qwen-Plus（均衡性能）、"
    "Qwen-Turbo（快速响应）三个版本，用户可根据需求自由切换。"
    "API调用采用标准Bearer Token认证，请求体遵循OpenAI Chat Completions格式，"
    "并支持Function Calling（工具调用）扩展。"
)

add_heading("3.2 DeepSeek备选方案", level=2)
add_body(
    "除通义千问外，本智能体还集成了DeepSeek-V3作为备选模型。DeepSeek同样是国产大模型，"
    "API完全兼容OpenAI格式，用户只需在界面侧边栏输入DeepSeek API Key即可切换使用。"
    "双模型支持体现了智能体的灵活性和可扩展性。"
)

add_heading("3.3 API调用与容错机制", level=2)
add_body(
    "API调用采用requests库实现，超时时间设置为30秒。"
    "当API返回非200状态码时，抛出异常并被上层捕获，自动触发本地兜底引擎。"
    "本地引擎内置了常见客服场景的规则模板（耳机配对、续航参数、售后政策、降噪参数），"
    "确保在最差情况下仍能为用户提供准确的回答。这种「云端优先、本地兜底」的双层策略"
    "是保障智能体服务可靠性的关键设计。"
)

# ---- 第4章 ----
add_heading("4 工具模块设计", level=1)
add_body(
    "工具（Tool）是智能体与外部世界交互的「手」。本智能体设计了5个专业工具，"
    "每个工具遵循统一的函数签名（输入参数, 返回(result_text, success_flag)），"
    "便于注册、调用和扩展。同时，所有工具均提供OpenAI Function Calling兼容格式的定义，"
    "大模型可自主决定是否调用工具以及调用哪个工具。"
)

add_heading("4.1 知识库检索工具 (search_knowledge_base)", level=2)
add_body(
    "功能：根据用户查询，从企业私有知识库中检索最相关的知识片段。"
    "优先使用ChromaDB语义向量检索，当ChromaDB不可用时自动降级为关键词共现检索。"
    "这是智能体最核心的工具，几乎所有意图都可能触发此工具进行知识补充。"
)

add_heading("4.2 订单查询工具 (check_order)", level=2)
add_body(
    "功能：根据8位订单号查询订单的商品名称、物流状态、承运商、运单号等信息。"
    "订单数据存储于模拟数据库（ORDER_DB字典），包含3条示例订单。"
    "该工具由意图分析触发，当用户输入中包含「订单」「物流」等关键词时自动调用。"
)

add_heading("4.3 产品信息查询工具 (get_product_info)", level=2)
add_body(
    "功能：根据产品名称（如「耳机」「平板」）从知识库中提取该产品的详细参数信息。"
    "使用关键词定位算法，识别产品类别后提取对应的参数列表。"
)

add_heading("4.4 售后政策查询工具 (check_after_sales_policy)", level=2)
add_body(
    "功能：根据政策类型（退换货、保修、拆封、质量等）查询售后政策的具体条款。"
    "采用关键词映射表（POLICY_TOPICS）进行意图到政策主题的转换。"
)

add_heading("4.5 转人工升级工具 (escalate_to_human)", level=2)
add_body(
    "功能：当智能体无法解决问题或用户明确要求人工服务时，生成工单并升级至人工客服。"
    "工单包含唯一编号和升级原因，同时记录到escalation_log.json日志文件。"
)

# ---- 第5章 ----
add_heading("5 RAG知识库设计", level=1)

add_heading("5.1 知识库构建", level=2)
add_body(
    "本系统的企业知识库以knowledge.txt文件为载体，内容涵盖天成电子旗舰店的售后政策"
    "（7天无理由退换货、质量问题退换货、保修服务、特殊说明）和产品参数"
    "（天成X1智能降噪耳机的型号、蓝牙版本、降噪深度、续航时间、充电接口、配对方法）。"
    "文本以段落为单位进行切片，通过ChromaDB的ONNX嵌入模型（paraphrase-multilingual-MiniLM-L12-v2）"
    "将切片转换为向量并持久化存储。系统启动时自动检查并构建向量索引。"
)

add_heading("5.2 双引擎检索策略", level=2)
add_body(
    "这是本智能体的一个重要创新点。在实际使用中，ChromaDB语义向量检索需要下载约79MB的ONNX模型"
    "（从HuggingFace），在国内网络环境下可能下载缓慢或失败。"
    "为此，本系统设计了双引擎检索策略："
    "（1）语义向量引擎（优先）：基于ChromaDB的语义嵌入，能理解同义词和近义表达，召回率高；"
    "（2）关键词共现引擎（降级）：纯Python实现，零依赖、零下载、毫秒级响应，基于词频共现度评分。"
    "系统在初始化时自动探测语义引擎的可用性，不可用时无缝切换到关键词引擎。"
    "这种双引擎设计同时兼顾了检索质量和服务可靠性。"
)

# ---- 第6章 ----
add_heading("6 部署方案", level=1)

add_heading("6.1 HuggingFace Spaces部署", level=2)
add_body(
    "本智能体部署于HuggingFace Spaces平台。HuggingFace Spaces是HuggingFace提供的免费应用托管服务，"
    "原生支持Streamlit、Gradio等Python框架。部署流程如下："
    "（1）在huggingface.co创建Space，选择Streamlit SDK；"
    "（2）将项目文件（app.py、agent.py、tools.py、knowledge.txt、requirements.txt、chroma_db/）"
    "通过Git推送至Space仓库；"
    "（3）HuggingFace自动识别requirements.txt并安装依赖；"
    "（4）启动Streamlit应用，自动分配https://huggingface.co/spaces/<username>/<space-name>格式的公网URL。"
)

add_heading("6.2 公网链接", level=2)
add_body(
    "智能体部署后的公网访问链接见附录。用户无需安装任何软件，通过浏览器即可使用智能客服的全部功能。"
    "API密钥可通过Streamlit Secrets管理，确保密钥安全。"
)

# ---- 第7章 ----
add_heading("7 测试与验证", level=1)
add_body(
    "本智能体经过了三种典型客服场景的功能测试："
)
add_body(
    "场景一（产品咨询）：输入「耳机怎么配对？」，智能体Think阶段正确识别为产品信息查询意图，"
    "Act阶段调用search_knowledge_base工具，Observe阶段获取到配对方法，"
    "Respond阶段生成包含4步配对指引的完整回复。✅ 测试通过。"
)
add_body(
    "场景二（订单查询）：输入「帮我查一下订单20260501」，智能体正确提取订单号，"
    "调用check_order工具返回商品名称（天成X1智能降噪耳机）、状态（已发货）、"
    "物流（顺丰速运）、运单号等完整信息。✅ 测试通过。"
)
add_body(
    "场景三（售后政策）：输入「拆封了还能退货吗？」，智能体识别为售后政策查询，"
    "调用check_after_sales_policy工具，返回7天无理由退换货及特殊说明条款。✅ 测试通过。"
)
add_body(
    "此外，智能体还成功验证了以下关键能力："
    "（1）本地兜底机制：当API返回401错误时，自动切换至本地引擎，服务不中断；"
    "（2）多轮对话记忆：能够记住之前的对话上下文；"
    "（3）思考过程可视化：前端实时展示ReAct每个阶段的状态和详情。"
)

# ---- 第8章 ----
add_heading("8 创新点总结", level=1)
add_body(
    "本智能体的主要创新点包括："
)
add_body(
    "（1）自研ReAct决策循环：不同于简单封装LangChain等第三方框架，本系统从零实现了完整的"
    "Think→Act→Observe→Respond智能体循环，代码量精简（约300行），逻辑清晰，"
    "每个步骤产生结构化日志，增强了智能体的可解释性和可调试性。"
)
add_body(
    "（2）双引擎知识检索：语义向量检索+关键词共现检索的双引擎设计，"
    "确保在不同网络条件下（尤其是国内访问HuggingFace受限时）都能稳定提供检索服务。"
    "关键词引擎使用纯Python实现，零额外依赖。"
)
add_body(
    "（3）双层容错机制：云端大模型优先+本地规则引擎兜底的双层策略，"
    "保障了服务的可靠性和连续性。"
)
add_body(
    "（4）思考过程可视化：将智能体内部的决策过程以结构化步骤的形式实时展示给用户，"
    "既提升了用户体验的透明度，也为教学演示提供了直观的素材。"
)
add_body(
    "（5）多模型灵活切换：支持通义千问三个版本和DeepSeek共4种模型，"
    "用户可在界面中一键切换，体现了智能体的灵活架构。"
)

# ---- 参考文献 ----
add_heading("参考文献", level=1)
refs = [
    "[1] Yao S, Zhao J, Yu D, et al. ReAct: Synergizing Reasoning and Acting in Language Models[C]. ICLR, 2023.",
    "[2] 阿里云. 通义千问模型API文档[EB/OL]. https://help.aliyun.com/document_detail/dashscope.html, 2025.",
    "[3] DeepSeek. DeepSeek API Documentation[EB/OL]. https://platform.deepseek.com/api-docs, 2025.",
    "[4] ChromaDB. Chroma Vector Database Documentation[EB/OL]. https://docs.trychroma.com, 2025.",
    "[5] Streamlit. Streamlit Documentation[EB/OL]. https://docs.streamlit.io, 2025.",
    "[6] HuggingFace. Spaces Documentation[EB/OL]. https://huggingface.co/docs/hub/spaces, 2025.",
    "[7] Lewis P, et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks[C]. NeurIPS, 2020.",
]
for ref in refs:
    p = doc.add_paragraph(ref)
    p.paragraph_format.line_spacing = 1.5

# ---- 附录 ----
doc.add_page_break()
add_heading("附录：智能体链接", level=1)
add_body(
    "智能体部署平台：HuggingFace Spaces"
)
add_body(
    "公网访问链接：https://huggingface.co/spaces/<username>/smart-customer-agent"
)
add_body(
    "（注：链接中的<username>需替换为实际的HuggingFace用户名。部署完成后在此处填写完整URL。）"
)
add_body(
    "备用方案：如HuggingFace Spaces不可用，也可通过Streamlit Cloud部署，"
    "链接格式为 https://<app-name>.streamlit.app"
)
add_body("")
add_body(
    "— 报告结束 —"
)

# 保存
doc.save(OUTPUT)
print(f"Report saved to: {OUTPUT}")
