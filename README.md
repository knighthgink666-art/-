# 教师作业批改助手

基于 AI 大模型的智能作业批改系统，支持本地部署，无需联网。

## 核心功能

- 📝 **作业批改**：支持语文、数学、英语三大科目
- 📊 **学情分析**：基于批改历史生成分析报告
- 🖥️ **本地优先**：基于 Ollama + Qwen2.5:7b，完全离线可用
- ☁️ **云端备选**：支持切换到 DeepSeek API

## 快速开始

### 环境要求

- Python 3.10+
- 16GB+ 内存
- 6GB+ 显存（RTX 4050 同级）
- Ollama 0.30+

### 安装运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 安装 Ollama（Windows）
winget install Ollama.Ollama

# 3. 拉取本地模型（首次需要，约4.7GB）
ollama pull qwen2.5:7b

# 4. 启动应用
streamlit run app.py --server.port 8501

# 5. 浏览器访问 http://localhost:8501
```

## 项目结构

```
ai_teacher_app/
├── app.py                 # Streamlit 主界面
├── config.py              # 全局配置
├── prompts/               # 提示词模板库
│   ├── chinese.py        # 语文批改模板
│   ├── math.py           # 数学批改模板
│   ├── english.py        # 英语批改模板
│   └── analysis.py       # 学情分析模板
├── services/              # 业务服务层
│   ├── llm_service.py    # LLM API 封装
│   └── grading_service.py # 批改工作流
└── utils/                 # 工具层
    └── formatter.py       # 结果格式化
```

## 技术栈

| 组件 | 技术 |
|------|------|
| 前端 | Streamlit |
| 本地模型 | Ollama + Qwen2.5:7b |
| 云端模型 | DeepSeek API |
| 语言 | Python 3.10+ |

## 使用说明

1. **选择学科**：语文 / 数学 / 英语
2. **选择模型**：本地 Qwen2.5-7B（默认）或云端 DeepSeek
3. **输入作业**：文本输入或上传文件（.txt / .docx）
4. **开始批改**：查看评分、评语、改进建议
5. **学情分析**：基于历史批改数据生成分析报告

## 许可证

MIT License
