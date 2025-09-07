# 异步 API 集成使用指南

## 📋 概述

已成功将异步处理功能集成到 FastAPI 应用中，提供了三个新的 API 端点来支持异步仓库处理。

## 🔧 新增的 API 端点

### 1. 异步处理仓库
```http
POST /api/v1/repository/process-async
```

**请求体：**
```json
{
  "repo_url": "https://github.com/user/repo",
  "repo_type": "github",
  "access_token": null,
  "excluded_dirs": ["node_modules", ".git"],
  "excluded_files": ["*.log", "*.tmp"],
  "included_dirs": null,
  "included_files": null
}
```

**响应：**
```json
{
  "status": "processing_started",
  "task_ids": {
    "main_task_id": "12345-67890-abcdef",
    "status": "started",
    "repo_url_or_path": "https://github.com/user/repo",
    "local_path": "/path/to/repo",
    "db_path": "/path/to/db"
  },
  "message": "仓库处理已启动。使用 /api/v1/task/status/12345-67890-abcdef 检查状态",
  "check_status_url": "/api/v1/task/status/12345-67890-abcdef"
}
```

### 2. 查询任务状态
```http
GET /api/v1/task/status/{task_id}
```

**响应：**
```json
{
  "status": "running",  // 可能的值: running, completed, failed, unknown
  "task_id": "12345-67890-abcdef",
  "message": "Task status check requires Redis connection",
  "error": null,
  "result": null
}
```

### 3. 同步处理仓库
```http
POST /api/v1/repository/process-sync
```

**请求体：** 与异步接口相同

**响应：**
```json
{
  "status": "completed",
  "message": "仓库处理完成",
  "document_count": 150,
  "repo_url": "https://github.com/user/repo"
}
```

### 4. 异步系统健康检查
```http
GET /api/v1/async/health
```

**响应：**
```json
{
  "status": "healthy",
  "message": "异步系统运行正常",
  "redis_connection": true,
  "worker_available": false,
  "async_mode_ready": true,
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

## 🚀 使用方式

### 方式1：异步处理（推荐用于大型仓库）

```python
import requests
import time

# 1. 提交异步任务
response = requests.post("http://localhost:8001/api/v1/repository/process-async", json={
    "repo_url": "https://github.com/user/large-repo",
    "repo_type": "github"
})

task_info = response.json()
task_id = task_info["task_ids"]["main_task_id"]

# 2. 轮询任务状态
while True:
    status_response = requests.get(f"http://localhost:8001/api/v1/task/status/{task_id}")
    status = status_response.json()["status"]
    
    if status == "completed":
        print("处理完成！")
        break
    elif status == "failed":
        print("处理失败！")
        break
    
    time.sleep(10)  # 等待10秒再检查
```

### 方式2：同步处理（适合小型仓库）

```python
import requests

response = requests.post("http://localhost:8001/api/v1/repository/process-sync", json={
    "repo_url": "https://github.com/user/small-repo",
    "repo_type": "github"
})

result = response.json()
print(f"处理完成：{result['document_count']} 个文档")
```

## 🔧 与您原始代码的对比

### ✅ 改进点：

1. **导入修复**：
   ```python
   # 原代码 (错误)
   from api.data_pipeline import DatabaseManager
   from api.tasks import broker
   
   # 新代码 (正确)
   from data_pipeline import DatabaseManager
   from tasks import broker
   ```

2. **参数名称修复**：
   ```python
   # 原代码
   db_manager.prepare_database_async(repo_url=repo_url, ...)
   
   # 新代码
   db_manager.prepare_database(repo_url_or_path=request.repo_url, ...)
   ```

3. **类型安全**：
   - 添加了完整的 Pydantic 模型
   - 正确的类型检查和转换
   - 异步/同步模式验证

4. **错误处理增强**：
   - 更详细的错误信息
   - 更好的异常处理
   - 状态码正确设置

5. **API 设计改进**：
   - 使用请求模型而不是多个参数
   - 标准化的响应格式
   - 添加了健康检查端点

## 🧪 测试

### 快速测试
```bash
# 测试健康检查
python test_async_api.py health

# 测试同步处理
python test_async_api.py sync

# 测试异步处理
python test_async_api.py async

# 运行所有测试
python test_async_api.py
```

### 手动测试
```bash
# 1. 健康检查
curl http://localhost:8001/api/v1/async/health

# 2. 提交异步任务
curl -X POST http://localhost:8001/api/v1/repository/process-async \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/octocat/Hello-World"}'

# 3. 检查任务状态
curl http://localhost:8001/api/v1/task/status/{task_id}
```

## ⚠️ 注意事项

1. **异步模式要求**：
   - Redis 服务器必须运行
   - Dramatiq worker 必须启动
   - 相关依赖已正确安装

2. **任务监控**：
   - 异步任务需要轮询状态
   - 建议设置合理的超时时间
   - 大型仓库处理可能需要较长时间

3. **错误处理**：
   - 检查健康状态确认系统可用性
   - 对于失败的任务检查错误信息
   - 适当的重试机制

## 📚 相关文件

- `api.py` - 新增的 API 端点
- `data_pipeline.py` - 增强的 DatabaseManager
- `tasks.py` - Dramatiq 任务定义
- `test_async_api.py` - API 测试脚本
- `worker.py` - Worker 启动脚本

现在您的 CodeNexus 项目已经完全支持异步处理，可以高效处理大型代码仓库！🎉