"""结果格式化工具 - 将JSON批改结果转换为Markdown展示"""

import streamlit as st


def format_grading_result(result: dict, subject: str) -> None:
    """将批改结果格式化展示在Streamlit页面上"""
    if "error" in result and "raw_result" in result:
        st.error("批改结果解析异常，显示原始结果：")
        st.text(result["raw_result"])
        return

    # 总分展示
    total = result.get("总分", "N/A")
    st.markdown(f"### 总分：{total} / 100")

    # 各维度得分
    dimensions = result.get("各维度得分", {})
    if dimensions:
        st.markdown("#### 各维度评分")
        cols = st.columns(len(dimensions))
        for i, (dim, info) in enumerate(dimensions.items()):
            with cols[i]:
                score = info.get("得分", 0)
                st.metric(dim, f"{score}分")
                st.caption(info.get("评语", ""))

    # 学科特有内容
    _render_subject_details(result, subject)

    # 总体评语与改进建议
    if result.get("总体评语"):
        st.markdown("#### 总体评语")
        st.info(result["总体评语"])

    if result.get("改进建议"):
        st.markdown("#### 改进建议")
        st.warning(result["改进建议"])


def _render_subject_details(result: dict, subject: str):
    """根据学科渲染特有内容"""
    if subject == "语文":
        errors = result.get("错别字与语病", [])
        if errors:
            st.markdown("#### 错别字与语病")
            for e in errors:
                st.markdown(f"- **原文**：{e.get('原文', '')} → **修改**：{e.get('修改建议', '')}（{e.get('原因', '')}）")

    elif subject == "数学":
        problems = result.get("逐题批改", [])
        if problems:
            st.markdown("#### 逐题批改")
            for p in problems:
                status = "✅" if p.get("判定") == "正确" else "❌"
                st.markdown(f"{status} **第{p.get('题号', '?')}题** - {p.get('判定', '')}")
                if p.get("判定") != "正确":
                    st.markdown(f"  - 学生答案：{p.get('学生答案', '')}")
                    st.markdown(f"  - 正确答案：{p.get('正确答案', '')}")
                    if p.get("错误原因"):
                        st.markdown(f"  - 错误原因：{p['错误原因']}")
                    if p.get("正确解法"):
                        with st.expander("查看正确解法"):
                            st.markdown(p["正确解法"])

    elif subject == "英语":
        errors = result.get("错误纠正", [])
        if errors:
            st.markdown("#### 错误纠正")
            for e in errors:
                st.markdown(f"- **原文**：{e.get('原文', '')} → **修改**：{e.get('修改建议', '')}")
                st.caption(f"类型：{e.get('错误类型', '')} | 原因：{e.get('原因', '')}")


def format_analysis_result(result: dict) -> None:
    """将学情分析结果格式化展示"""
    if "error" in result and "raw_result" in result:
        st.error("分析结果解析异常，显示原始结果：")
        st.text(result["raw_result"])
        return

    # 整体水平
    level = result.get("学生整体水平", {})
    if level:
        st.markdown("### 学生整体水平")
        col1, col2, col3 = st.columns(3)
        col1.metric("等级", level.get("等级", "N/A"))
        col2.metric("平均分", level.get("平均分", "N/A"))
        col3.metric("趋势", level.get("分数趋势", "N/A"))

    # 优势分析
    strengths = result.get("优势分析", [])
    if strengths:
        st.markdown("### 优势分析")
        for s in strengths:
            st.markdown(f"- {s}")

    # 薄弱环节
    weaknesses = result.get("薄弱环节", [])
    if weaknesses:
        st.markdown("### 薄弱环节")
        for w in weaknesses:
            severity = w.get("严重程度", "中")
            icon = "🔴" if severity == "高" else "🟡" if severity == "中" else "🟢"
            st.markdown(f"{icon} **{w.get('领域', '')}**：{w.get('具体问题', '')}")

    # 错误模式
    patterns = result.get("错误模式分析", [])
    if patterns:
        st.markdown("### 错误模式分析")
        for p in patterns:
            st.markdown(f"- **{p.get('错误类型', '')}**（出现频率：{p.get('出现频率', '')}）")
            if p.get("典型示例"):
                st.caption(f"示例：{p['典型示例']}")

    # 教学建议
    suggestions = result.get("教学建议", [])
    if suggestions:
        st.markdown("### 教学建议")
        for s in suggestions:
            priority = s.get("优先级", "中")
            icon = "🔥" if priority == "高" else "📌" if priority == "中" else "💡"
            st.markdown(f"{icon} **{s.get('建议', '')}**（优先级：{priority}）")
            if s.get("实施方式"):
                st.caption(f"实施方式：{s['实施方式']}")

    # 总结
    if result.get("总结"):
        st.markdown("### 总结")
        st.info(result["总结"])
