"""
日志配置模块
"""
import logging
import logging.handlers
import os
from pathlib import Path
from datetime import datetime

def setup_logging():
    """设置应用日志配置"""
    
    # 创建logs目录
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # 获取当前日期用于日志文件命名
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # 清除现有的处理器
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # 1. 控制台处理器（彩色输出）
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = ColoredFormatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)
    
    # 2. 通用日志文件处理器（所有级别）
    general_handler = logging.handlers.RotatingFileHandler(
        log_dir / f"app_{today}.log",
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    general_handler.setLevel(logging.INFO)
    general_handler.setFormatter(formatter)
    root_logger.addHandler(general_handler)
    
    # 3. 错误日志文件处理器（仅ERROR级别）
    error_handler = logging.handlers.RotatingFileHandler(
        log_dir / f"error_{today}.log",
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    root_logger.addHandler(error_handler)
    
    # 4. API访问日志处理器
    access_logger = logging.getLogger("access")
    access_handler = logging.handlers.RotatingFileHandler(
        log_dir / f"access_{today}.log",
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    access_formatter = logging.Formatter(
        '%(asctime)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    access_handler.setFormatter(access_formatter)
    access_logger.addHandler(access_handler)
    access_logger.setLevel(logging.INFO)
    access_logger.propagate = False  # 不传播到根日志记录器
    
    # 记录启动信息
    logger = logging.getLogger(__name__)
    logger.info(f"📝 日志系统已初始化")
    logger.info(f"📁 日志目录: {log_dir.absolute()}")
    logger.info(f"📋 通用日志: app_{today}.log")
    logger.info(f"❌ 错误日志: error_{today}.log") 
    logger.info(f"🌐 访问日志: access_{today}.log")

class ColoredFormatter(logging.Formatter):
    """彩色日志格式器"""
    
    # ANSI颜色代码
    COLORS = {
        'DEBUG': '\033[36m',    # 青色
        'INFO': '\033[32m',     # 绿色
        'WARNING': '\033[33m',  # 黄色
        'ERROR': '\033[31m',    # 红色
        'CRITICAL': '\033[35m', # 紫色
    }
    RESET = '\033[0m'

    def format(self, record):
        # 添加颜色
        log_color = self.COLORS.get(record.levelname, self.RESET)
        record.levelname = f"{log_color}{record.levelname}{self.RESET}"
        return super().format(record)

def get_logger(name: str) -> logging.Logger:
    """获取指定名称的日志记录器"""
    return logging.getLogger(name)

def log_api_access(method: str, path: str, status_code: int, response_time: float = None):
    """记录API访问日志"""
    access_logger = logging.getLogger("access")
    
    if response_time:
        message = f"{method} {path} - {status_code} - {response_time:.3f}s"
    else:
        message = f"{method} {path} - {status_code}"
    
    access_logger.info(message) 