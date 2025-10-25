#!/usr/bin/env python3
import cv2
import numpy as np
from app.core.detector import YOLODetector

def test_detector():
    try:
        print("=== 检测器测试 ===")
        
        # 初始化检测器
        detector = YOLODetector()
        print("✅ 检测器初始化成功")
        
        # 读取测试图片
        image = cv2.imread('test_images/bus.jpg')
        if image is None:
            print("❌ 无法读取图片")
            return
            
        print(f"📏 图像尺寸: {image.shape}")
        
        # 预处理
        input_tensor = detector.preprocess(image)
        print(f"📊 输入张量形状: {input_tensor.shape}")
        
        # 执行推理
        outputs = detector.session.run(None, {detector.input_name: input_tensor})
        print(f"📤 模型输出形状: {[output.shape for output in outputs]}")
        
        # 执行后处理
        results = detector.postprocess(outputs, image.shape)
        print(f"🔍 最终检测结果: {len(results)} 个对象")
        
        for i, result in enumerate(results):
            print(f"  对象 {i+1}: {result}")
            
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_detector() 