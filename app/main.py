import cv2
import numpy as np
import time
import base64
from fastapi import FastAPI, File, UploadFile, HTTPException, status, Request, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, StreamingResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from typing import Union, Dict, Any
from pydantic import BaseModel

from .core.detector import YOLODetector
from .core.exporter import DetectionExporter
from .config import settings
from .schemas import DetectionResponse, ErrorResponse, HealthResponse, DetectionResult
from .logger import setup_logging, get_logger, log_api_access

# 设置日志系统
setup_logging()
logger = get_logger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="基于YOLO的目标检测API服务",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置静态文件
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局变量存储检测器和导出器
detector = None
exporter = DetectionExporter()

# 导出数据模型
class ExportData(BaseModel):
    filename: str
    timestamp: str
    results: list

def draw_detections(image: np.ndarray, results: list) -> np.ndarray:
    """在图像上绘制检测结果"""
    # 创建图像副本
    annotated_image = image.copy()
    
    # 定义颜色列表（BGR格式）
    colors = [
        (255, 0, 0),    # 红色
        (0, 255, 0),    # 绿色
        (0, 0, 255),    # 蓝色
        (255, 255, 0),  # 青色
        (255, 0, 255),  # 洋红色
        (0, 255, 255),  # 黄色
        (128, 0, 128),  # 紫色
        (255, 165, 0),  # 橙色
        (0, 128, 255),  # 浅蓝色
        (128, 255, 0),  # 浅绿色
    ]
    
    for i, result in enumerate(results):
        box = result["box"]
        class_name = result["class"]
        confidence = result["confidence"]
        
        # 获取颜色
        color = colors[i % len(colors)]
        
        # 绘制边界框
        x, y, w, h = box
        cv2.rectangle(annotated_image, (x, y), (x + w, y + h), color, 2)
        
        # 准备标签文本
        label = f"{class_name}: {confidence:.2f}"
        
        # 计算文本尺寸
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 2
        (text_width, text_height), baseline = cv2.getTextSize(label, font, font_scale, thickness)
        
        # 绘制标签背景
        cv2.rectangle(annotated_image, 
                     (x, y - text_height - 10), 
                     (x + text_width + 10, y), 
                     color, -1)
        
        # 绘制标签文本
        cv2.putText(annotated_image, label, 
                   (x + 5, y - 5), 
                   font, font_scale, (255, 255, 255), thickness)
    
    return annotated_image

def image_to_base64(image: np.ndarray) -> str:
    """将OpenCV图像转换为base64字符串"""
    _, buffer = cv2.imencode('.jpg', image)
    image_base64 = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{image_base64}"

# 添加请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    # 记录API访问日志
    log_api_access(
        method=request.method,
        path=str(request.url.path),
        status_code=response.status_code,
        response_time=process_time
    )
    
    return response

@app.on_event("startup")
async def startup_event():
    """应用启动时初始化检测器"""
    global detector
    try:
        logger.info("🚀 正在启动目标检测服务...")
        settings.validate_model_path()
        detector = YOLODetector(
            model_path=settings.MODEL_PATH
        )
        logger.info(f"🤖 YOLO检测器初始化成功: {settings.MODEL_PATH}")
        logger.info(f"⚙️ 置信度阈值: {settings.CONFIDENCE_THRESHOLD}")
        logger.info(f"⚙️ IOU阈值: {settings.IOU_THRESHOLD}")
        logger.info("📊 导出功能已启用")
        logger.info("✅ 服务启动完成!")
    except Exception as e:
        logger.error(f"❌ 检测器初始化失败: {str(e)}")
        raise

def create_error_response(error_type: str, message: str, detail: str = None) -> JSONResponse:
    """创建统一的错误响应"""
    logger.error(f"API错误 - {error_type}: {message}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error=error_type,
            message=message,
            detail=detail
        ).dict()
    )

@app.get("/")
async def home():
    """主页 - 返回网页界面"""
    logger.info("📱 访问主页")
    html_file = Path(__file__).parent / "static" / "index.html"
    if html_file.exists():
        return FileResponse(html_file)
    else:
        return {
            "message": f"Welcome to {settings.PROJECT_NAME}",
            "version": settings.VERSION,
            "docs": "/docs",
            "note": "网页界面文件未找到，请访问 /docs 查看API文档"
        }

@app.get("/api", response_model=dict)
async def api_info():
    """API信息路径"""
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "version": settings.VERSION,
        "docs": "/docs"
    }

