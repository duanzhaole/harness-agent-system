"""PDF处理工具"""
import os
from typing import Optional
from pathlib import Path
from langchain_core.tools import tool
from pypdf import PdfReader


@tool
def read_pdf(file_path: str) -> str:
    """读取PDF文件内容并返回文本。
    
    Args:
        file_path: PDF文件的路径
        
    Returns:
        PDF文件的文本内容
    """
    try:
        if not os.path.exists(file_path):
            return f"错误：文件不存在 - {file_path}"
        
        reader = PdfReader(file_path)
        text_content = []
        
        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            if text.strip():
                text_content.append(f"--- 第 {page_num} 页 ---\n{text}")
        
        if not text_content:
            return "PDF文件中没有可提取的文本内容"
        
        return "\n\n".join(text_content)
    
    except Exception as e:
        return f"读取PDF文件时出错: {str(e)}"


@tool
def get_pdf_info(file_path: str) -> str:
    """获取PDF文件的元数据信息。
    
    Args:
        file_path: PDF文件的路径
        
    Returns:
        PDF文件的元数据信息
    """
    try:
        if not os.path.exists(file_path):
            return f"错误：文件不存在 - {file_path}"
        
        reader = PdfReader(file_path)
        metadata = reader.metadata
        
        info = [
            f"文件路径: {file_path}",
            f"页数: {len(reader.pages)}",
        ]
        
        if metadata:
            if metadata.title:
                info.append(f"标题: {metadata.title}")
            if metadata.author:
                info.append(f"作者: {metadata.author}")
            if metadata.subject:
                info.append(f"主题: {metadata.subject}")
            if metadata.creator:
                info.append(f"创建者: {metadata.creator}")
            if metadata.producer:
                info.append(f"生成器: {metadata.producer}")
        
        return "\n".join(info)
    
    except Exception as e:
        return f"获取PDF信息时出错: {str(e)}"
