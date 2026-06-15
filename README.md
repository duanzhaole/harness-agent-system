# Harness Agent System

支持PDF文件处理和DeepSeek模型的智能Agent系统。

## 功能特性

- ✅ 支持PDF文件上传和内容提取
- ✅ 集成DeepSeek大语言模型
- ✅ 基于LangGraph的Agent框架
- ✅ RESTful API接口
- ✅ Web UI界面

## 快速开始

### 1. 安装依赖

```bash
uv sync
```

### 2. 配置环境变量

创建`.env`文件并配置DeepSeek API Key：

```bash
cp .env.example .env
```

编辑`.env`文件，填入你的API密钥：

```
DEEPSEEK_API_KEY=your_deepseek_api_key_here
```

### 3. 启动服务

```bash
python start_server.py
```

服务将在以下地址启动：
- 📍 服务地址: http://localhost:2026
- 📚 API文档: http://localhost:2026/docs
- 🎨 Web界面: http://localhost:2026/ui
- 💚 健康检查: http://localhost:2026/ok

## API使用示例

### 使用PDF Agent

```python
import requests

# 调用PDF Agent处理PDF文件
response = requests.post(
    "http://localhost:2026/pdf_agent/invoke",
    json={
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": "请读取文件 /path/to/your/file.pdf 并总结其内容"
                }
            ]
        }
    }
)

print(response.json())
```

### 使用原有的Chat Agent

```python
response = requests.post(
    "http://localhost:2026/chat_agent/invoke",
    json={
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": "北京的天气怎么样？"
                }
            ]
        }
    }
)
```

## 可用的Agent

1. **pdf_agent** - 支持PDF文件处理的智能助手
   - 读取PDF文件内容
   - 获取PDF元数据信息
   - 基于PDF内容回答问题
   
2. **chat_agent** - 通用聊天助手
   - 支持一般对话
   - 天气查询功能

## 项目结构

```
harness-agent-system/
├── src/app/
│   ├── agents/
│   │   ├── agent.py          # 通用chat agent
│   │   └── pdf_agent.py      # PDF处理agent
│   └── tools/
│       ├── pdf_tool.py        # PDF处理工具
│       └── __init__.py
├── start_server.py            # 服务启动脚本
├── graph.json                 # Agent配置文件
├── pyproject.toml            # 项目依赖
└── .env                      # 环境变量配置
```

## 依赖说明

- `langchain` - LangChain框架
- `langchain-deepseek` - DeepSeek模型集成
- `langgraph-cli` - LangGraph API服务
- `pypdf` - PDF文件处理
- `python-multipart` - 文件上传支持
- `langchain-community` - LangChain社区工具

## 开发说明

如需添加新的工具或Agent：

1. 在`src/app/tools/`中创建新的工具文件
2. 在`src/app/agents/`中创建新的Agent文件
3. 在`graph.json`中注册新的Agent
4. 重启服务即可使用
