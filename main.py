# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: main.py
@time: 2026-01-20 09:10
"""
import os
import subprocess
import sys

import pytest
import shutil
from loguru import logger
from pytest import ExitCode

from config import allure_report_dir, allure_results_dir, base_dir, playwright_videos_dir
from utils.common_utils import now_timestramp, now_time
from utils.wework_msg_robot import WeworkMsgRobot, read_test_status_from_file


def _run_pytest(pytest_args):
    """运行pytest测试"""
    try:
        logger.info(f"开始执行pytest，参数: {pytest_args}")
        exit_code = pytest.main(pytest_args)

        match exit_code:
            case ExitCode.OK:
                logger.info("✅ pytest测试全部通过")
            case ExitCode.TESTS_FAILED:
                logger.warning("⚠️ pytest测试执行结束，部分用例失败")
            case ExitCode.INTERRUPTED:
                logger.warning("⚠️ pytest测试执行，被用户手动中断")
            case ExitCode.INTERNAL_ERROR:
                logger.error("❌ pytest测试过程中，发生内部错误")
            case ExitCode.USAGE_ERROR:
                logger.error("❌ pytest接收到非法的命令行参数")
            case ExitCode.NO_TESTS_COLLECTED:
                logger.warning("⚠️ pytest未收集到任何测试用例")
            case _:
                logger.error(f"Unknown exit code: {exit_code}")

        return exit_code
    except Exception as e:
        logger.error(f"❌ 执行pytest时发生严重异常: {e}", exc_info=True)
        return -1


def _generate_allure_report(allure_results_dir, allure_report_dir):
    """生成allure报告"""
    logger.info("开始生成allure报告...")
    try:
        # 确保allure命令路径在windows下能被正确找到
        shell_flag = sys.platform == "win32"
        allure_cmd = [
            "allure", "generate",
            str(allure_results_dir),
            "-o", str(allure_report_dir),
            "--clean"
        ]
        logger.info(f"执行命令: {' '.join(allure_cmd)}")
        subprocess.run(
            allure_cmd,
            capture_output=True,
            text=True,
            check=True,
            shell=shell_flag,
            encoding='utf-8'
        )
        logger.info("✅ allure报告生成成功")
        logger.info(f"Allure报告位于: {allure_report_dir}")
        return True
    except FileNotFoundError:
        logger.error("❌ allure命令未找到，请确认Allure已安装并配置到系统PATH。")
        return False
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ allure报告生成失败: {e.stderr}", exc_info=True)
        return False


def _cleanup_videos_dir():
    """清理录屏文件夹"""
    try:
        if playwright_videos_dir.exists():
            shutil.rmtree(playwright_videos_dir)
        else:
            logger.info(f"录屏文件夹不存在，无需清理: {playwright_videos_dir}")
    except Exception as e:
        logger.warning(f"⚠️ 删除录屏文件夹时出错: {e}")


def main():
    logger.info("=" * 20 + " 开始测试 " + "=" * 20)

    # 清空 allure results ，以在jenkins中保留最新构建的报告，后续稳定后，可以注释掉这行代码，放开jenkins趋势图的显示
    if allure_results_dir.exists():
        shutil.rmtree(allure_results_dir)
    allure_results_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"已清空并重建 allure results 目录: {allure_results_dir}")

    worker_num = 4 if os.getenv("RUN_MODE", "local") == "local" else 2
    pytest_args = [
        f"-n={str(worker_num)}"
    ]
    exit_code = _run_pytest(pytest_args)

    if exit_code in [ExitCode.OK, ExitCode.TESTS_FAILED]:
        _generate_allure_report(allure_results_dir, allure_report_dir)


def run():
    # 开始测试
    begin_time = now_time()
    start_time = now_timestramp()

    # 主业务
    main()

    # 从环境变量NOTIFY，决定通知哪个群
    webhook_type = os.getenv('NOTIFY', 'debug')

    webhook_key_debug = "ffbd3259-d459-46dc-9bf8-ab6b3f097200"
    webhook_key_test_team = "50f31171-026a-437c-b726-a1cfc83087e5"

    # 选择webhook key
    webhook_key = webhook_key_debug if webhook_type == 'debug' else webhook_key_test_team
    robot = WeworkMsgRobot(webhook_key)

    status_file_path = base_dir / 'pytest_hook' / 'status.txt'
    test_results = read_test_status_from_file(status_file_path)

    robot.set_test_report_data(
        report_title="赋能版-UI自动化-测试报告",
        begin_time=begin_time,
        runtime=test_results.get('TEST_DURATION', 0),
        test_result_dict=test_results,
        report_link="http://192.168.2.203:8080/jenkins/job/ui_test_uat_playwright/allure/#behaviors"
    )
    robot.send()

    # 结束测试
    end_time = now_timestramp()
    logger.info("脚本运行时间：{}".format(end_time - start_time))

    # 删除录屏文件夹
    _cleanup_videos_dir()


if __name__ == "__main__":
    run()
