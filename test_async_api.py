#!/usr/bin/env python3
"""
异步 API 测试脚本

用于测试新添加的异步处理 API 端点
"""

import requests
import time
import json
import sys
from typing import Dict, Any

# API 基础 URL
BASE_URL = "http://localhost:8001"

def test_async_health():
    """测试异步系统健康检查"""
    print("🔍 测试异步系统健康检查...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/async/health")
        
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ 健康检查成功:")
            print(f"   状态: {health_data.get('status')}")
            print(f"   Redis连接: {health_data.get('redis_connection')}")
            print(f"   异步模式就绪: {health_data.get('async_mode_ready')}")
            print(f"   消息: {health_data.get('message')}")
            return True
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 健康检查异常: {e}")
        return False

def test_sync_processing():
    """测试同步处理"""
    print("\n🔍 测试同步仓库处理...")
    
    test_data = {
        "repo_url": "https://github.com/octocat/Hello-World",
        "repo_type": "github",
        "access_token": None,
        "excluded_dirs": ["node_modules", ".git"],
        "excluded_files": ["*.log", "*.tmp"]
    }
    
    try:
        print(f"📤 发送同步处理请求: {test_data['repo_url']}")
        response = requests.post(
            f"{BASE_URL}/api/v1/repository/process-sync",
            json=test_data,
            timeout=300  # 5分钟超时
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 同步处理成功:")
            print(f"   状态: {result.get('status')}")
            print(f"   文档数量: {result.get('document_count')}")
            print(f"   消息: {result.get('message')}")
            return True
        else:
            print(f"❌ 同步处理失败: {response.status_code}")
            print(f"   错误: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ 同步处理异常: {e}")
        return False

def test_async_processing():
    """测试异步处理"""
    print("\n🔍 测试异步仓库处理...")
    
    test_data = {
        "repo_url": "https://github.com/octocat/Hello-World",
        "repo_type": "github",
        "access_token": None,
        "excluded_dirs": ["node_modules", ".git"],
        "excluded_files": ["*.log", "*.tmp"]
    }
    
    try:
        # 1. 提交异步任务
        print(f"📤 提交异步处理任务: {test_data['repo_url']}")
        response = requests.post(
            f"{BASE_URL}/api/v1/repository/process-async",
            json=test_data
        )
        
        if response.status_code != 200:
            print(f"❌ 提交异步任务失败: {response.status_code}")
            print(f"   错误: {response.text}")
            return False
        
        task_result = response.json()
        task_id = task_result["task_ids"]["main_task_id"]
        print(f"✅ 异步任务已提交:")
        print(f"   任务ID: {task_id}")
        print(f"   状态检查URL: {task_result['check_status_url']}")
        
        # 2. 监控任务状态
        print(f"\n⏱️  监控任务状态...")
        max_wait_time = 300  # 5分钟
        check_interval = 10  # 10秒检查一次
        waited_time = 0
        
        while waited_time < max_wait_time:
            status_response = requests.get(f"{BASE_URL}/api/v1/task/status/{task_id}")
            
            if status_response.status_code == 200:
                status_data = status_response.json()
                status = status_data.get("status", "unknown")
                
                print(f"   [{waited_time}s] 任务状态: {status}")
                
                if status in ["completed", "success"]:
                    print(f"✅ 任务完成!")
                    if status_data.get("result"):
                        print(f"   结果: {status_data['result']}")
                    return True
                elif status in ["failed", "error"]:
                    print(f"❌ 任务失败: {status_data.get('error', '未知错误')}")
                    return False
                
            else:
                print(f"⚠️  状态检查失败: {status_response.status_code}")
            
            time.sleep(check_interval)
            waited_time += check_interval
        
        print(f"⏰ 任务超时 (等待了 {max_wait_time} 秒)")
        return False
        
    except Exception as e:
        print(f"❌ 异步处理异常: {e}")
        return False

def test_api_endpoints():
    """测试所有API端点"""
    print("🚀 开始测试异步处理 API")
    print("=" * 50)
    
    # 1. 健康检查
    health_ok = test_async_health()
    
    if not health_ok:
        print("\n⚠️  异步系统不健康，跳过其他测试")
        print("请确保:")
        print("   1. Redis 服务器正在运行")
        print("   2. Dramatiq worker 已启动")
        print("   3. FastAPI 应用已启动")
        return False
    
    # 2. 同步处理测试（快速）
    sync_ok = test_sync_processing()
    
    # 3. 异步处理测试
    if sync_ok:
        async_ok = test_async_processing()
    else:
        print("\n⚠️  同步处理失败，跳过异步测试")
        async_ok = False
    
    # 总结
    print("\n" + "=" * 50)
    print("📊 测试结果总结:")
    print(f"   健康检查: {'✅ 通过' if health_ok else '❌ 失败'}")
    print(f"   同步处理: {'✅ 通过' if sync_ok else '❌ 失败'}")
    print(f"   异步处理: {'✅ 通过' if async_ok else '❌ 失败'}")
    
    if health_ok and sync_ok and async_ok:
        print("\n🎉 所有测试通过！异步 API 工作正常")
        return True
    else:
        print("\n⚠️  部分测试失败，请检查系统配置")
        return False

def main():
    """主函数"""
    if len(sys.argv) > 1:
        test_type = sys.argv[1].lower()
        
        if test_type == "health":
            test_async_health()
        elif test_type == "sync":
            test_sync_processing()
        elif test_type == "async":
            test_async_processing()
        else:
            print("用法: python test_async_api.py [health|sync|async]")
            print("  health - 只测试健康检查")
            print("  sync   - 只测试同步处理")
            print("  async  - 只测试异步处理")
            print("  (无参数) - 运行所有测试")
    else:
        test_api_endpoints()

if __name__ == "__main__":
    main()