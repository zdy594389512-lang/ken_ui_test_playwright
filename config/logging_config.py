# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: logging_config.py
@time: 2026-01-12 09:52
"""

import sys

from loguru import logger

from .constants import base_dir


def _init_loguru():
    logger.remove()
    log_dir = base_dir / 'output' / 'log'
    log_dir.mkdir(parents=True, exist_ok=True)
    log_format = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    logger.add(
        log_dir / "全局.log",
        rotation="10 MB",
        retention="7 days",
        level="INFO",
        format=log_format,
        encoding="utf-8",
        enqueue=True
    )

    logger.add(sys.__stderr__, level="INFO", colorize=True, format=log_format)
    return logger


logger = _init_loguru()
