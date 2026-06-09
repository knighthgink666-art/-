"""批改工作流服务 - 编排学科选择、提示词填充、结果解析"""

import json
from prompts import PROMPT_MAP, ANALYSIS_PROMPT
from services.llm_service import LLMService
from utils.formatter import format_grading_result, format_analysis_result


class GradingService:
    """作业批改工作流服务"""

    def __init__(self, model: str = "qwen2.5:7b"):
        self.llm = LLMService(model)

    def grade(self, subject: str, homework_content: str) -> dict:
        """
        执行批改工作流：
        1. 根据学科选择提示词模板
        2. 填充作业内容
        3. 调用大模型获取批改结果
        4. 解析并返回结构化结果
        """
        # 步骤1: 获取对应学科的提示词模板
        if subject not in PROMPT_MAP:
            return {"error": f"不支持的学科: {subject}"}

        prompt_template = PROMPT_MAP[subject]

        # 步骤2: 填充作业内容到模板
        prompt = prompt_template.replace("{homework_content}", homework_content)

        # 步骤3: 调用大模型
        raw_result = self.llm.chat(prompt)

        # 步骤4: 解析JSON结果
        parsed = self._parse_json(raw_result)
        if "error" in parsed:
            parsed["raw_result"] = raw_result  # 解析失败时保留原始结果

        return parsed

    def analyze(self, grading_results: list[dict]) -> dict:
        """
        生成学情分析报告：
        接收多份批改结果，调用学情分析模板
        """
        # 将批改结果序列化为文本
        grading_data = json.dumps(grading_results, ensure_ascii=False, indent=2)
        prompt = ANALYSIS_PROMPT.replace("{grading_data}", grading_data)

        raw_result = self.llm.chat(prompt, max_tokens=4096)
        parsed = self._parse_json(raw_result)
        if "error" in parsed:
            parsed["raw_result"] = raw_result

        return parsed

    def switch_model(self, display_name: str, model_config: tuple = None):
        """切换大模型，传递完整的 model_config"""
        self.llm.switch_model(display_name, model_config)

    @staticmethod
    def _parse_json(text: str) -> dict:
        """从模型回复中提取JSON"""
        # 尝试提取 ```json ... ``` 代码块
        if "```json" in text:
            start = text.index("```json") + 7
            end = text.index("```", start)
            text = text[start:end].strip()
        elif "```" in text:
            start = text.index("```") + 3
            end = text.index("```", start)
            text = text[start:end].strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"error": "JSON解析失败", "raw_text": text}
