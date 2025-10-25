#!/usr/bin/env python3
"""
API测试脚本
"""
import requests
import json
import time
from pathlib import Path

def test_api():
    """测试API功能"""
    base_url = "http://localhost:8000"
    
    print("🧪 开始API测试...")
    print("=" * 60)
    
    # 等待服务启动
    print("⏳ 等待服务启动...")
    time.sleep(2)
    
    # 测试根路径
    print("\n1. 📍 测试根路径...")
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        print(f"   ✅ 状态码: {response.status_code}")
        print(f"   📄 响应: {response.json()}")
    except Exception as e:
        print(f"   ❌ 错误: {e}")
    
    # 测试健康检查
    print("\n2. 🩺 测试健康检查...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        print(f"   ✅ 状态码: {response.status_code}")
        print(f"   📄 响应: {response.json()}")
    except Exception as e:
        print(f"   ❌ 错误: {e}")
    
    # 测试API信息
    print("\n3. ℹ️  测试API信息...")
    try:
        response = requests.get(f"{base_url}/info", timeout=5)
        print(f"   ✅ 状态码: {response.status_code}")
        print(f"   📄 响应:")
        print(json.dumps(response.json(), indent=4, ensure_ascii=False))
    except Exception as e:
        print(f"   ❌ 错误: {e}")
    
    # 测试文件上传
    print("\n4. 📸 测试图片检测...")
    print("   ℹ️  需要上传一个测试图片文件来测试检测功能")
    print("   📝 可以使用以下命令测试:")
    print(f"   curl -X POST '{base_url}/detect' \\")
    print("        -H 'Content-Type: multipart/form-data' \\")
    print("        -F 'file=@your_image.jpg'")
    
    print("\n" + "=" * 60)
    print("✅ API测试完成！")
    print("🌐 访问文档: http://localhost:8000/docs")

if __name__ == "__main__":
    test_api() 