# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: settings.py
@time: 2026-01-12 09:49
"""
import os

from .constants import env_data_dir, case_data_dir
from utils.common_utils import omega_load_yaml


class Config:
    _instance = None
    env_data = None
    current_env: str = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        cls._instance.init()
        return cls._instance

    def init(self):
        """
        初始化配置，读取环境变量 和 各种yaml文件
        """

        if self.env_data is not None:
            return

        env = os.getenv('ENV', 'uat')
        self.current_env = env

        print(f"当前环境: {env}")

        # 按环境，读取业务数据
        self.env_data = omega_load_yaml(env_data_dir / f"{env}_env_data.yaml")

        # 管理端的测试数据
        self.test_data_manage = omega_load_yaml(case_data_dir / f"{env}_test_data_manage.yaml")

        # 人端的测试数据
        self.test_data_emp = omega_load_yaml(case_data_dir / f"{env}_test_data_emp.yaml")

        # 店端的测试数据
        self.test_data_shop = omega_load_yaml(case_data_dir / f"{env}_test_data_shop.yaml")


config = Config()
