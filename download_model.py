#!/usr/bin/env python3
"""
下载并转换YOLOv11模型为ONNX格式
"""

from ultralytics import YOLO
import os
from pathlib import Path

def download_and_convert_model():
    """下载YOLOv11n模型并转换为ONNX格式"""
    
    # 确保models目录存在
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    print("正在下载YOLOv11n模型...")
    
    # 加载YOLOv11n模型（如果不存在会自动下载）
    model = YOLO('yolo11n.pt')
    
    print("正在转换为ONNX格式...")
    
    # 导出为ONNX格式
    onnx_path = model.export(
        format='onnx',
        simplify=True,  # 简化模型
        dynamic=False,  # 固定输入尺寸
        imgsz=640,      # 输入图像尺寸
    )
    
    # 将模型文件移动到models目录
    target_onnx_path = models_dir / "YOLOv11n.onnx"
    target_pt_path = models_dir / "yolo11n.pt"
    
    if os.path.exists(onnx_path):
        os.rename(onnx_path, target_onnx_path)
        print(f"ONNX模型已保存到: {target_onnx_path}")
        
        # 显示ONNX文件信息
        onnx_size = target_onnx_path.stat().st_size / (1024 * 1024)  # MB
        print(f"ONNX文件大小: {onnx_size:.1f} MB")
        
        # 将.pt文件也移动到models目录（保留）
        pt_file = Path("yolo11n.pt")
        if pt_file.exists():
            pt_file.rename(target_pt_path)
            pt_size = target_pt_path.stat().st_size / (1024 * 1024)  # MB
            print(f"PT文件已保存到: {target_pt_path}")
            print(f"PT文件大小: {pt_size:.1f} MB")
            
    else:
        print("模型转换失败")
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = download_and_convert_model()
        if success:
            print("\n✅ YOLOv11模型下载和转换完成！")
            print("📁 保存了两个格式的模型文件:")
            print("  - YOLOv11n.onnx (用于API服务)")
            print("  - yolo11n.pt (原始PyTorch模型)")
            print("\n现在可以启动API服务了")
        else:
            print("\n❌ 模型下载或转换失败")
    except Exception as e:
        print(f"\n❌ 错误: {e}") 