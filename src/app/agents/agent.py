from typing import Callable, Awaitable
import os
import base64
import tempfile

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, ModelResponse, AgentMiddleware
from langchain.agents.middleware.types import ResponseT, ExtendedModelResponse
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.typing import ContextT
import fitz  # pymupdf
import pymupdf4llm

os.environ["OPENAI_API_KEY"] = "ark-47b8b390-6ca9-4623-892b-f7089bbbcd8c-1761d"
model = ChatOpenAI(model="doubao-seed-2-0-lite-260428", base_url="https://ark.cn-beijing.volces.com/api/v3")


def extract_pdf_content(pdf_bytes: bytes) -> dict:
    """
    提取PDF内容，返回 {"type": "text", "content": ...} 或 {"type": "images", "content": [...]}
    优先提取文本，文本为空时转为图片（兼容扫描件）
    """
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(pdf_bytes)
            tmp_path = tmp.name

        # 先尝试文本提取
        md_text = pymupdf4llm.to_markdown(tmp_path)
        if md_text.strip():
            return {"type": "text", "content": md_text}

        # 文本为空，转为图片（扫描件场景）
        doc = fitz.open(tmp_path)
        images = []
        for page in doc:
            pix = page.get_pixmap(dpi=200)
            img_bytes = pix.tobytes("png")
            img_b64 = base64.b64encode(img_bytes).decode("utf-8")
            images.append(img_b64)
        doc.close()
        return {"type": "images", "content": images}

    except Exception as e:
        print(f"[PDF解析错误] {e}")
        return {"type": "text", "content": ""}
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except PermissionError:
                pass


def extract_pdf_from_messages(messages) -> list[dict]:
    """只从最新一条HumanMessage的attachments中提取PDF内容"""
    results = []
    # 倒序查找最新的带附件的HumanMessage
    for msg in reversed(messages):
        if isinstance(msg, dict):
            role = msg.get("role", "")
            additional_kwargs = msg.get("additional_kwargs", {})
        else:
            role = getattr(msg, "type", "")
            additional_kwargs = getattr(msg, "additional_kwargs", {}) or {}

        if role not in ("human", "user"):
            continue

        attachments = additional_kwargs.get("attachments", [])
        if not attachments:
            continue

        for attachment in attachments:
            if attachment.get("mimeType") == "application/pdf" and "data" in attachment:
                pdf_bytes = base64.b64decode(attachment["data"])
                filename = attachment.get("metadata", {}).get("filename", "uploaded.pdf")
                result = extract_pdf_content(pdf_bytes)
                result["filename"] = filename
                results.append(result)
        # 只处理最新一条带附件的消息
        break

    return results
# 写一个读取本地文本文件的函数
def read_local_file(file_path: str) -> str:
    """读取本地磁盘文件内容。支持PDF文件和普通文本文件。

    Args:
        file_path: 本地文件的完整路径，例如 E:/documents/test.pdf 或 C:/Users/admin/file.txt
    """
    if not os.path.exists(file_path):
        return f"错误：文件不存在 - {file_path}"

    _, ext = os.path.splitext(file_path)
    ext = ext.lower()

    if ext == ".pdf":
        # PDF文件：优先提取文本，文本为空时转图片识别
        try:
            md_text = pymupdf4llm.to_markdown(file_path)
            if md_text.strip():
                return md_text
            # 扫描件：转为图片描述
            doc = fitz.open(file_path)
            page_count = len(doc)
            doc.close()
            return f"[该PDF为扫描件，共{page_count}页，无法直接提取文本]"
        except Exception as e:
            return f"PDF解析出错: {e}"
    else:
        # 普通文本文件
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, "r", encoding="gbk") as f:
                return f.read()


class PDFParserMiddleware(AgentMiddleware):
    """PDF解析中间件：拦截请求，提取PDF附件内容并注入到上下文中"""

    async def awrap_model_call(
            self,
            request: ModelRequest[ContextT],
            handler: Callable[[ModelRequest[ContextT]], Awaitable[ModelResponse[ResponseT]]],
    ) -> ModelResponse[ResponseT] | AIMessage | ExtendedModelResponse[ResponseT]:
        messages = request.messages
        pdf_results = extract_pdf_from_messages(messages)

        if not pdf_results:
            return await handler(request)

        text_results = [r for r in pdf_results if r["type"] == "text" and r["content"].strip()]
        image_results = [r for r in pdf_results if r["type"] == "images" and r["content"]]

        if text_results:
            # 文本型PDF：全文注入system_prompt
            pdf_text = "\n\n".join(
                f"=== 文件: {r['filename']} ===\n{r['content']}" for r in text_results
            )
            pdf_system_msg = SystemMessage(
                content=f"以下是用户上传的PDF文件内容，请基于此内容回答用户的问题：\n\n{pdf_text}"
            )
            request.messages = [pdf_system_msg] + list(messages)
            print(f"[PDF中间件] 文本型PDF，已注入内容到上下文")

        elif image_results:
            # 图片型PDF（扫描件）：将页面图片发给多模态模型识别
            content_parts = [{"type": "text", "text": "以下是用户上传的PDF扫描件页面图片，请识别并解析其中的全部内容："}]
            for r in image_results:
                for img_b64 in r["content"]:
                    content_parts.append({
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{img_b64}"}
                    })
            pdf_vision_msg = HumanMessage(content=content_parts)
            request.messages = list(messages) + [pdf_vision_msg]
            print(f"[PDF中间件] 扫描件PDF，已转为图片发送给多模态模型")

        return await handler(request)


agent = create_agent(
    model=model,
    tools=[read_local_file],
    middleware=[PDFParserMiddleware()],
    system_prompt="你是一个智能助手，可以解析PDF文件并回答相关问题。请用中文回复。",
)
