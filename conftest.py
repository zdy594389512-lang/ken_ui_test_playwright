# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: conftest.py
@time: 2026-01-12 10:21
"""
import os
import time
from pathlib import Path
from typing import List

import allure

from config import base_dir, logger
from utils.playwright_utils import _snapshot_when_failed


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """收集测试报告summary,并存入status.txt文件中，供Jenkins调用"""
    print("pytest_terminal_summary")
    passed_num = len([i for i in terminalreporter.stats.get('passed', []) if i.when != 'teardown'])
    failed_num = len([i for i in terminalreporter.stats.get('failed', []) if i.when != 'teardown'])
    error_num = len([i for i in terminalreporter.stats.get('error', []) if i.when != 'teardown'])
    skipped_num = len([i for i in terminalreporter.stats.get('skipped', []) if i.when != 'teardown'])
    total_num = passed_num + failed_num + error_num + skipped_num
    test_result = '测试通过' if total_num == passed_num + skipped_num else '测试失败'
    duration = round((time.time() - terminalreporter._sessionstarttime), 2)

    directory_path = './pytest_hook/'
    os.makedirs(os.path.dirname(directory_path), exist_ok=True)
    file_path = os.path.join(directory_path, 'status.txt')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(f'TEST_TOTAL={total_num}\n')
        f.write(f'TEST_PASSED={passed_num}\n')
        f.write(f'TEST_FAILED={failed_num}\n')
        f.write(f'TEST_ERROR={error_num}\n')
        f.write(f'TEST_SKIPPED={skipped_num}\n')
        f.write(f'TEST_DURATION={duration}\n')
        f.write(f'TEST_RESULT={test_result}\n')


def pytest_collection_modifyitems(config, items: List["Item"]) -> None:
    """打epic"""
    for idx, item in enumerate(items, 1):
        test_file = Path(item.fspath)
        try:
            rel_path = test_file.relative_to(base_dir)
        except ValueError:
            rel_path = test_file

        if "cases" in str(rel_path) and "excel" in str(rel_path):
            item.add_marker(allure.epic("Excel驱动的案例"))


def pytest_runtest_makereport(item, call):
    """全局失败截图钩子"""
    # 只在测试失败时执行
    if call.when == 'call' and call.excinfo is not None:
        try:
            # 1. 获取playwright_pages fixture
            if 'playwright_pages' in item.funcargs:
                playwright_pages = item.funcargs['playwright_pages']
                page = playwright_pages.page
                _snapshot_when_failed(page, failed_info=f"测试用例失败: {item.nodeid}")

            # 2. 直接的page fixture
            elif 'page' in item.funcargs:
                page = item.funcargs['page']
                _snapshot_when_failed(page, failed_info=f"测试用例失败: {item.nodeid}")

        except Exception as e:
            logger.error(f"全局截图失败: {e}")