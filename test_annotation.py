#!/usr/bin/env python3
"""
测试图片标注功能
"""
import requests
import json

def test_detection_with_annotation():
    """测试检测API是否返回带标注的图片"""
    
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
            print("✅ 请求成功")
            print(f"📊 检测到 {len(data.get('results', []))} 个对象")
            
            # 检查是否有标注图片
            if 'annotated_image' in data and data['annotated_image']:
                print("✅ 包含标注图片数据")
                print(f"📏 标注图片数据长度: {len(data['annotated_image'])} 字符")
                
                # 检查是否是有效的base64图片数据
                if data['annotated_image'].startswith('data:image/'):
                    print("✅ 标注图片格式正确")
                    return True
                else:
                    print("❌ 标注图片格式错误")
                    return False
            else:
                print("❌ 缺少标注图片数据")
                return False
        else:
            print(f"❌ 请求失败: {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("🧪 开始测试图片标注功能...")
    
    if test_detection_with_annotation():
        print("🎉 测试通过！图片标注功能正常工作")
    else:
        print("💥 测试失败！需要检查代码") 