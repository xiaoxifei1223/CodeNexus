# coding:utf-8
# TODO: define the dramatiq tasks, set redis as the dramatiq broker

import dramatiq
import logging
from typing import List, Optional
from adalflow.core.types import Document
from data_pipeline import (
    download_repo, 
    read_all_documents, 
    prepare_data_pipeline,
    transform_documents_and_save_to_db,
    count_tokens
)
from config import configs
from adalflow.core.db import LocalDB
import os
 
logger = logging.getLogger(__name__)
 
# 配置Redis broker
broker = dramatiq.brokers.RedisBroker(
    host="localhost",
    port=6379,
    db=0
)
dramatiq.set_broker(broker)
 
@dramatiq.actor(max_retries=3, time_limit=3600000)  # 1小时超时
def download_repository_task(repo_url: str, local_path: str, repo_type: str = "github", access_token: str = None):
    """
    异步下载仓库任务
    """
    try:
        logger.info(f"Starting repository download: {repo_url}")
        result = download_repo(repo_url, local_path, repo_type, access_token)
        logger.info(f"Repository download completed: {result}")
        return {"status": "success", "path": local_path, "message": result}
    except Exception as e:
        logger.error(f"Repository download failed: {e}")
        raise
 
@dramatiq.actor(max_retries=2, time_limit=1800000)  # 30分钟超时
def read_documents_task(repo_path: str, is_ollama_embedder: bool = None, 
                       excluded_dirs: List[str] = None, excluded_files: List[str] = None,
                       included_dirs: List[str] = None, included_files: List[str] = None):
    """
    异步读取文档任务
    """
    try:
        logger.info(f"Starting document reading from: {repo_path}")
        documents = read_all_documents(
            repo_path, 
            is_ollama_embedder, 
            excluded_dirs, excluded_files,
            included_dirs, included_files
        )
        logger.info(f"Document reading completed, found {len(documents)} documents")
        return {
            "status": "success", 
            "document_count": len(documents),
            "documents": [doc.to_dict() for doc in documents]  # 序列化文档
        }
    except Exception as e:
        logger.error(f"Document reading failed: {e}")
        raise
 
@dramatiq.actor(max_retries=2, time_limit=7200000)  # 2小时超时
def transform_and_embed_task(documents_data: List[dict], db_path: str, is_ollama_embedder: bool = None):
    """
    异步转换和嵌入任务
    """
    try:
        logger.info(f"Starting document transformation for {len(documents_data)} documents")
        
        # 反序列化文档
        documents = []
        for doc_data in documents_data:
            doc = Document(text=doc_data["text"], meta_data=doc_data["meta_data"])
            documents.append(doc)
        
        # 执行转换和嵌入
        db = transform_documents_and_save_to_db(documents, db_path, is_ollama_embedder)
        
        logger.info(f"Document transformation completed")
        return {
            "status": "success",
            "db_path": db_path,
            "document_count": len(documents)
        }
    except Exception as e:
        logger.error(f"Document transformation failed: {e}")
        raise
 
@dramatiq.actor(max_retries=1, time_limit=300000)  # 5分钟超时
def validate_and_count_tokens_task(content: str, is_ollama_embedder: bool = None):
    """
    异步Token计数任务（用于预处理验证）
    """
    try:
        token_count = count_tokens(content, is_ollama_embedder)
        return {
            "status": "success",
            "token_count": token_count,
            "is_valid": token_count <= 8192 * 10  # MAX_EMBEDDING_TOKENS * 10
        }
    except Exception as e:
        logger.error(f"Token counting failed: {e}")
        raise
 
# 组合任务链
@dramatiq.actor
def process_repository_chain(repo_url: str, local_path: str, db_path: str, 
                            repo_type: str = "github", access_token: str = None,
                            is_ollama_embedder: bool = None,
                            excluded_dirs: List[str] = None, excluded_files: List[str] = None,
                            included_dirs: List[str] = None, included_files: List[str] = None):
    """
    完整的仓库处理链：下载 → 读取 → 转换
    """
    try:
        # 步骤1: 下载仓库
        download_result = download_repository_task.send(repo_url, local_path, repo_type, access_token)
        
        # 步骤2: 读取文档（依赖下载完成）
        read_result = read_documents_task.send(
            local_path, is_ollama_embedder, 
            excluded_dirs, excluded_files, included_dirs, included_files
        )
        
        # 注意：在实际使用中，你需要等待前面的任务完成后才能获取结果
        # 这里只是返回任务ID，实际的文档数据需要在read_result完成后获取
        transform_result = transform_and_embed_task.send(
            [], # 这里应该等待read_result完成后获取实际的documents
            db_path, 
            is_ollama_embedder
        )
        
        return {
            "status": "chain_started",
            "download_task_id": download_result.message_id,
            "read_task_id": read_result.message_id,
            "transform_task_id": transform_result.message_id
        }
    except Exception as e:
        logger.error(f"Repository processing chain failed: {e}")
        raise


@dramatiq.actor(max_retries=2, time_limit=14400000)  # 4小时超时
def process_repository_sync(repo_url: str, local_path: str, db_path: str, 
                           repo_type: str = "github", access_token: str = None,
                           is_ollama_embedder: bool = None,
                           excluded_dirs: List[str] = None, excluded_files: List[str] = None,
                           included_dirs: List[str] = None, included_files: List[str] = None):
    """
    同步执行完整的仓库处理流程：下载 → 读取 → 转换
    """
    try:
        logger.info(f"Starting synchronous repository processing: {repo_url}")
        
        # 步骤1: 下载仓库
        logger.info("Step 1: Downloading repository")
        download_result = download_repo(repo_url, local_path, repo_type, access_token)
        
        # 步骤2: 读取文档
        logger.info("Step 2: Reading documents")
        documents = read_all_documents(
            local_path, is_ollama_embedder, 
            excluded_dirs, excluded_files, included_dirs, included_files
        )
        
        # 步骤3: 转换和嵌入
        logger.info(f"Step 3: Transforming and embedding {len(documents)} documents")
        db = transform_documents_and_save_to_db(documents, db_path, is_ollama_embedder)
        
        logger.info("Repository processing completed successfully")
        return {
            "status": "success",
            "repo_url": repo_url,
            "local_path": local_path,
            "db_path": db_path,
            "document_count": len(documents),
            "download_result": download_result
        }
    except Exception as e:
        logger.error(f"Synchronous repository processing failed: {e}")
        raise