# OpenCV + YOLO 图像目标检测系统

基于 OpenCV 和 YOLOv11 的图像目标检测系统，提供 RESTful API 接口服务。

## 功能特点

- 🎯 使用最新的 YOLOv11 模型进行目标检测
- 📁 支持多种图像格式（jpg、jpeg、png、bmp）
- 🚀 RESTful API 接口，易于集成
- ⚡ 异步处理，高性能响应
- 🔧 灵活的配置管理
- 📊 结构化的响应格式
- 🩺 健康检查和监控接口
- 📋 完整的API文档

## 快速开始

### 1. 环境准备

```bash
# 创建并激活虚拟环境
python3 -m venv myenv
source myenv/bin/activate  # Linux/Mac
# 或 .\myenv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 下载模型

```bash
# 下载并转换YOLOv11模型
python download_model.py
```

### 3. 启动服务

```bash
# 方式1：使用启动脚本
python run_server.py

# 方式2：直接使用uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 测试API

```bash
# 运行API测试
python test_api.py

# 或手动测试
curl -X POST "http://localhost:8000/detect" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@your_image.jpg"
```

## API接口

### 主要端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `/` | GET | 欢迎信息 |
| `/docs` | GET | API文档 |
| `/health` | GET | 健康检查 |
| `/info` | GET | API信息 |
| `/detect` | POST | 图像检测 |

### 检测响应格式

```json
{
  "success": true,
  "results": [
    {
      "class": "person",
      "confidence": 0.91,
      "box": [34, 58, 110, 160]
    }
  ],
  "message": "Detected 1 objects"
}
```

## 配置说明

复制 `env.example` 为 `.env` 并修改配置：

```bash
cp env.example .env
```

主要配置项：

- `MODEL_PATH`: 模型文件路径
- `CONFIDENCE_THRESHOLD`: 置信度阈值
- `IOU_THRESHOLD`: IOU阈值
- `MAX_FILE_SIZE`: 最大文件大小
- `LOG_LEVEL`: 日志级别

## 项目结构

```
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI应用
│   ├── config.py        # 配置管理
│   ├── schemas.py       # 数据模型
│   └── core/
│       ├── __init__.py
│       └── detector.py  # YOLO检测器
├── models/              # 模型文件
├── requirements.txt     # 依赖列表
├── download_model.py    # 模型下载脚本
├── run_server.py        # 服务启动脚本
├── test_api.py          # API测试脚本
└── README.md
```

## 开发指南

### 添加新功能

1. 在 `app/schemas.py` 中定义数据模型
2. 在 `app/main.py` 中添加新的API端点
3. 在 `app/config.py` 中添加相关配置

### 调试模式

设置环境变量 `DEBUG=True` 启用调试模式，支持热重载。

## 性能优化

- 使用ONNX格式模型，优化推理速度
- 异步处理文件上传
- 可配置的置信度和IOU阈值
- 文件大小限制防止内存溢出

## 许可证

MIT License 