@app.post("/detect", response_model=DetectionResponse)
async def detect_objects(file: UploadFile = File(...), model: str = Form("YOLOv11n.onnx")):
    """
    上传图片进行目标检测
    """
    start_time = time.time()
    
    # 验证文件格式
    file_ext = Path(file.filename).suffix.lower()
    
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        logger.warning(f"❌ 不支持的文件格式: {file_ext}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format. Allowed formats: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )
    
    # 验证文件大小
    contents = await file.read()
    file_size = len(contents)
    
    if file_size > settings.MAX_FILE_SIZE:
        logger.warning(f"❌ 文件过大: {file_size} bytes > {settings.MAX_FILE_SIZE} bytes")
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE} bytes"
        )
    
    try:
        logger.info(f"🔍 开始检测图片: {file.filename} ({file_size} bytes)")
        
        # 读取图片文件
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            logger.error("❌ 图片解码失败")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to decode image"
            )
        
        logger.info(f"📏 图片尺寸: {image.shape[1]}x{image.shape[0]}")
        
        # 根据选择的模型创建检测器
        model_path = f"models/{model}"
        logger.info(f"🔍 使用模型: {model_path}")
        
        # 创建检测器实例
        current_detector = YOLODetector(model_path)
        
        # 执行检测
        raw_results = current_detector.detect(image)
        logger.info(f"🔍 原始检测结果: {len(raw_results)} 个对象")
        
        # 转换为响应模型
        detection_results = []
        for result in raw_results:
            detection_results.append(DetectionResult(
                class_name=result["class"],
                confidence=result["confidence"],
                box=result["box"]
            ))
        
        # 生成带标注的图片
        annotated_image_base64 = None
        
        if raw_results:  # 如果有检测结果，生成标注图片
            logger.info("🎨 开始生成标注图片...")
            annotated_image = draw_detections(image, raw_results)
            annotated_image_base64 = image_to_base64(annotated_image)
            logger.info(f"✅ 标注图片生成完成: {len(annotated_image_base64)} 字符")
        else:
            logger.info("⚠️ 没有检测结果，跳过标注图片生成")
        
        process_time = time.time() - start_time
        logger.info(f"✅ 检测完成: 发现 {len(detection_results)} 个对象, 耗时 {process_time:.3f}s")
        
        # 返回DetectionResponse模型
        response = DetectionResponse(
            success=True,
            results=detection_results,
            message=f"Detected {len(detection_results)} objects",
            annotated_image=annotated_image_base64
        )
        
        logger.info(f"📤 返回响应: success={response.success}, results={len(response.results)}, annotated_image={'已生成' if response.annotated_image else '无'}")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        process_time = time.time() - start_time
        logger.error(f"❌ 图片检测失败: {str(e)} (耗时 {process_time:.3f}s)")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing image: {str(e)}"
        )

@app.post("/export/excel")
async def export_excel(data: ExportData):
    """导出检测结果为Excel格式"""
    try:
        logger.info(f"📈 导出Excel: {data.filename}, {len(data.results)} 个结果")
        
        # 转换数据格式
        export_data = {
            "filename": data.filename,
            "timestamp": data.timestamp,
            "results": [result.dict() if hasattr(result, 'dict') else result for result in data.results]
        }
        
        # 生成Excel文件
        excel_buffer = exporter.export_to_excel(export_data)
        
        # 返回文件
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"detection_results_{timestamp}.xlsx"
        
        logger.info(f"✅ Excel导出成功: {filename}")
        
        return StreamingResponse(
            excel_buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        logger.error(f"❌ Excel导出失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(e)}"
        )

@app.post("/export/html")
async def export_html(data: ExportData):
    """导出检测结果为HTML格式"""
    try:
        logger.info(f"🌐 导出HTML: {data.filename}, {len(data.results)} 个结果")
        
        # 转换数据格式
        export_data = {
            "filename": data.filename,
            "timestamp": data.timestamp,
            "results": [result.dict() if hasattr(result, 'dict') else result for result in data.results]
        }
        
        # 生成HTML内容
        html_content = exporter.export_to_html(export_data)
        
        # 返回文件
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"detection_results_{timestamp}.html"
        
        logger.info(f"✅ HTML导出成功: {filename}")
        
        return StreamingResponse(
            iter([html_content.encode('utf-8')]),
            media_type="text/html",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        logger.error(f"❌ HTML导出失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(e)}"
        )

@app.post("/report", response_class=HTMLResponse)
async def generate_report(data: ExportData):
    """生成在线查看的详细报告"""
    try:
        logger.info(f"📋 生成在线报告: {data.filename}, {len(data.results)} 个结果")
        
        # 转换数据格式
        export_data = {
            "filename": data.filename,
            "timestamp": data.timestamp,
            "results": [result.dict() if hasattr(result, 'dict') else result for result in data.results]
        }
        
        # 生成HTML报告
        html_content = exporter.generate_detailed_report(export_data)
        
        logger.info("✅ 在线报告生成成功")
        
        return HTMLResponse(content=html_content)
        
    except Exception as e:
        logger.error(f"❌ 报告生成失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}"
        )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查接口"""
    logger.info("🩺 健康检查")
    return HealthResponse(
        status="healthy",
        version=settings.VERSION,
        model_loaded=detector is not None
    )

@app.get("/info")
async def get_info():
    """获取API信息"""
    logger.info("ℹ️ 获取API信息")
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "model_path": settings.MODEL_PATH,
        "confidence_threshold": settings.CONFIDENCE_THRESHOLD,
        "iou_threshold": settings.IOU_THRESHOLD,
        "max_file_size": settings.MAX_FILE_SIZE,
        "allowed_extensions": list(settings.ALLOWED_EXTENSIONS),
        "features": [
            "Object Detection",
            "Excel Export",
            "HTML Export", 
            "Online Reports",
            "Logging System"
        ]
    } 