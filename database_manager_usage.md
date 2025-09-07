# DatabaseManager 使用指南

## 概述

新版 `DatabaseManager` 支持单例模式和异步处理，同时保持与现有代码的完全兼容性。

## 主要特性

1. **单例模式**: 确保整个应用中只有一个 `DatabaseManager` 实例
2. **异步支持**: 可选择启用异步模式处理大型仓库
3. **向后兼容**: 现有代码无需修改即可使用
4. **任务监控**: 异步模式下可监控任务进度

## 使用方式

### 1. 传统同步模式（默认）

```python
from data_pipeline import DatabaseManager

# 创建实例（自动使用单例）
db_manager = DatabaseManager()

# 或者使用工厂方法
db_manager = DatabaseManager.get_instance(async_mode=False)

# 同步处理仓库
documents = db_manager.prepare_database(
    repo_url_or_path="https://github.com/user/repo",
    type="github",
    access_token=None
)

print(f"Processed {len(documents)} documents")
```

### 2. 异步模式

```python
from data_pipeline import DatabaseManager

# 创建异步模式实例
db_manager = DatabaseManager.get_instance(async_mode=True)

# 启动异步处理
task_info = db_manager.prepare_database(
    repo_url_or_path="https://github.com/user/repo",
    type="github",
    access_token=None
)

print(f"Task started: {task_info['main_task_id']}")

# 检查任务状态
status = db_manager.get_task_status()
print(f"Task status: {status}")

# 等待完成并获取结果（可选）
try:
    documents = db_manager.wait_for_async_completion(timeout=3600)
    print(f"Async processing completed: {len(documents)} documents")
except TimeoutError:
    print("Task didn't complete within timeout")
```

### 3. 模式切换

```python
db_manager = DatabaseManager()

# 检查当前模式
print(f"Current mode: {'Async' if db_manager.is_async_mode() else 'Sync'}")

# 切换到异步模式
db_manager.set_async_mode(True)

# 切换回同步模式
db_manager.set_async_mode(False)
```

### 4. 任务监控

```python
# 异步模式下的任务监控
if db_manager.is_async_mode():
    # 启动任务
    task_info = db_manager.prepare_database("https://github.com/user/repo")
    
    # 定期检查状态
    import time
    while True:
        status = db_manager.get_task_status()
        print(f"Status: {status['status']}")
        
        if status['status'] in ['completed', 'failed']:
            break
            
        time.sleep(30)  # 等待30秒再检查
    
    # 加载完成的结果
    if status['status'] == 'completed':
        documents = db_manager.load_completed_database()
```

## 现有代码兼容性

### rag.py 中的使用

现有的 [rag.py](file://d:\MyCode\CodeNexus\rag.py) 代码无需修改：

```python
# 这段代码保持不变，会自动使用同步模式
def initialize_db_manager(self):
    self.db_manager = DatabaseManager()  # 自动单例
    self.transformed_docs = []
```

### API 中的使用

```python
# 在 API 端点中可以选择模式
@app.post("/process-repo-async")
async def process_repo_async(repo_url: str):
    db_manager = DatabaseManager.get_instance(async_mode=True)
    task_info = db_manager.prepare_database(repo_url)
    return {"task_id": task_info["main_task_id"]}

@app.get("/task-status/{task_id}")
async def get_task_status(task_id: str):
    db_manager = DatabaseManager.get_instance()
    return db_manager.get_task_status(task_id)
```

## 配置要求

### 异步模式依赖

确保已安装并配置：

1. **Redis**: 作为任务队列后端
2. **Dramatiq**: 任务队列框架

```bash
# 安装依赖
pip install dramatiq redis

# 启动 Redis
redis-server

# 启动 Dramatiq worker
dramatiq tasks
```

## 注意事项

1. **单例模式**: 所有 `DatabaseManager()` 调用都返回同一个实例
2. **线程安全**: 单例实现是线程安全的
3. **内存管理**: 重置实例使用 `DatabaseManager.reset_instance()`（主要用于测试）
4. **错误处理**: 异步模式失败时会抛出详细的错误信息
5. **超时设置**: 异步任务有默认超时时间，可根据仓库大小调整

## 最佳实践

1. **小型仓库**: 使用同步模式，响应快速
2. **大型仓库**: 使用异步模式，避免阻塞
3. **API 服务**: 提供两种端点，让用户选择
4. **监控**: 异步模式下定期检查任务状态
5. **错误恢复**: 实现任务失败时的重试机制