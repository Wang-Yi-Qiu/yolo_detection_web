import cv2
import numpy as np
from pathlib import Path
import onnxruntime

class YOLODetector:
    def __init__(self, model_path: str = "models/YOLOv11n.onnx"):
        if not Path(model_path).exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        self.model_path = model_path
        self.session = onnxruntime.InferenceSession(
            model_path,
            providers=['CPUExecutionProvider']
        )
        model_inputs = self.session.get_inputs()
        self.input_name = model_inputs[0].name
        self.input_shape = model_inputs[0].shape
        self.input_height, self.input_width = 640, 640  # 固定输入尺寸
        # 根据模型文件动态设置类别
        if "decetor_best" in model_path:
            # 裂缝检测模型 - 5类
            self.classes = [
                'longitudinal_crack',
                'transverse_crack',
                'alligator_crack',
                'edge_crack',
                'pothole'
            ]
        else:
            # COCO模型 - 80类
            self.classes = [
                'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck', 'boat',
                'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench', 'bird', 'cat',
                'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra', 'giraffe', 'backpack',
                'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard', 'sports ball',
                'kite', 'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket',
                'bottle', 'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple',
                'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake',
                'chair', 'couch', 'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop',
                'mouse', 'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink',
                'refrigerator', 'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier', 'toothbrush'
            ]

    def letterbox(self, im, new_shape=(640, 640), color=(114, 114, 114)):
        shape = im.shape[:2]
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

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        input_img, r, (dw, dh) = self.letterbox(image, (self.input_width, self.input_height))
        input_img = input_img.astype(np.float32) / 255.0
        input_img = np.transpose(input_img, (2, 0, 1))
        input_img = np.expand_dims(input_img, 0)
        self._letterbox_params = (r, dw, dh, image.shape)
        return input_img

    def postprocess(self, outputs: list, image_shape: tuple, conf_threshold: float = 0.1, iou_threshold: float = 0.45) -> list:
        try:
            predictions = np.squeeze(outputs[0])
            import logging
            logging.info(f"ONNX输出 shape: {predictions.shape}")
            print(f"DEBUG: ONNX输出 shape: {predictions.shape}")
            
            # 处理不同的输出格式
            if predictions.shape[0] == 9 and predictions.shape[1] == 8400:
                # 5类裂缝模型: (9, 8400) -> (8400, 9)
                predictions = predictions.T
            elif predictions.shape[0] == 84 and predictions.shape[1] == 8400:
                # 80类COCO模型: (84, 8400) -> (8400, 84)
                predictions = predictions.T
            elif predictions.shape[1] == 9:
                # 已经是 (8400, 9) 格式
                pass
            elif predictions.shape[1] == 84:
                # 已经是 (8400, 84) 格式
                pass
            else:
                raise ValueError(f"未知的输出shape: {predictions.shape}")
            
            boxes = predictions[:, :4]
            class_probs = predictions[:, 4:]
            max_class_probs = np.max(class_probs, axis=1)
            class_ids = np.argmax(class_probs, axis=1)
            conf_mask = max_class_probs >= conf_threshold
            boxes = boxes[conf_mask]
            scores = max_class_probs[conf_mask]
            class_ids = class_ids[conf_mask]
            if len(boxes) == 0:
                return []
            # 坐标还原
            r, dw, dh, orig_shape = self._letterbox_params
            boxes_xyxy = np.zeros_like(boxes)
            boxes_xyxy[:, 0] = boxes[:, 0] - boxes[:, 2] / 2  # x1
            boxes_xyxy[:, 1] = boxes[:, 1] - boxes[:, 3] / 2  # y1
            boxes_xyxy[:, 2] = boxes[:, 0] + boxes[:, 2] / 2  # x2
            boxes_xyxy[:, 3] = boxes[:, 1] + boxes[:, 3] / 2  # y2
            for i, box in enumerate(boxes_xyxy):
                box[0] = (box[0] - dw) / r
                box[1] = (box[1] - dh) / r
                box[2] = (box[2] - dw) / r
                box[3] = (box[3] - dh) / r
                box[0] = np.clip(box[0], 0, orig_shape[1])
                box[1] = np.clip(box[1], 0, orig_shape[0])
                box[2] = np.clip(box[2], 0, orig_shape[1])
                box[3] = np.clip(box[3], 0, orig_shape[0])
            # NMS
            xywh_boxes = []
            for box in boxes_xyxy:
                x1, y1, x2, y2 = box
                xywh_boxes.append([x1, y1, x2 - x1, y2 - y1])
            indices = cv2.dnn.NMSBoxes(xywh_boxes, scores.tolist(), conf_threshold, iou_threshold)
            results = []
            if len(indices) > 0:
                if isinstance(indices, np.ndarray):
                    if len(indices.shape) == 2:
                        indices = indices.flatten()
                for i in indices:
                    idx = int(i)
                    box = boxes_xyxy[idx]
                    class_id = class_ids[idx]
                    if class_id >= len(self.classes):
                        class_id = 0
                    x1 = max(0, min(int(box[0]), orig_shape[1] - 1))
                    y1 = max(0, min(int(box[1]), orig_shape[0] - 1))
                    x2 = max(x1 + 1, min(int(box[2]), orig_shape[1]))
                    y2 = max(y1 + 1, min(int(box[3]), orig_shape[0]))
                    width = x2 - x1
                    height = y2 - y1
                    if width > 10 and height > 10:
                        results.append({
                            "class": self.classes[class_id],
                            "confidence": float(scores[idx]),
                            "box": [x1, y1, width, height]
                        })
            return results
        except Exception as e:
            print(f"Error in postprocess: {e}")
            import traceback
            traceback.print_exc()
            return []

    def detect(self, image: np.ndarray) -> list:
        input_tensor = self.preprocess(image)
        outputs = self.session.run(None, {self.input_name: input_tensor})
        results = self.postprocess(outputs, image.shape)
        return results 