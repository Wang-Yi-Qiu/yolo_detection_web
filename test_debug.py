#!/usr/bin/env python3
"""
调试脚本 - 检查检测结果和标注图片生成
"""
import requests
import json
import sys

def debug_detection():
    """调试检测API"""
    
    # API端点
    url = "http://127.0.0.1:8000/detect"
    
    # 测试图片
    test_image = "test_images/fruits.jpg"
    
    try:
        # 发送请求
        with open(test_image, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, files=files)
        
        # 检查响应
        if response.status_code == 200:
            data = response.json()
            
            print("=" * 50)
            print("📊 API 响应详情")
            print("=" * 50)
            print(f"✅ 状态码: {response.status_code}")
            print(f"📋 Success: {data.get('success')}")
            print(f"💬 Message: {data.get('message')}")
            print(f"🔢 检测结果数量: {len(data.get('results', []))}")
            
            # 打印所有字段
            print(f"📝 响应字段: {list(data.keys())}")
            
            # 检查每个检测结果
            results = data.get('results', [])
            for i, result in enumerate(results):
                print(f"  结果 {i+1}: {result}")
            
            # 检查标注图片字段
            annotated_image = data.get('annotated_image')
            if annotated_image:
                print(f"✅ 包含标注图片: {len(annotated_image)} 字符")
                if annotated_image.startswith('data:image/'):
                    print("✅ 标注图片格式正确")
                else:
                    print("❌ 标注图片格式错误")
            else:
                print("❌ 缺少标注图片字段")
            
            # 完整的JSON响应
            print("\n" + "=" * 50)
            print("📄 完整JSON响应")
            print("=" * 50)
            print(json.dumps(data, indent=2, ensure_ascii=False))
            
        else:
            print(f"❌ 请求失败: {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

if __name__ == "__main__":
    debug_detection() 