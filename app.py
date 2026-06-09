"""
教师作业批改助手 - 主界面
基于Streamlit构建的Web应用
"""

import json
import os
import streamlit as st
from config import AVAILABLE_MODELS, SUBJECTS, HISTORY_DIR
from services.grading_service import GradingService
from utils.formatter import format_grading_result, format_analysis_result

# ========== 页面配置 ==========
st.set_page_config(
    page_title="教师作业批改助手",
    page_icon="📚",
    layout="wide",
)

# ========== 初始化Session State ==========
if "grading_service" not in st.session_state:
    st.session_state.grading_service = GradingService()
if "history" not in st.session_state:
    st.session_state.history = []  # 存储批改历史，用于学情分析

# ========== 侧边栏 ==========
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/book-shelf.png", width=80)
    st.title("教师作业批改助手")
    st.markdown("---")

    # 模型选择
    st.subheader("模型设置")
    model_display = st.selectbox(
        "选择批改大模型",
        list(AVAILABLE_MODELS.keys()),
        index=0,
    )
    model_id, provider = AVAILABLE_MODELS[model_display]
    st.session_state.grading_service.switch_model(model_id, (model_id, provider))
    # 显示当前provider类型
    tag = "🖥️本地" if provider == "ollama" else "☁️云端"
    st.caption(f"当前：{tag} {model_id}")

    st.markdown("---")

    # 功能导航
    st.subheader("功能导航")
    page = st.radio(
        "选择功能",
        ["📝 作业批改", "📊 学情分析", "📖 使用指南"],
        label_visibility="collapsed",
    )

    st.markdown("---")

    # 批改历史
    if st.session_state.history:
        st.subheader("批改历史")
        for i, record in enumerate(st.session_state.history):
            st.markdown(
                f"**{record['subject']}** | 分数：{record.get('总分', 'N/A')} | {record['timestamp']}"
            )

# ========== 主内容区 ==========

# ---------- 页面1：作业批改 ----------
if page == "📝 作业批改":
    st.header("📝 作业批改")
    st.markdown("上传或输入学生作业，AI将自动进行专业批改。")

    # 学科选择
    col1, col2 = st.columns([1, 3])
    with col1:
        subject = st.selectbox("选择学科", SUBJECTS)
    with col2:
        st.markdown(
            f"当前学科：**{subject}** — "
            f"将使用{subject}专业批改模板进行评分"
        )

    st.markdown("---")

    # 作业输入方式
    input_mode = st.tabs(["✏️ 文本输入", "📄 文件上传"])

    homework_content = ""

    with input_mode[0]:
        homework_content = st.text_area(
            "输入学生作业内容",
            height=300,
            placeholder=f"请在此粘贴学生的{subject}作业内容...",
        )

    with input_mode[1]:
        uploaded_file = st.file_uploader(
            "上传作业文件",
            type=["txt", "docx"],
            help="支持 .txt 和 .docx 格式",
        )
        if uploaded_file is not None:
            if uploaded_file.name.endswith(".txt"):
                homework_content = uploaded_file.read().decode("utf-8")
            elif uploaded_file.name.endswith(".docx"):
                try:
                    from docx import Document
                    doc = Document(uploaded_file)
                    homework_content = "\n".join(
                        [para.text for para in doc.paragraphs]
                    )
                except ImportError:
                    st.error("请安装python-docx：pip install python-docx")

    # 批改按钮
    st.markdown("---")
    if st.button("🚀 开始批改", type="primary", use_container_width=True):
        if not homework_content.strip():
            st.warning("请先输入或上传作业内容！")
        else:
            with st.spinner(f"正在使用 {model_display} 批改{subject}作业，请稍候..."):
                result = st.session_state.grading_service.grade(
                    subject, homework_content
                )

            # 保存到历史
            from datetime import datetime
            record = {
                "subject": subject,
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "content_preview": homework_content[:50] + "...",
                **result,
            }
            # 提取总分到顶层
            if "总分" not in record and isinstance(result, dict):
                record["总分"] = result.get("总分", "N/A")
            st.session_state.history.append(record)

            # 展示结果
            st.markdown("---")
            st.markdown(f"## 批改结果 - {subject}")
            format_grading_result(result, subject)

            # 下载按钮
            st.download_button(
                "📥 下载批改结果（JSON）",
                json.dumps(result, ensure_ascii=False, indent=2),
                file_name=f"批改结果_{subject}.json",
                mime="application/json",
            )

