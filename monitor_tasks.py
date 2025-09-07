#!/usr/bin/env python3
"""
任务监控脚本

用于监控 Dramatiq 任务的执行状态
"""

import sys
import time
import logging
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def setup_logging():
    """配置日志"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(message)s'
    )
    return logging.getLogger(__name__)

def get_redis_info():
    """获取Redis信息"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        
        info = r.info()
        queue_info = {}
        
        # 获取队列长度
        for queue_name in ['default', 'high', 'low']:
            queue_length = r.llen(f"dramatiq:queue:{queue_name}")
            if queue_length > 0:
                queue_info[queue_name] = queue_length
        
        return {
            'connected_clients': info.get('connected_clients', 0),
            'used_memory_human': info.get('used_memory_human', '0B'),
            'total_commands_processed': info.get('total_commands_processed', 0),
            'queue_info': queue_info
        }
    except Exception as e:
        return {'error': str(e)}

def display_status():
    """显示系统状态"""
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 60)
    logger.info("📊 CodeNexus Task Monitor")
    logger.info("=" * 60)
    
    # Redis状态
    redis_info = get_redis_info()
    if 'error' in redis_info:
        logger.error(f"❌ Redis Error: {redis_info['error']}")
    else:
        logger.info("🔗 Redis Status:")
        logger.info(f"   Connected Clients: {redis_info['connected_clients']}")
        logger.info(f"   Memory Used: {redis_info['used_memory_human']}")
        logger.info(f"   Commands Processed: {redis_info['total_commands_processed']}")
        
        if redis_info['queue_info']:
            logger.info("📋 Queue Status:")
            for queue, length in redis_info['queue_info'].items():
                logger.info(f"   {queue}: {length} pending tasks")
        else:
            logger.info("📋 All queues empty")
    
    # 可用任务类型
    logger.info("🎯 Available Task Types:")
    tasks = [
        "download_repository_task - 下载Git仓库",
        "read_documents_task - 读取文档内容", 
        "transform_and_embed_task - 文档转换和嵌入",
        "validate_and_count_tokens_task - Token计数验证",
        "process_repository_sync - 同步处理仓库（推荐）",
        "process_repository_chain - 异步任务链"
    ]
    
    for task in tasks:
        logger.info(f"   • {task}")

def monitor_loop():
    """监控循环"""
    logger = logging.getLogger(__name__)
    
    try:
        while True:
            display_status()
            logger.info("=" * 60)
            logger.info("🔄 Refreshing in 30 seconds... (Ctrl+C to exit)")
            time.sleep(30)
    except KeyboardInterrupt:
        logger.info("👋 Monitor stopped")

def test_task():
    """测试任务提交"""
    logger = logging.getLogger(__name__)
    
    try:
        from tasks import validate_and_count_tokens_task
        
        logger.info("🧪 Testing task submission...")
        result = validate_and_count_tokens_task.send("Hello, this is a test message!")
        logger.info(f"✅ Test task submitted with ID: {result.message_id}")
        
    except Exception as e:
        logger.error(f"❌ Failed to submit test task: {e}")

def main():
    """主函数"""
    logger = setup_logging()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "test":
            test_task()
        elif sys.argv[1] == "once":
            display_status()
        else:
            logger.info("Usage: python monitor_tasks.py [test|once]")
            logger.info("  test - Submit a test task")
            logger.info("  once - Show status once and exit")
            logger.info("  (no args) - Continuous monitoring")
    else:
        monitor_loop()

if __name__ == "__main__":
    main()