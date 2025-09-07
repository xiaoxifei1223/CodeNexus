# 🚀 DeepWiki API

This is the backend API for DeepWiki, providing smart code analysis and AI-powered documentation generation.

## 📚 快速导航

- [✨ 特性介绍](#-features)
- [🔧 快速设置](#-quick-setup)
- [🚀 异步处理架构](#-resilience) - **新增功能**
- [📊 API 端点](#-api-endpoints)
- [💾 存储说明](#-storage)

## ✨ Features

- **Streaming AI Responses**: Real-time responses using Google's Generative AI (Gemini)
- **Smart Code Analysis**: Automatically analyzes GitHub repositories
- **RAG Implementation**: Retrieval Augmented Generation for context-aware responses
- **Local Storage**: All data stored locally - no cloud dependencies
- **Conversation History**: Maintains context across multiple questions
- **🚀 Asynchronous Processing**: High-performance async repository processing with Dramatiq + Redis
- **📊 Task Monitoring**: Real-time task status tracking and health monitoring
- **🔄 Scalable Workers**: Multi-process worker support with automatic load balancing
- **🛡️ Resilient Architecture**: Fault-tolerant task retry mechanisms and graceful shutdown

## 🔧 Quick Setup

### Step 1: Install Dependencies

```bash
# From the project root
pip install -r api/requirements.txt
```

### Step 2: Set Up Environment Variables

Create a `.env` file in the project root:

```
# Required API Keys
GOOGLE_API_KEY=your_google_api_key        # Required for Google Gemini models
OPENAI_API_KEY=your_openai_api_key        # Required for embeddings and OpenAI models

# Optional API Keys
OPENROUTER_API_KEY=your_openrouter_api_key  # Required only if using OpenRouter models

# AWS Bedrock Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key_id      # Required for AWS Bedrock models
AWS_SECRET_ACCESS_KEY=your_aws_secret_key     # Required for AWS Bedrock models
AWS_REGION=us-east-1                          # Optional, defaults to us-east-1
AWS_ROLE_ARN=your_aws_role_arn                # Optional, for role-based authentication

# OpenAI API Configuration
OPENAI_BASE_URL=https://custom-api-endpoint.com/v1  # Optional, for custom OpenAI API endpoints

# Ollama host
OLLAMA_HOST=https://your_ollama_host"  # Optional: Add Ollama host if not local. default: http://localhost:11434

# Server Configuration
PORT=8001  # Optional, defaults to 8001

# Async Processing Configuration (Optional)
REDIS_HOST=localhost        # Redis server host for async tasks
REDIS_PORT=6379            # Redis server port
REDIS_DB=0                 # Redis database number
WORKER_PROCESSES=2         # Number of worker processes
WORKER_THREADS=4           # Number of threads per worker
```

If you're not using Ollama mode, you need to configure an OpenAI API key for embeddings. Other API keys are only required when configuring and using models from the corresponding providers.

> 💡 **Where to get these keys:**
> - Get a Google API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
> - Get an OpenAI API key from [OpenAI Platform](https://platform.openai.com/api-keys)
> - Get an OpenRouter API key from [OpenRouter](https://openrouter.ai/keys)
> - Get AWS credentials from [AWS IAM Console](https://console.aws.amazon.com/iam/)

#### Advanced Environment Configuration

##### Provider-Based Model Selection
DeepWiki supports multiple LLM providers. The environment variables above are required depending on which providers you want to use:

- **Google Gemini**: Requires `GOOGLE_API_KEY`
- **OpenAI**: Requires `OPENAI_API_KEY`
- **OpenRouter**: Requires `OPENROUTER_API_KEY`
- **AWS Bedrock**: Requires `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
- **Ollama**: No API key required (runs locally)

##### Custom OpenAI API Endpoints
The `OPENAI_BASE_URL` variable allows you to specify a custom endpoint for the OpenAI API. This is useful for:

- Enterprise users with private API channels
- Organizations using self-hosted or custom-deployed LLM services
- Integration with third-party OpenAI API-compatible services

**Example:** you can use the endpoint which support the OpenAI protocol provided by any organization
```
OPENAI_BASE_URL=https://custom-openai-endpoint.com/v1
```

##### Configuration Files
DeepWiki now uses JSON configuration files to manage various system components instead of hardcoded values:

1. **`generator.json`**: Configuration for text generation models
   - Located in `api/config/` by default
   - Defines available model providers (Google, OpenAI, OpenRouter, AWS Bedrock, Ollama)
   - Specifies default and available models for each provider
   - Contains model-specific parameters like temperature and top_p

2. **`embedder.json`**: Configuration for embedding models and text processing
   - Located in `api/config/` by default
   - Defines embedding models for vector storage
   - Contains retriever configuration for RAG
   - Specifies text splitter settings for document chunking

3. **`repo.json`**: Configuration for repository handling
   - Located in `api/config/` by default
   - Contains file filters to exclude certain files and directories
   - Defines repository size limits and processing rules

You can customize the configuration directory location using the environment variable:

```
DEEPWIKI_CONFIG_DIR=/path/to/custom/config/dir  # Optional, for custom config file location
```

This allows you to maintain different configurations for various environments or deployment scenarios without modifying the code.

### Step 3: Start the API Server

#### 选项 1: 标准启动 (仅同步模式)
```bash
# From the project root
python -m api.main
```

#### 选项 2: 异步模式完整启动 (推荐)
```bash
# 一键启动 Redis + Worker + API
python start_dev.py

# 或分步启动：
# 1. 启动 Redis
redis-server --port 6379

# 2. 启动 Worker (新终端)
python worker.py

# 3. 启动 API (新终端)
python main.py
```

The API will be available at `http://localhost:8001`

> 📝 **注意**: 异步模式需要 Redis 和 Dramatiq Worker 运行。如果只需要基本功能，可使用选项 1。

## 🧠 How It Works

### 1. Repository Indexing
When you provide a GitHub repository URL, the API:
- Clones the repository locally (if not already cloned)
- Reads all files in the repository
- Creates embeddings for the files using OpenAI
- Stores the embeddings in a local database

### 2. Smart Retrieval (RAG)
When you ask a question:
- The API finds the most relevant code snippets
- These snippets are used as context for the AI
- The AI generates a response based on this context

### 3. Real-Time Streaming
- Responses are streamed in real-time
- You see the answer as it's being generated
- This creates a more interactive experience

## 📡 API Endpoints

### GET /
Returns basic API information and available endpoints.

### POST /chat/completions/stream
Streams an AI-generated response about a GitHub repository.

**Request Body:**

```json
{
  "repo_url": "https://github.com/username/repo",
  "messages": [
    {
      "role": "user",
      "content": "What does this repository do?"
    }
  ],
  "filePath": "optional/path/to/file.py"  // Optional
}
```

**Response:**
A streaming response with the generated text.

## 📝 Example Code

```python
import requests

# API endpoint
url = "http://localhost:8001/chat/completions/stream"

# Request data
payload = {
    "repo_url": "https://github.com/AsyncFuncAI/deepwiki-open",
    "messages": [
        {
            "role": "user",
            "content": "Explain how React components work"
        }
    ]
}

# Make streaming request
response = requests.post(url, json=payload, stream=True)

# Process the streaming response
for chunk in response.iter_content(chunk_size=None):
    if chunk:
        print(chunk.decode('utf-8'), end='', flush=True)
```

## 💾 Storage

All data is stored locally on your machine:
- Cloned repositories: `~/.adalflow/repos/`
- Embeddings and indexes: `~/.adalflow/databases/`
- Generated wiki cache: `~/.adalflow/wikicache/`

No cloud storage is used - everything runs on your computer!

## 🚀 Resilience

### 异步任务处理架构
- **Dramatiq + Redis**: 基于 Dramatiq 和 Redis 的异步任务队列系统
- **FastAPI 异步支持**: 完整的异步 API 端点支持
- **单例模式 DatabaseManager**: 支持同步和异步模式的数据库管理器
- **任务状态监控**: 实时任务状态查询和健康检查

### 核心组件

|组件|描述|
|---|---|
|**api.py**|重构支持异步请求处理，新增 4 个异步 API 端点|
|**data_pipeline.py**|增强的 DatabaseManager，支持单例模式和异步处理|
|**tasks.py**|Dramatiq 任务定义，包含仓库处理任务链|
|**worker.py**|Dramatiq Worker 启动脚本，支持多进程处理|
|**连接池优化**|为各种 AI 客户端实现连接池优化|
|**数据库**|数据库连接池配置优化|

### 新增 API 端点

#### 1. 异步仓库处理
```http
POST /api/v1/repository/process-async
```

**请求示例:**
```json
{
  "repo_url": "https://github.com/user/repo",
  "repo_type": "github",
  "access_token": null,
  "excluded_dirs": ["node_modules", ".git"],
  "excluded_files": ["*.log", "*.tmp"]
}
```

**响应示例:**
```json
{
  "status": "processing_started",
  "task_ids": {
    "main_task_id": "12345-67890-abcdef",
    "status": "started"
  },
  "message": "仓库处理已启动",
  "check_status_url": "/api/v1/task/status/12345-67890-abcdef"
}
```

#### 2. 任务状态查询
```http
GET /api/v1/task/status/{task_id}
```

**响应示例:**
```json
{
  "status": "running",
  "task_id": "12345-67890-abcdef",
  "message": "Task is processing",
  "error": null,
  "result": null
}
```

#### 3. 同步仓库处理
```http
POST /api/v1/repository/process-sync
```

适合小型仓库的直接同步处理。

#### 4. 异步系统健康检查
```http
GET /api/v1/async/health
```

检查 Redis 连接和 Worker 状态。

### 架构流程图

```mermaid
graph TD
    A[用户请求] --> B[FastAPI 路由]
    B --> C{处理模式}
    C -->|同步| D[同步处理]
    C -->|异步| E[Dramatiq 任务队列]
    E --> F[Redis 队列]
    F --> G[Worker 进程]
    G --> H[数据处理流水线]
    H --> I[结果存储]
    I --> J[状态更新]
    D --> K[直接返回结果]
    J --> L[状态查询API]
    
    style A fill:#e1f5fe
    style E fill:#f3e5f5
    style G fill:#e8f5e8
    style I fill:#fff3e0
```

### 快速启动指南

#### 开发环境一键启动
```bash
# 启动 Redis + Worker + API (推荐)
python start_dev.py
```

#### 分步启动
```bash
# 1. 启动 Redis
redis-server --port 6379

# 2. 启动 Dramatiq Worker
python worker.py

# 3. 启动 FastAPI 应用
python main.py
```

#### 任务监控
```bash
# 实时监控任务状态
python monitor_tasks.py

# 查看一次状态
python monitor_tasks.py once

# 提交测试任务
python monitor_tasks.py test
```

### 使用示例

#### Python 客户端示例
```python
import requests
import time

# 提交异步任务
response = requests.post("http://localhost:8001/api/v1/repository/process-async", json={
    "repo_url": "https://github.com/user/large-repo",
    "repo_type": "github"
})

task_info = response.json()
task_id = task_info["task_ids"]["main_task_id"]

# 轮询任务状态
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

#### cURL 示例
```bash
# 健康检查
curl http://localhost:8001/api/v1/async/health

# 提交异步任务
curl -X POST http://localhost:8001/api/v1/repository/process-async \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/octocat/Hello-World"}'

# 检查任务状态
curl http://localhost:8001/api/v1/task/status/{task_id}
```

### 系统要求

#### 异步模式依赖
- **Redis**: 作为任务队列后端
- **Dramatiq**: 任务队列框架
- **Worker 进程**: 处理异步任务

#### 安装异步依赖
```bash
# 已包含在 requirements.txt 中
pip install dramatiq redis

# 或安装完整依赖
pip install -r requirements.txt
```

### 性能特性

- **多进程处理**: Worker 支持多进程并行处理
- **任务重试**: 自动重试失败的任务
- **优雅关闭**: 支持信号处理和优雅关闭
- **实时监控**: 任务状态实时跟踪
- **负载均衡**: 多 Worker 实例自动负载均衡

### 故障排除

#### 常见问题
1. **Redis 连接失败**
   ```bash
   # 检查 Redis 是否运行
   redis-cli ping
   ```

2. **Worker 无法启动**
   ```bash
   # 检查依赖是否安装
   python -c "import dramatiq, redis"
   ```

3. **任务状态查询失败**
   ```bash
   # 检查异步系统健康状态
   curl http://localhost:8001/api/v1/async/health
   ```
