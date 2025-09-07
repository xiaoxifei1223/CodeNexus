#!/usr/bin/env python3
"""
Dramatiq Worker 进程

用于启动 Dramatiq worker 进程来处理异步任务
"""

import logging
import sys
import os
import signal
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def setup_logging():
    """配置日志格式"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('worker.log')
        ]
    )

def check_dependencies():
    """检查必要的依赖和服务"""
    try:
        import redis
        import dramatiq
        
        # 检查Redis连接
        from tasks import broker
        try:
            # 测试Redis连接
            broker.connection.ping()
            logging.info("✓ Redis connection successful")
        except Exception as e:
            logging.error(f"✗ Redis connection failed: {e}")
            logging.error("Please ensure Redis server is running on localhost:6379")
            return False
            
        logging.info("✓ All dependencies available")
        return True
        
    except ImportError as e:
        logging.error(f"✗ Missing dependency: {e}")
        logging.error("Please install required packages: pip install dramatiq redis")
        return False

def handle_shutdown(signum, frame):
    """处理优雅关闭信号"""
    logging.info(f"Received signal {signum}, shutting down worker...")
    sys.exit(0)

def main():
    """主函数"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 50)
    logger.info("Starting Dramatiq Worker for CodeNexus")
    logger.info("=" * 50)
    
    # 检查依赖
    if not check_dependencies():
        logger.error("Dependency check failed. Exiting...")
        sys.exit(1)
    
    # 设置信号处理器
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)
    
    try:
        # 导入任务模块以确保所有actors被注册
        import tasks
        logger.info("✓ Task module loaded successfully")
        
        # 显示可用的actors
        actors = [
            "download_repository_task",
            "read_documents_task", 
            "transform_and_embed_task",
            "validate_and_count_tokens_task",
            "process_repository_chain",
            "process_repository_sync"
        ]
        logger.info(f"Available actors: {', '.join(actors)}")
        
        # 启动worker进程
        logger.info("Starting Dramatiq worker...")
        logger.info("Press Ctrl+C to stop the worker")
        
        from dramatiq.cli import main as dramatiq_main
        
        # 配置worker参数
        sys.argv = [
            "dramatiq",
            "tasks",  # 模块名
            "--processes", "2",  # 使用2个进程
            "--threads", "4",    # 每个进程4个线程
            "--watch", ".",      # 监控文件变化（开发模式）
            "--verbose"          # 详细输出
        ]
        
        dramatiq_main()
        
    except KeyboardInterrupt:
        logger.info("Worker stopped by user")
    except Exception as e:
        logger.error(f"Worker failed with error: {e}")
        raise
    finally:
        logger.info("Worker shutdown complete")

if __name__ == "__main__":
    main()