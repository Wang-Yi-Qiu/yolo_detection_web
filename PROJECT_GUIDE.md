# 🎯 目标检测系统 - 完整使用指南

## 🚀 **快速启动（30秒上手）**

```bash
# 1. 激活环境
source myenv/bin/activate

# 2. 启动服务
python run_server.py

# 3. 访问网页界面
# 浏览器打开: http://localhost:8000
```

## 📂 **项目完整结构**

```
📦 python/                          # 项目根目录
├── 🔧 配置文件
│   ├── requirements.txt             # Python依赖
│   ├── env.example                  # 环境变量模板  
│   ├── README.md                    # 基础说明
│   └── PROJECT_GUIDE.md            # 详细指南
│
├── 🤖 AI模型
│   └── models/
│       ├── YOLOv11n.onnx           # ONNX推理模型 (10.2MB)
│       └── yolo11n.pt              # PyTorch原始模型 (5.4MB)
│
├── 🌐 Web应用
│   └── app/
│       ├── main.py                 # FastAPI核心
│       ├── config.py               # 配置管理
│       ├── schemas.py              # 数据模型
│       ├── core/
│       │   └── detector.py         # YOLO检测器
│       └── static/
│           └── index.html          # 网页界面
│
├── 🖼️ 测试图片
│   └── test_images/
│       ├── bus.jpg                 # 公交车场景 (476KB)
│       ├── zidane.jpg             # 人物检测 (165KB)
│       ├── street_scene.jpg       # 街景 (134KB)
│       └── fruits.jpg             # 水果 (80KB)
│
├── 🛠️ 工具脚本
│   ├── run_server.py               # 服务启动
│   ├── test_api.py                 # API测试
│   ├── download_model.py           # 模型下载
│   └── docs.md                     # 原始需求文档
│
└── 🐍 Python环境
    └── myenv/                      # 虚拟环境
```

## 🎮 **使用方式**

### **方式1：网页界面（推荐）**
1. 启动服务：`python run_server.py`
2. 打开浏览器：http://localhost:8000
3. 拖拽图片到上传区域
4. 点击"🔍 开始检测"
5. 查看检测结果

### **方式2：API调用**
```bash
# 测试API
curl -X POST "http://localhost:8000/detect" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@test_images/bus.jpg"
```

### **方式3：API文档**
访问：http://localhost:8000/docs

## 📸 **测试图片说明**

| 图片 | 大小 | 预期检测对象 |
|------|------|-------------|
| `bus.jpg` | 476KB | 公交车、人物、汽车 |
| `zidane.jpg` | 165KB | 人物、运动场景 |
| `street_scene.jpg` | 134KB | 街道、车辆 |
| `fruits.jpg` | 80KB | 水果、食物 |

## ⚙️ **配置选项**

通过环境变量自定义配置：

```bash
# 模型配置
export MODEL_PATH=models/YOLOv11n.onnx
export CONFIDENCE_THRESHOLD=0.25
export IOU_THRESHOLD=0.45

# 服务配置  
export HOST=0.0.0.0
export PORT=8000
export DEBUG=True

# 启动服务
python run_server.py
```

## 🔧 **常用命令**

```bash
# 启动开发服务器（带热重载）
DEBUG=true python run_server.py

# 启动生产服务器
DEBUG=false PORT=9000 python run_server.py

# 测试所有API接口
python test_api.py

# 查看服务状态
curl http://localhost:8000/health

# 获取API信息
curl http://localhost:8000/info
```

## 🎯 **检测效果预览**

### **网页界面功能：**
- ✅ 拖拽上传图片
- ✅ 实时图片预览
- ✅ 加载动画显示
- ✅ 结构化检测结果展示
- ✅ 错误处理和提示
- ✅ 响应式设计（移动端友好）

### **检测结果格式：**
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

## 📱 **移动端支持**

网页界面完全支持移动设备：
- 触摸上传
- 响应式布局
- 移动端优化交互

## 🚀 **性能优化**

- **ONNX格式**：优化推理速度
- **异步处理**：支持并发请求
- **文件大小限制**：防止内存溢出
- **缓存静态文件**：提升加载速度

## 🛡️ **安全特性**

- 文件格式验证
- 文件大小限制（10MB）
- 输入数据验证
- 错误处理机制

## 📊 **监控和调试**

```bash
# 查看实时日志
tail -f logs/app.log

# 检查服务状态
curl http://localhost:8000/health

# 查看进程信息
ps aux | grep uvicorn
```

---

## 🎉 **项目特色**

1. **🎨 现代化界面** - 美观的渐变设计
2. **🚀 快速部署** - 一键启动服务
3. **📱 全平台支持** - 桌面和移动端
4. **🔧 高度可配置** - 环境变量控制
5. **📚 完整文档** - API自动生成文档
6. **🧪 测试完备** - 内置测试图片和脚本

**现在就开始体验吧！** 🎯 