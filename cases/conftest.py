# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: conftest.py
@time: 2026-01-12 10:31
"""
import os

import pytest
from playwright.sync_api import sync_playwright

from driver.page_manager import PageManager


@pytest.fixture(scope="session")
def context():
    with sync_playwright() as playwright:
        # 默认本地运行，环境变量RUN_MODE=remote时连接远程浏览器
        run_mode = os.getenv('RUN_MODE', 'local')
        if run_mode == 'local':
            browser = playwright.chromium.launch(headless=False)
        else:
            ws = "ws://192.168.2.203:3000"
            browser = playwright.chromium.connect(ws)

        # 创建一个新的无痕上下文
        context = browser.new_context()
        context.grant_permissions(
            ['clipboard-read', 'clipboard-write', 'microphone'])
        yield context
        browser.close()


@pytest.fixture
def playwright_pages(context):
    # POM案例用这个方便
    new_page = context.new_page()
    yield PageManager(new_page)
    new_page.close()


@pytest.fixture
def page(context):
    # 给excel的案例用
    new_page = context.new_page()
    yield new_page
    new_page.close()
