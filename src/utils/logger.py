import logging 
import sys
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path


def setup_logger(
        name: str = "minirag",
        log_dir: str = "logs",
        level: int = logging.INFO,
) -> logging.Logger:
    
    # Project Logger 
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False # 避免上层重复输出

    # 确保目录存在，如果没有自动创建
    Path(log_dir).mkdir(parents=True, exist_ok=True)

    # 防止重复挂载 Handler (在多次调用此函数时有用)
    if getattr(logger, "_configured", False):
        return logger

    # Format
    log_format = logging.Formatter(
        fmt='%(asctime)s - %(levelname)s - [%(name)s] - %(filename)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Time Rotating File Handler
    file_handler = TimedRotatingFileHandler(
        filename=str(Path(log_dir) / f"{name}.log"),
        when="midnight",     # 每天午夜滚动
        interval=1,
        backupCount=30,      # 保留最近30天
        encoding="utf-8",
        utc=False,
    )

    file_handler.suffix = "%Y-%m-%d"
    file_handler.setFormatter(log_format)
    file_handler.setLevel(level)

    # Console Handler (实时查看)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(log_format)
    console_handler.setLevel(level)

    # 将 Handler 挂载到 Project Logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger._configured = True

    return logger