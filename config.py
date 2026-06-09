"""项目配置文件"""

# ========== DeepSeek API 配置（云端） ==========
DEEPSEEK_API_KEY = "sk-e3ba20791ffc481b973dfbe0620dbb0d"
DEEPSEEK_BASE_URL = "https://api.deepseek.com"

# ========== Ollama 本地模型配置 ==========
OLLAMA_BASE_URL = "http://localhost:11434/v1"
OLLAMA_API_KEY = "ollama"  # Ollama 不需要真实 key，但 SDK 要求非空

# ========== 模型定义 ==========
# 格式: {显示名: (model_id, provider)}
# provider: "deepseek" 或 "ollama"
AVAILABLE_MODELS = {
    "本地-Qwen2.5-7B": ("qwen2.5:7b", "ollama"),
    "云端-DeepSeek-Chat": ("deepseek-chat", "deepseek"),
    "云端-DeepSeek-Reasoner": ("deepseek-reasoner", "deepseek"),
}

# 模型元信息：provider -> (base_url, api_key)
MODEL_PROVIDERS = {
    "deepseek": (DEEPSEEK_BASE_URL, DEEPSEEK_API_KEY),
    "ollama": (OLLAMA_BASE_URL, OLLAMA_API_KEY),
}

# 默认模型
DEFAULT_MODEL = "qwen2.5:7b"

# 学科列表
SUBJECTS = ["语文", "数学", "英语"]

# 批改结果存储目录
HISTORY_DIR = "history"