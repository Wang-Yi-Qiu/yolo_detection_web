#!/usr/bin/env python3
import requests
import json

def test_api():
    url = "http://127.0.0.1:8000/detect"
    
    try:
        with open("test_images/fruits.jpg", 'rb') as f:
            files = {'file': f}
            response = requests.post(url, files=files)
        
        if response.status_code == 200:
            data = response.json()
            print("=== API 响应检查 ===")
            print(f"Success: {data.get('success')}")
            print(f"Results count: {len(data.get('results', []))}")
            print(f"Message: {data.get('message')}")
            
            # 检查 annotated_image 字段
            if 'annotated_image' in data:
                annotated_image = data['annotated_image']
                if annotated_image:
                    print(f"✅ annotated_image 存在: {len(annotated_image)} 字符")
                    print(f"✅ 开头: {annotated_image[:50]}...")
                else:
                    print("❌ annotated_image 字段存在但为空")
            else:
                print("❌ annotated_image 字段不存在")
                print("📋 响应字段:", list(data.keys()))
        else:
            print(f"❌ 请求失败: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    test_api() 