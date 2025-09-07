#!/usr/bin/env python3
"""
开发环境启动脚本

用于快速启动 Redis 和 Dramatiq Worker
"""

import subprocess
import sys
import time
import logging
import os
import signal
from pathlib import Path

def setup_logging():
    """配置日志"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)

def check_redis():
    """检查Redis是否运行"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        return True
    except:
        return False

def start_redis():
    """启动Redis服务器（如果未运行）"""
    logger = logging.getLogger(__name__)
    
    if check_redis():
        logger.info("✓ Redis is already running")
        return None
    
    logger.info("Starting Redis server...")
    try:
        # 尝试启动Redis
        redis_process = subprocess.Popen(
            ["redis-server", "--port", "6379"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # 等待Redis启动
        time.sleep(2)
        
        if check_redis():
            logger.info("✓ Redis started successfully")
            return redis_process
        else:
            logger.error("✗ Failed to start Redis")
            return None
            
    except FileNotFoundError:
        logger.error("✗ Redis not found. Please install Redis first.")
        logger.error("   Windows: choco install redis-64")
        logger.error("   macOS: brew install redis")
        logger.error("   Ubuntu: sudo apt install redis-server")
        return None

def start_worker():
    """启动Dramatiq Worker"""
    logger = logging.getLogger(__name__)
    logger.info("Starting Dramatiq worker...")
    
    # 添加项目路径
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))
    
    try:
        worker_process = subprocess.Popen([
            sys.executable, "-m", "dramatiq", "tasks",
            "--processes", "1",
            "--threads", "2", 
            "--watch", "."
        ])
        
        logger.info("✓ Worker started successfully")
        return worker_process
        
    except Exception as e:
        logger.error(f"✗ Failed to start worker: {e}")
        return None

def main():
    """主函数"""
    logger = setup_logging()
    
    logger.info("=" * 50)
    logger.info("CodeNexus Development Environment")
    logger.info("=" * 50)
    
    redis_process = None
    worker_process = None
    
    try:
        # 启动Redis
        redis_process = start_redis()
        
        if not check_redis():
            logger.error("Cannot start without Redis. Exiting...")
            sys.exit(1)
        
        # 启动Worker
        worker_process = start_worker()
        
        if not worker_process:
            logger.error("Cannot start worker. Exiting...")
            sys.exit(1)
        
        logger.info("=" * 50)
        logger.info("🚀 Development environment is ready!")
        logger.info("   Redis: Running on localhost:6379")
        logger.info("   Worker: Processing tasks")
        logger.info("   Press Ctrl+C to stop all services")
        logger.info("=" * 50)
        
        # 等待用户中断
        try:
            while True:
                time.sleep(1)
                
                # 检查进程是否还在运行
                if worker_process and worker_process.poll() is not None:
                    logger.error("Worker process died unexpectedly")
                    break
                    
        except KeyboardInterrupt:
            logger.info("Shutting down...")
    
    finally:
        # 清理进程
        if worker_process:
            logger.info("Stopping worker...")
            worker_process.terminate()
            try:
                worker_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                worker_process.kill()
        
        if redis_process:
            logger.info("Stopping Redis...")
            redis_process.terminate()
            try:
                redis_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                redis_process.kill()
        
        logger.info("✓ All services stopped")

if __name__ == "__main__":
    main()