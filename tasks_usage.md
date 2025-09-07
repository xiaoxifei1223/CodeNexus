# Tasks.py 使用说明

## 概述

`tasks.py` 文件定义了异步任务处理功能，使用 Dramatiq 作为任务队列，Redis 作为消息代理。这些任务用于处理代码仓库的下载、分析和嵌入向量生成。

## 修复的问题

1. **导入问题**: 修改了相对导入为绝对导入
2. **依赖问题**: 添加了 `dramatiq` 和 `redis` 到 requirements.txt
3. **任务链问题**: 添加了同步处理任务和改进了异步任务链

## 依赖安装

在虚拟环境中安装新依赖：

```bash
pip install dramatiq redis
```

## Redis 配置

确保 Redis 服务器正在运行（默认配置：localhost:6379）

```bash
# 安装 Redis (Windows)
# 使用 Chocolatey
choco install redis-64

# 或者使用 Docker
docker run -d -p 6379:6379 redis:alpine
```

## 可用任务

### 1. 下载仓库任务
```python
download_repository_task.send(repo_url, local_path, repo_type, access_token)
```

### 2. 读取文档任务
```python
read_documents_task.send(repo_path, is_ollama_embedder, excluded_dirs, excluded_files, included_dirs, included_files)
```

### 3. 转换和嵌入任务
```python
transform_and_embed_task.send(documents_data, db_path, is_ollama_embedder)
```

### 4. Token 计数任务
```python
validate_and_count_tokens_task.send(content, is_ollama_embedder)
```

### 5. 异步任务链
```python
process_repository_chain.send(repo_url, local_path, db_path, ...)
```

### 6. 同步处理任务（推荐）
```python
process_repository_sync.send(repo_url, local_path, db_path, ...)
```

## 启动 Dramatiq Worker

我们提供了多个 Worker 启动脚本：

### 1. 完整版 Worker (推荐)
```bash
python worker.py
```
特性：
- 自动检查 Redis 连接
- 依赖检查
- 优雅关闭
- 详细日志
- 多进程/线程配置

### 2. 简化版 Worker
```bash
python worker_simple.py
```
特性：
- 简单直接
- 适合快速测试

### 3. 开发环境一键启动
```bash
python start_dev.py
```
特性：
- 自动启动 Redis（如果未运行）
- 自动启动 Worker
- 统一管理和关闭

### 4. 任务监控
```bash
# 持续监控
python monitor_tasks.py

# 查看一次状态
python monitor_tasks.py once

# 提交测试任务
python monitor_tasks.py test
```

## 使用示例

```python
from tasks import process_repository_sync, download_repository_task

# 异步处理整个仓库（推荐）
result = process_repository_sync.send(
    repo_url="https://github.com/user/repo",
    local_path="./repos/repo_name",
    db_path="./db/repo_db",
    repo_type="github",
    access_token=None
)

# 或者分步执行
download_task = download_repository_task.send(
    "https://github.com/user/repo",
    "./repos/repo_name",
    "github"
)
```

## 注意事项

1. 确保 Redis 服务器运行正常
2. 长时间任务建议使用同步版本 `process_repository_sync`
3. 任务链版本需要手动协调任务依赖关系
4. 所有任务都有重试机制和超时限制
5. 日志记录已配置，可以监控任务执行状态

## 故障排除

如果遇到问题：

1. 检查 Redis 连接
2. 查看 Dramatiq worker 日志
3. 确认所有依赖已正确安装
4. 检查文件路径权限