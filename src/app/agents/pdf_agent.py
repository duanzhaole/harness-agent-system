"""使用DeepSeek模型和PDF处理功能的Agent"""
import os
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from app.tools import read_pdf, get_pdf_info


# 从环境变量读取DeepSeek API Key
# 请在.env文件中设置: DEEPSEEK_API_KEY=your_api_key
deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")

# 初始化DeepSeek模型
model = ChatDeepSeek(
    model="deepseek-chat",
    api_key=deepseek_api_key,
    temperature=0.7,
)


def get_weather(city: str) -> str:
    """获取指定城市的天气信息。"""
    return f"{city}总是阳光明媚！"


# 创建带有PDF处理功能的Agent
pdf_agent = create_agent(
    model=model,
    tools=[read_pdf, get_pdf_info, get_weather],
    system_prompt="""你是一个智能助手，具备以下能力：
1. 读取和分析PDF文件内容
2. 获取PDF文件的元数据信息
3. 查询天气信息
4. 回答各种问题

当用户上传PDF文件或提供PDF文件路径时，你可以使用read_pdf工具来读取文件内容，
然后基于内容回答用户的问题。你也可以使用get_pdf_info工具来获取PDF的基本信息。

请用中文回复用户。""",
)


# 使用示例：
# pdf_agent.invoke({
#     "messages": [
#         {"role": "user", "content": "请读取文件 /path/to/file.pdf 并总结其内容"}
#     ]
# })
