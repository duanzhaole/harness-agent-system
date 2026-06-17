from langchain_pymupdf4llm import PyMuPDF4LLMLoader

from app.core.llms import image_llm_model

file_path = "旅行日记.pdf"
# loader = PyMuPDF4LLMLoader(file_path)
# doc = loader.load()
# print(doc[0].page_content)

from langchain_community.document_loaders.parsers import LLMImageBlobParser
from langchain_openai import ChatOpenAI

loader = PyMuPDF4LLMLoader(
    "旅行日记.pdf",
    mode="page", #所有的pdf 合成一个文件
    extract_images=True,
    images_parser=LLMImageBlobParser(
        model=image_llm_model
    ),
)
docs = loader.load()

print(docs[0].page_content)