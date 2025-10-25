"""
API请求和响应模型定义
"""
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict

class DetectionResult(BaseModel):
    """单个检测结果"""
    class_name: str = Field(..., alias="class", description="检测到的对象类别")
    confidence: float = Field(..., ge=0.0, le=1.0, description="置信度")
    box: List[int] = Field(..., min_items=4, max_items=4, description="边界框坐标 [x, y, width, height]")
    
    model_config = ConfigDict(populate_by_name=True)

class DetectionResponse(BaseModel):
    """检测响应模型"""
    model_config = ConfigDict(
        populate_by_name=True,
        exclude_none=False  # 确保None值也被包含
    )
    
    success: bool = Field(True, description="请求是否成功")
    results: List[DetectionResult] = Field(default_factory=list, description="检测结果列表")
    message: Optional[str] = Field(None, description="响应消息")
    annotated_image: Optional[str] = Field(None, description="带标注的图片base64数据")

class ErrorResponse(BaseModel):
    """错误响应模型"""
    success: bool = Field(False, description="请求是否成功")
    error: str = Field(..., description="错误类型")
    message: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(None, description="详细错误信息")

class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str = Field("healthy", description="服务状态")
    version: str = Field(..., description="API版本")
    model_loaded: bool = Field(..., description="模型是否已加载") 