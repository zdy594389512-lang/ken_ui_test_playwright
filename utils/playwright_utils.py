# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: playwright_utils.py
@time: 2026-01-19 09:59
"""
import os
import tempfile
from pathlib import Path

import allure
from playwright.sync_api import Locator
from playwright.sync_api import Page

from config import logger
from utils.common_utils import now_time


def highlight_shot(loc: Locator) -> bytes:
    if loc is None:
        logger.warning("警告: 定位器为空，跳过高亮截图")
        return

    try:
        # 1. 高亮
        loc.evaluate("element => { element.style.outline = '3px solid #f00'; }")

        # 2. 截图
        png_bytes = loc.page.screenshot(full_page=False)
        # 3. 取消高亮
        loc.evaluate("element => { element.style.outline = ''; }")

        # 4. 写 Allure
        allure.attach(
            png_bytes,
            name=f"步骤高亮_{now_time(file_name=True)}",
            attachment_type=allure.attachment_type.PNG
        )
        logger.info(f"高亮截图: {loc}")
        return png_bytes
    except Exception as e:
        logger.error(f"高亮或截图失败: {e}")
        raise


def snapshot_when_failed(page: Page, failed_info: str):
    png_bytes = page.screenshot(full_page=False)
    allure.attach(
        png_bytes,
        name=failed_info,
        attachment_type=allure.attachment_type.PNG
    )


def video_when_failed(page: Page, failed_info: str):
    run_mode = os.getenv("RUN_MODE", "local")
    logger.info(f"当前运行模式: RUN_MODE={run_mode}")
    if run_mode == "remote":
        with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
            temp_video_path = tmp.name
        page.close()
        page.video.save_as(temp_video_path)
        video_path = Path(temp_video_path)
    else:
        video_path = Path(page.video.path())
        page.context.close()

    if video_path and os.path.exists(video_path) and video_path.stat().st_size > 0:
        try:
            allure.attach.file(video_path, name=failed_info, attachment_type=allure.attachment_type.WEBM)
        except Exception as e:
            logger.error(f"视频附件操作失败 {failed_info}: {e}")
        finally:
            if run_mode == "remote":
                try:
                    video_path.unlink()
                except Exception as e:
                    logger.error(f"清理临时视频失败: {e}")
    else:
        logger.error(f"视频文件不存在或为空 {video_path}")
