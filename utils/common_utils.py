# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: common_utils.py
@time: 2026-01-12 09:56
"""

import time
from datetime import datetime
from typing import Any

from omegaconf import OmegaConf


def now_time(file_name=False):
    if not file_name:
        format_str = '%Y-%m-%d %H:%M:%S'
    else:
        format_str = '%Y_%m_%d--%H_%M_%S'
    return time.strftime(format_str, time.localtime(time.time()))


def now_timestramp():
    return datetime.now()


def omega_load_yaml(yaml_path) -> Any:
    if not yaml_path.exists():
        raise FileNotFoundError(yaml_path)
    return OmegaConf.load(str(yaml_path))