# ---------- 页面2：学情分析 ----------
elif page == "📊 学情分析":
    st.header("📊 学情分析报告")
    st.markdown("基于历史批改数据，AI自动生成学情分析报告。")

    if not st.session_state.history:
        st.info("暂无批改历史数据，请先完成至少一次作业批改。")
    else:
        st.success(f"当前共有 **{len(st.session_state.history)}** 条批改记录")

        # 选择纳入分析的记录
        st.subheader("选择分析数据")
        selected_indices = []
        for i, record in enumerate(st.session_state.history):
            checked = st.checkbox(
                f"{record.get('subject', '?')} | {record.get('timestamp', '')} | "
                f"分数：{record.get('总分', 'N/A')}",
                value=True,
                key=f"select_{i}",
            )
            if checked:
                selected_indices.append(i)

        if st.button("📈 生成学情分析报告", type="primary", use_container_width=True):
            if not selected_indices:
                st.warning("请至少选择一条批改记录！")
            else:
                selected_data = [st.session_state.history[i] for i in selected_indices]
                with st.spinner("正在生成学情分析报告，请稍候..."):
                    result = st.session_state.grading_service.analyze(selected_data)

                st.markdown("---")
                st.markdown("## 学情分析报告")
                format_analysis_result(result)

                st.download_button(
                    "📥 下载分析报告（JSON）",
                    json.dumps(result, ensure_ascii=False, indent=2),
                    file_name="学情分析报告.json",
                    mime="application/json",
                )

# ---------- 页面3：使用指南 ----------
elif page == "📖 使用指南":
    st.header("📖 使用指南")

    st.markdown("""
    ### 欢迎使用教师作业批改助手！

    本工具基于大语言模型（DeepSeek），为教师提供智能化的作业批改和学情分析服务。

    ---

    ### 📝 作业批改功能

    1. **选择学科**：在左侧选择语文、数学或英语
    2. **选择模型**：在左侧选择批改使用的大模型
    3. **输入作业**：
       - **文本输入**：直接粘贴学生作业内容
       - **文件上传**：上传 .txt 或 .docx 格式的作业文件
    4. **开始批改**：点击"开始批改"按钮，等待AI完成批改
    5. **查看结果**：批改结果包含各维度评分、错误纠正、总体评语和改进建议
    6. **下载结果**：可下载JSON格式的批改结果

    ---

    ### 📊 学情分析功能

    1. **前提**：需先完成至少一次作业批改
    2. **选择数据**：勾选需要纳入分析的批改记录
    3. **生成报告**：点击"生成学情分析报告"按钮
    4. **查看报告**：报告包含整体水平、优势分析、薄弱环节、错误模式和教学建议

    ---

    ### 🔧 模型说明

    | 模型 | 说明 |
    |------|------|
    | DeepSeek-Chat | 通用对话模型，响应快，适合日常批改 |
    | DeepSeek-Reasoner | 推理增强模型，适合复杂数学题批改 |

    ---

    ### ⚠️ 注意事项

    - 批改结果仅供参考，建议教师结合实际情况进行复核
    - 请确保输入的作业内容完整清晰，以获得更准确的批改结果
    - 学情分析报告的准确性依赖于批改数据的数量和质量
    - API调用可能因网络原因偶尔失败，请重试即可
    """)
