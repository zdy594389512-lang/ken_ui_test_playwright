# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: settings.py
@time: 2026-01-12 09:49
"""

from dto.config_dto import EnvConfig
from utils.common_utils import load_yaml, get_env_from_pytest_ini
from .constants import env_data_dir


class Settings:
    _instance = None
    _env_conf: EnvConfig = None
    _current_env: str = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        cls._instance.init()
        return cls._instance

    def init(self, env: str = None):
        # 构造器：初始化相关业务
        if self._env_conf is not None:
            return

        # 默认从pytest.ini中获取环境
        env = env or get_env_from_pytest_ini()
        self._current_env = env

        # 读环境yaml
        env_data_cfg_path = env_data_dir / f"{env}_env_data.yaml"
        if not env_data_cfg_path.exists():
            raise FileNotFoundError(env_data_cfg_path)
        raw = load_yaml(env_data_cfg_path)

        # 校验
        self._env_conf = EnvConfig.model_validate(raw)

        # 增加time_out
        self.time_out = self._env_conf.time_out

    def biz_info(self, biz_line: str):
        return self._env_conf.biz[biz_line]


settings = Settings()
