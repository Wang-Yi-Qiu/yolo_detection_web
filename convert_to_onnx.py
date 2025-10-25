from ultralytics import YOLO

# 加载你的YOLOv11n权重文件
model = YOLO('models/decetor_best.pt')

# 导出为ONNX格式（不加 output 参数）
model.export(
    format='onnx',           # 导出格式
    imgsz=640,               # 输入尺寸，与你训练时一致
    dynamic=True,            # 支持动态batch
    simplify=True,           # 简化ONNX结构
    opset=12                 # ONNX算子集版本
)

print("ONNX模型已导出，文件在 models/ 目录下（文件名与权重一致，后缀为 .onnx）") 