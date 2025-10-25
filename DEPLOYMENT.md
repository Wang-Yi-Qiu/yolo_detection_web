# YOLO检测系统部署指南

## 项目概述

这是一个基于YOLOv11的裂缝检测Web系统，支持：
- 🎯 实时图像目标检测
- 📊 检测结果可视化
- 📁 结果导出（Excel/HTML）
- 📋 在线报告生成
- 🔧 多模型支持

## 系统要求

### 最低要求
- **操作系统**: Linux (Ubuntu 18.04+), macOS, Windows
- **Python**: 3.9+
- **内存**: 4GB RAM
- **存储**: 2GB 可用空间
- **网络**: 用于下载依赖包

### 推荐配置
- **操作系统**: Ubuntu 20.04+ LTS
- **Python**: 3.9-3.11
- **内存**: 8GB+ RAM
- **存储**: 5GB+ 可用空间
- **CPU**: 4核心+

## 快速部署

### 方法1: 自动化部署脚本（推荐）

```bash
# 1. 下载项目代码
git clone <your-repo-url>
cd yolo_detection_web

# 2. 运行部署脚本
chmod +x deploy.sh
./deploy.sh production 8000

# 3. 访问服务
# 网页界面: http://your-server:8000
# API文档: http://your-server:8000/docs
```

### 方法2: 手动部署

```bash
# 1. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp env.example .env
# 编辑 .env 文件，设置 MODEL_PATH=models/decetor_best.onnx

# 4. 启动服务
python run_server.py
```

## 配置说明

### 环境变量配置 (.env)

```bash
# 模型配置
MODEL_PATH=models/decetor_best.onnx    # 模型文件路径
CONFIDENCE_THRESHOLD=0.1              # 置信度阈值
IOU_THRESHOLD=0.45                    # IOU阈值

# 服务器配置
HOST=0.0.0.0                         # 监听地址
PORT=8000                            # 监听端口
DEBUG=False                          # 调试模式

# 文件上传配置
MAX_FILE_SIZE=10485760               # 最大文件大小(10MB)

# 日志配置
LOG_LEVEL=INFO                       # 日志级别
```

### 模型文件

确保以下模型文件存在：
- `models/decetor_best.onnx` - 你的裂缝检测模型
- `models/YOLOv11n.onnx` - 默认模型（可选）

## 生产环境部署

### 使用systemd服务（Linux）

```bash
# 1. 以root权限运行部署脚本
sudo ./deploy.sh production 8000

# 2. 管理服务
sudo systemctl status yolo-detection    # 查看状态
sudo systemctl start yolo-detection      # 启动服务
sudo systemctl stop yolo-detection       # 停止服务
sudo systemctl restart yolo-detection    # 重启服务

# 3. 查看日志
sudo journalctl -u yolo-detection -f     # 实时日志
```

### 使用Nginx反向代理

```nginx
# /etc/nginx/sites-available/yolo-detection
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 文件上传大小限制
        client_max_body_size 10M;
    }
}
```

```bash
# 启用配置
sudo ln -s /etc/nginx/sites-available/yolo-detection /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## 监控和维护

### 健康检查

```bash
# 检查服务状态
curl http://localhost:8000/health

# 预期响应
{
    "status": "healthy",
    "version": "1.0.0",
    "model_loaded": true
}
```

### 日志管理

```bash
# 查看应用日志
tail -f logs/app_$(date +%Y-%m-%d).log

# 查看访问日志
tail -f logs/access_$(date +%Y-%m-%d).log

# 查看错误日志
tail -f logs/error_$(date +%Y-%m-%d).log
```

### 性能监控

```bash
# 查看进程资源使用
ps aux | grep python

# 查看端口占用
netstat -tlnp | grep 8000

# 查看系统资源
htop
```

## 故障排除

### 常见问题

1. **模型加载失败**
   ```bash
   # 检查模型文件是否存在
   ls -la models/
   
   # 检查文件权限
   chmod 644 models/*.onnx
   ```

2. **端口被占用**
   ```bash
   # 查看端口占用
   lsof -i :8000
   
   # 杀死占用进程
   sudo kill -9 <PID>
   ```

3. **依赖安装失败**
   ```bash
   # 更新pip
   pip install --upgrade pip
   
   # 清理缓存
   pip cache purge
   
   # 重新安装
   pip install -r requirements.txt --no-cache-dir
   ```

4. **内存不足**
   ```bash
   # 检查内存使用
   free -h
   
   # 优化配置
   # 降低 CONFIDENCE_THRESHOLD
   # 减少 MAX_FILE_SIZE
   ```

### 日志分析

```bash
# 查看错误日志
grep "ERROR" logs/app_*.log

# 查看API访问统计
grep "POST /detect" logs/access_*.log | wc -l

# 查看响应时间
grep "response_time" logs/access_*.log | tail -10
```

## 安全建议

1. **防火墙配置**
   ```bash
   # 只开放必要端口
   sudo ufw allow 8000/tcp
   sudo ufw enable
   ```

2. **SSL证书**
   ```bash
   # 使用Let's Encrypt
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

3. **访问控制**
   ```bash
   # 限制上传文件类型
   # 设置合理的文件大小限制
   # 定期清理临时文件
   ```

## 备份和恢复

### 备份

```bash
# 备份项目文件
tar -czf yolo-backup-$(date +%Y%m%d).tar.gz \
    --exclude=venv \
    --exclude=logs \
    --exclude=exports \
    .

# 备份模型文件
cp -r models/ backup-models-$(date +%Y%m%d)/
```

### 恢复

```bash
# 解压备份文件
tar -xzf yolo-backup-20240101.tar.gz

# 重新部署
./deploy.sh production 8000
```

## 更新和维护

### 更新代码

```bash
# 停止服务
sudo systemctl stop yolo-detection

# 备份当前版本
cp -r . ../yolo-backup-$(date +%Y%m%d)

# 更新代码
git pull origin main

# 重新部署
./deploy.sh production 8000
```

### 定期维护

```bash
# 清理日志文件（保留30天）
find logs/ -name "*.log" -mtime +30 -delete

# 清理导出文件（保留7天）
find exports/ -name "*.xlsx" -mtime +7 -delete
find exports/ -name "*.html" -mtime +7 -delete

# 更新依赖
pip install --upgrade -r requirements.txt
```

## 联系支持

如果遇到问题，请：
1. 查看日志文件
2. 检查系统资源
3. 验证配置文件
4. 联系技术支持

---

**部署完成后，访问 http://your-server:8000 开始使用！**

