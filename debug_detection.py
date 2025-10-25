#!/usr/bin/env python3
"""
调试检测结果和标注图片生成
"""
import cv2
import numpy as np
import requests
import base64
import json

def debug_detection():
    """调试检测结果"""
    
    # 测试API
    url = "http://127.0.0.1:8000/detect"
    test_image = "test_images/bus.jpg"
    
    try:
        # 发送请求
        with open(test_image, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, files=files)
        
        if response.status_code == 200:
            data = response.json()
            
            print("=== 检测结果调试 ===")
            print(f"成功: {data.get('success')}")
            print(f"检测对象数量: {len(data.get('results', []))}")
            print(f"消息: {data.get('message')}")
            print(f"标注图像: {'存在' if data.get('annotated_image') else '不存在'}")
            
            # 检查每个检测结果
            results = data.get('results', [])
            for i, result in enumerate(results):
                print(f"\n对象 {i+1}:")
                print(f"  类别: {result.get('class')}")
                print(f"  置信度: {result.get('confidence'):.3f}")
                print(f"  边界框: {result.get('box')}")
            
            # 读取原图
            original_image = cv2.imread(test_image)
            if original_image is not None:
                print(f"\n原图尺寸: {original_image.shape}")
                
                # 手动绘制检测框进行测试
                test_annotated = draw_test_boxes(original_image, results)
                cv2.imwrite("debug_annotated.jpg", test_annotated)
                print("✅ 测试标注图片已保存为 debug_annotated.jpg")
                
                # 如果API返回了标注图像，也保存一份
                if data.get('annotated_image'):
                    # 从base64解码
                    base64_str = data['annotated_image'].split(',')[1]  # 移除 data:image/jpeg;base64, 前缀
                    image_data = base64.b64decode(base64_str)
                    
                    with open("api_annotated.jpg", "wb") as f:
                        f.write(image_data)
                    print("✅ API标注图片已保存为 api_annotated.jpg")
            
        else:
            print(f"❌ 请求失败: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ 错误: {e}")

def draw_test_boxes(image: np.ndarray, results: list) -> np.ndarray:
    """测试绘制检测框"""
    annotated_image = image.copy()
    
    # 使用更明显的颜色和粗线条
    colors = [
        (0, 0, 255),    # 红色
        (0, 255, 0),    # 绿色
        (255, 0, 0),    # 蓝色
        (0, 255, 255),  # 黄色
        (255, 0, 255),  # 洋红色
    ]
    
    print(f"\n=== 绘制检测框调试 ===")
    
    for i, result in enumerate(results):
        box = result["box"]
        class_name = result["class"]
        confidence = result["confidence"]
        
        print(f"绘制对象 {i+1}: {class_name}")
        print(f"  原始坐标: {box}")
        
        # 获取颜色
        color = colors[i % len(colors)]
        
        # 检查坐标是否合理
        x, y, w, h = box
        print(f"  解析坐标: x={x}, y={y}, w={w}, h={h}")
        print(f"  右下角: ({x+w}, {y+h})")
        
        # 确保坐标在图像范围内
        img_h, img_w = annotated_image.shape[:2]
        print(f"  图像尺寸: {img_w}x{img_h}")
        
        if x < 0 or y < 0 or x+w > img_w or y+h > img_h:
            print(f"  ⚠️  坐标超出图像范围!")
        
        # 绘制边界框 - 使用更粗的线条
        cv2.rectangle(annotated_image, (x, y), (x + w, y + h), color, 5)
        
        # 准备标签文本
        label = f"{class_name}: {confidence:.2f}"
        
        # 计算文本尺寸
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 1.0  # 增大字体
        thickness = 2
        (text_width, text_height), baseline = cv2.getTextSize(label, font, font_scale, thickness)
        
        # 绘制标签背景
        cv2.rectangle(annotated_image, 
                     (x, y - text_height - 15), 
                     (x + text_width + 10, y), 
                     color, -1)
        
        # 绘制标签文本
        cv2.putText(annotated_image, label, 
                   (x + 5, y - 8), 
                   font, font_scale, (255, 255, 255), thickness)
        
        print(f"  ✅ 检测框已绘制")
    
    return annotated_image

if __name__ == "__main__":
    debug_detection() 