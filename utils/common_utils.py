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

import yaml


def now_time(file_name=False):
    if not file_name:
        format_str = '%Y-%m-%d %H:%M:%S'
    else:
        format_str = '%Y_%m_%d--%H_%M_%S'
    return time.strftime(format_str, time.localtime(time.time()))


def now_timestramp():
    return datetime.now()


def get_env_from_pytest_ini():
    """获取环境设定"""
    import argparse
    import configparser
    from pathlib import Path

    # 从pytest参数解析env值
    config_path = Path(__file__).parent.parent / "pytest.ini"
    if not config_path.exists():
        raise FileNotFoundError(config_path)

    config = configparser.ConfigParser()
    config.read(config_path, encoding='utf-8')

    if 'pytest' in config and 'addopts' in config['pytest']:
        addopts = config['pytest']['addopts']
        # 将addopts转换为参数列表
        import shlex
        args = shlex.split(addopts)

        # 创建参数解析器
        parser = argparse.ArgumentParser()
        parser.add_argument('--env', default='test')

        # 解析参数
        parsed_args, _ = parser.parse_known_args(args)
        return parsed_args.env
    else:
        return 'test'


def load_yaml(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"yaml文件不存在: {file_path}")
    with open(file_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f) or {}
