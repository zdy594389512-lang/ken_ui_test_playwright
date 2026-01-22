# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: constants.py
@time: 2026-01-12 09:50
"""

import time
from pathlib import Path

# 根路径
base_dir = Path(__file__).parent.parent

# allure结果数据路径
allure_results_dir = base_dir / "output/reports/allure-results"

# 测试报告路径
allure_report_dir = base_dir / "output/reports/allure-report"

# 环境数据目录
env_data_dir = base_dir / "datas/env_data"

# 案例数据目录
case_data_dir = base_dir / "datas/test_data"
