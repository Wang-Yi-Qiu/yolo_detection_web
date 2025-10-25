#!/usr/bin/env python3
"""
API服务器启动脚本
"""
import uvicorn
from app.config import settings

if __name__ == "__main__":
    print(f"🚀 启动 {settings.PROJECT_NAME} v{settings.VERSION}")
    print(f"📡 服务地址: http://{settings.HOST}:{settings.PORT}")
    print(f"📚 API文档: http://{settings.HOST}:{settings.PORT}/docs")
    print(f"🔧 调试模式: {settings.DEBUG}")
    print("-" * 50)
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        access_log=True,
        log_level=settings.LOG_LEVEL.lower()
    ) 