#!/usr/bin/env python3
"""
简化版 Dramatiq Worker

基本的 worker 启动脚本
"""

import logging
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """启动worker的简化版本"""
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting Dramatiq worker...")
    
    try:
        # 导入任务模块
        import tasks
        
        # 启动worker进程
        from dramatiq.cli import main as dramatiq_main
        sys.argv = ["dramatiq", "tasks", "--watch", "."]
        dramatiq_main()
        
    except Exception as e:
        logger.error(f"Worker failed: {e}")
        raise

if __name__ == "__main__":
    main()