import logging
import json
import sys

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(
            '{"time": "%(asctime)s", "level": "%(levelname)s", "name": "%(name)s", "msg": %(message)s}'
        ))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger

def structured_log(logger: logging.Logger, level: str, msg: str, **kwargs):
    payload = json.dumps({"message": msg, **kwargs})
    getattr(logger, level)(payload)
