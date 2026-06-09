"""提示词模板包"""
from .chinese import CHINESE_PROMPT
from .math import MATH_PROMPT
from .english import ENGLISH_PROMPT
from .analysis import ANALYSIS_PROMPT

# 学科 -> 提示词模板映射
PROMPT_MAP = {
    "语文": CHINESE_PROMPT,
    "数学": MATH_PROMPT,
    "英语": ENGLISH_PROMPT,
}
