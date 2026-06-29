import logging
from pathlib import Path

def get_logger(name: str = "Framework") -> logging.Logger:
    logger = logging.getLogger(name)
    # Avoid duplicate handlers if logger is already initialized
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)
    
    # Create logs directory under TestResults
    base_dir = Path(__file__).parent.parent.parent
    logs_dir = base_dir / "TestResults" / "Logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    # Formatter configuration
    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s")
    
    # Console Handler (logs INFO and higher to console)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # File Handler (logs everything down to DEBUG to a file)
    file_handler = logging.FileHandler(logs_dir / "execution.log", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger

logger = get_logger()
