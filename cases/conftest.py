# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: conftest.py
@time: 2026-01-12 10:31
"""
import os
import time
from pathlib import Path
from typing import Dict, Any
from typing import List

import allure
import pytest
import traceback

from config import base_dir, logger
from config import config, playwright_videos_dir
from driver.page_manager import PageManager
from utils.allure_info_utils import monitor_page_object_methods
from utils.manage_api_biz_utils import ManageAPIBizUtils
from utils.playwright_utils import snapshot_when_failed, video_when_failed


def pytest_configure(config):
    """设置重试次数"""
    run_mode = os.getenv("RUN_MODE", "local")

    if run_mode == "remote":
        # 远程模式：失败重试2次
        config.option.reruns = 2
        config.option.reruns_delay = 1  # 每次重试间隔1秒
        logger.info(f"远程模式，启用失败重试: 2次")
    else:
        # 本地模式：不重试
        config.option.reruns = 0
        logger.info(f"本地模式，禁用失败重试")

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
    # 打epic
    for idx, item in enumerate(items, 1):
        test_file = Path(item.fspath)
        try:
            rel_path = test_file.relative_to(base_dir)
        except ValueError:
            rel_path = test_file

        if "cases" in str(rel_path) and "excel" in str(rel_path):
            item.add_marker(allure.epic("Excel驱动的案例"))

        if "cases" in str(rel_path) and "店端" in str(rel_path):
            item.add_marker(allure.epic("店端的案例"))

        if "cases" in str(rel_path) and "人端" in str(rel_path):
            item.add_marker(allure.epic("人端的案例"))

        if "cases" in str(rel_path) and "管理端" in str(rel_path):
            item.add_marker(allure.epic("管理端的案例"))

    page_objects_dir = base_dir / "page_objects"
    monitor_page_object_methods(page_objects_dir)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    # 处理各阶段的失败
    if call.when in ("call", "setup", "teardown") and rep.failed:
        logger.info(f"用例失败，准备截图: {item.nodeid}, 阶段: {call.when}")
        logger.info(f"用例失败，可用的funcargs: {list(item.funcargs.keys())}")
        page = None
        try:
            if 'pages_manager' in item.funcargs:
                pages = item.funcargs['pages_manager']
                page = pages.page
                logger.info(f"用例失败，从 pages_manager 获取到 page")
            elif 'page' in item.funcargs:
                page = item.funcargs['page']
                logger.info(f"用例失败，从 funcargs['page'] 直接获取到 page")
            else:
                logger.error(f"用例失败，没有pages_manager和page : 【{item.nodeid}】")
                return

            if page is None:
                logger.info(f"用例失败，尝试从fixture缓存中获取page")
                page = _get_page_from_fixture_cache(item)

            if page is None:
                logger.error(f"用例失败，无法获取 page 对象，无法截图: 【{item.nodeid}】")
                return

            if page.is_closed():
                logger.error(f"用例失败，page 已关闭，无法截图: 【{item.nodeid}】")
                return

            # 截图
            if page is not None:
                snapshot_when_failed(page, failed_info=f"用例失败截图: {item.nodeid}")
                logger.info(f"用例失败，截图成功: {item.nodeid}")
            # 录屏
            if page.video is not None:
                video_when_failed(page, failed_info=f"用例失败录屏: {item.nodeid}")
                logger.info(f"用例失败，录屏成功: {item.nodeid}")
        except Exception as e:
            logger.error(f"Allure附件操作失败 {item.nodeid}: {e}")
            logger.error(f"用例失败，异常详情: {traceback.format_exc()}")
            allure.attach(f"用例失败，异常详情: {traceback.format_exc()}", name="异常详情", attachment_type=allure.attachment_type.TEXT)


@pytest.fixture(scope="session")
def browser_type_launch_args():
    run_mode = os.getenv("RUN_MODE", "local")
    if run_mode == "remote":
        servers = config.env_data.base.playwright_ws
        if not servers:
            raise ValueError("未在yaml配置 playwright_ws 列表")

        worker_id = os.getenv("PYTEST_XDIST_WORKER", "gw0")
        index = int(worker_id.replace("gw", "")) % len(servers)
        ws_endpoint = servers[index]
        logger.info(f"Worker {worker_id} 使用 Playwright Server: {ws_endpoint}")
        return {"ws_endpoint": ws_endpoint}
    else:
        return {"headless": False}


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: Dict[str, Any]) -> Dict[str, Any]:
    os.makedirs(playwright_videos_dir, exist_ok=True)
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
        "locale": "zh-CN",
        "timezone_id": "Asia/Shanghai",
        "permissions": ["clipboard-read", "clipboard-write", "microphone"],
        "record_video_dir": str(playwright_videos_dir),
        "record_video_size": {"width": 1920, "height": 1080},
    }


@pytest.fixture(scope="session")
def browser(playwright, browser_type, browser_type_launch_args):
    if "ws_endpoint" in browser_type_launch_args:
        logger.info("使用 connect 连接远程浏览器")
        return browser_type.connect(browser_type_launch_args["ws_endpoint"])
    else:
        logger.info("ws_endpoint 无效或未设置，使用 launch 启动本地浏览器")
        return browser_type.launch(**browser_type_launch_args)


@pytest.fixture(scope="session", autouse=True)
def before_all():
    # 全部测试开始前执行
    logger.info("所有测试开始前")
    utils = ManageAPIBizUtils()
    # 查询原始的
    raw_agreements_resp = utils.query_consumption_agreements_in_manager()

    if raw_agreements_resp['success']:
        utils.set_agreements_to_disable_in_manager(raw_agreements_resp['raw_content'])
    yield
    # 全部测试结束后执行
    logger.info("所有测试结束后")
    if raw_agreements_resp['success']:
        utils.restore_agreements_to_disable_in_manager(raw_agreements_resp['raw_content'])


@pytest.fixture
def pages_manager(page) -> PageManager:
    # POM模式专用：面对象管理器
    yield PageManager(page)


def _get_page_from_fixture_cache(item):
    """
    当setup阶段失败时，page还未注入到funcargs。。。
    """
    try:
        # 获取fixture缓存
        fixture_manager = item.session._fixturemanager
        fixture_defs = fixture_manager._arg2fixturedefs

        # 尝试获取page fixture
        if 'page' in fixture_defs:
            page_fixture = fixture_defs['page'][0]
            # 检查是否有缓存的实例
            if hasattr(page_fixture, 'cached_result') and page_fixture.cached_result is not None:
                page = page_fixture.cached_result[0]
                logger.info(f"用例失败，从fixture缓存中获取到page")
                return page

        # 尝试从browser_context获取
        if 'browser_context' in item.funcargs:
            context = item.funcargs['browser_context']
            # 获取context中已有的page
            pages = context.pages
            if pages:
                logger.info(f"用例失败，从browser_context.pages中获取到page")
                return pages[0]

        # 尝试从browser获取
        if 'browser' in item.funcargs:
            browser = item.funcargs['browser']
            # 获取browser中所有的context
            contexts = browser.contexts
            if contexts:
                pages = contexts[0].pages
                if pages:
                    logger.info(f"用例失败，从browser.contexts[0].pages中获取到page")
                    return pages[0]

        logger.warning(f"用例失败，无法从fixture缓存中获取page")
        return None

    except Exception as e:
        logger.error(f"用例失败，从fixture缓存获取page时出错: {e}")
        return None