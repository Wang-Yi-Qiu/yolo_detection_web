import cv2
import numpy as np
import onnxruntime
from pathlib import Path

# 配置
MODEL_PATH = "models/decetor_best.onnx"
IMAGE_PATH = "debug_backend.jpg"
CLASSES = [
    'longitudinal_crack',  # 纵向裂缝
    'transverse_crack',    # 横向裂缝
    'alligator_crack',     # 鳄鱼裂缝
    'edge_crack',          # 边缘裂缝
    'pothole'              # 坑洞
]

def letterbox(im, new_shape=(640, 640), color=(114, 114, 114)):
    shape = im.shape[:2]  # current shape [height, width]
    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    new_unpad = (int(round(shape[1] * r)), int(round(shape[0] * r)))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]
    dw /= 2
    dh /= 2
    if shape[::-1] != new_unpad:
        im = cv2.resize(im, new_unpad, interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    im = cv2.copyMakeBorder(im, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
    return im, r, (dw, dh)

def main():
    # 1. 加载模型
    assert Path(MODEL_PATH).exists(), f"模型文件不存在: {MODEL_PATH}"
    session = onnxruntime.InferenceSession(MODEL_PATH, providers=['CPUExecutionProvider'])
    input_name = session.get_inputs()[0].name
    input_shape = session.get_inputs()[0].shape
    print(f"模型输入shape: {input_shape}")
    input_height, input_width = 640, 640  # 这里填你实际导出ONNX时的尺寸
    print(f"实际推理输入尺寸: {input_height}x{input_width}")

    # 2. 加载图片并预处理
    image = cv2.imread(IMAGE_PATH)
    assert image is not None, f"图片读取失败: {IMAGE_PATH}"
    orig_shape = image.shape
    print(f"原始图片尺寸: {orig_shape}")

    # letterbox 预处理
    input_img, r, (dw, dh) = letterbox(image, (input_width, input_height))
    input_img = input_img.astype(np.float32) / 255.0
    input_img = np.transpose(input_img, (2, 0, 1))
    input_img = np.expand_dims(input_img, 0)
    print(f"预处理后输入shape: {input_img.shape}")

    # 3. 推理
    outputs = session.run(None, {input_name: input_img})
    print(f"ONNX输出 shape: {outputs[0].shape}")

    # 4. 解析输出
    predictions = np.squeeze(outputs[0])
    print(f"去除batch后 shape: {predictions.shape}")

    # 适配输出shape
    if predictions.shape[0] == 9 and predictions.shape[1] == 8400:
        predictions = predictions.T
    elif predictions.shape[1] == 9
        pass
    else:
        raise ValueError(f"未知的输出shape: {predictions.shape}")

    boxes = predictions[:, :4]
    class_probs = predictions[:, 4:]
    print(f"类别概率 shape: {class_probs.shape}")

    # 5. 置信度和类别
    max_class_probs = np.max(class_probs, axis=1)
    class_ids = np.argmax(class_probs, axis=1)
    print("max_class_probs前20:", max_class_probs[:20])
    print("class_ids前20:", class_ids[:20])

    conf_mask = max_class_probs >= 0.1
    boxes = boxes[conf_mask]
    scores = max_class_probs[conf_mask]
    class_ids = class_ids[conf_mask]
    print(f"过滤后检测数量: {len(boxes)}")

    if len(boxes) == 0:
        print("未检测到任何目标，建议检查预处理、阈值、模型导出参数。")
        return

    # 6. 坐标还原
    # xywh -> xyxy
    boxes_xyxy = np.zeros_like(boxes)
    boxes_xyxy[:, 0] = boxes[:, 0] - boxes[:, 2] / 2  # x1
    boxes_xyxy[:, 1] = boxes[:, 1] - boxes[:, 3] / 2  # y1
    boxes_xyxy[:, 2] = boxes[:, 0] + boxes[:, 2] / 2  # x2
    boxes_xyxy[:, 3] = boxes[:, 1] + boxes[:, 3] / 2  # y2

    # 反向letterbox还原到原图
    for i, box in enumerate(boxes_xyxy):
        box[0] = (box[0] - dw) / r
        box[1] = (box[1] - dh) / r
        box[2] = (box[2] - dw) / r
        box[3] = (box[3] - dh) / r
        # 限制在图像范围内
        box[0] = np.clip(box[0], 0, orig_shape[1])
        box[1] = np.clip(box[1], 0, orig_shape[0])
        box[2] = np.clip(box[2], 0, orig_shape[1])
        box[3] = np.clip(box[3], 0, orig_shape[0])

    # 7. 打印检测结果
    for i, (box, score, cid) in enumerate(zip(boxes_xyxy, scores, class_ids)):
        print(f"检测{i}: 类别={CLASSES[cid]}, 置信度={score:.3f}, 框={box.astype(int).tolist()}")

if __name__ == "__main__":
    main() 