"""大模型API调用服务 - 支持 DeepSeek（云端）和 Ollama（本地）"""

from openai import OpenAI
from config import MODEL_PROVIDERS, DEFAULT_MODEL


class LLMService:
    """大模型调用服务，支持多 Provider 切换"""

    def __init__(self, model: str = DEFAULT_MODEL):
        self.model = model
        self.current_provider = None
        self.client = None
        self._init_client_for_model(model)

    def _init_client_for_model(self, model: str):
        """根据 model_id 推断 provider 并创建对应的 client"""
        # 遍历 MODEL_PROVIDERS 匹配 provider -> 尝试连接
        # 先尝试 ollama（默认优先本地），再尝试 deepseek
        if "qwen" in model.lower() or "llama" in model.lower() or ":" in model:
            provider = "ollama"
        else:
            provider = "deepseek"

        base_url, api_key = MODEL_PROVIDERS[provider]
        self.current_provider = provider
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def chat(self, prompt: str, max_tokens: int = 4096) -> str:
        """发送对话请求，返回模型回复文本"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0.3,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"API调用失败: {str(e)}"

    def switch_model(self, display_name: str, model_config: tuple = None):
        """
        切换模型
        model_config: (model_id, provider) 的元组
        """
        if model_config is None:
            return
        model_id, provider = model_config
        self.model = model_id

        # provider 变了才重建 client
        if provider != self.current_provider:
            base_url, api_key = MODEL_PROVIDERS[provider]
            self.current_provider = provider
            self.client = OpenAI(api_key=api_key, base_url=base_url)