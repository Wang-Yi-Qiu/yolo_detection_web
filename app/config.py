"""
配置管理模块
"""
import os
from pathlib import Path

class Settings:
    # 项目基础配置
    PROJECT_NAME: str = "Object Detection API"
    VERSION: str = "1.0.0"
    API_PREFIX: str = ""
    
    # 模型配置
    MODEL_PATH: str = os.getenv("MODEL_PATH", "models/YOLOv11n.onnx")
    CONFIDENCE_THRESHOLD: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.25"))
    IOU_THRESHOLD: float = float(os.getenv("IOU_THRESHOLD", "0.45"))
    
    # 文件上传配置
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB
    ALLOWED_EXTENSIONS: set = {".jpg", ".jpeg", ".png", ".bmp"}
    
    # 服务器配置
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate_model_path(cls):
        """验证模型文件是否存在"""
        if not Path(cls.MODEL_PATH).exists():
            raise FileNotFoundError(f"Model file not found: {cls.MODEL_PATH}")

settings = Settings() 