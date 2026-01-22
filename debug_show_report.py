# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: debug_show_report.py
@time: 2026-01-20 09:15
"""



import os
import shutil
import subprocess
from pathlib import Path


def show_allure_report():
    project_root = Path(__file__).parent
    allure_report_dir = project_root / "output" / "reports" / "allure-report"

    if not allure_report_dir.exists():
        print(f"错误: Allure报告目录不存在 - {allure_report_dir}")
        return False

    try:
        os.chdir(allure_report_dir)
        allure_path = shutil.which("allure")
        subprocess.run([allure_path, "open", "."], check=True)
        return True
    except Exception as e:
        print(f"打开报告时发生错误: {e}")
        return False


def clean_output_directory():
    """删除output目录及其所有内容"""
    project_root = Path(__file__).parent
    output_dir = project_root / "output"

    if output_dir.exists():
        try:
            shutil.rmtree(output_dir)
            print(f"成功删除目录: {output_dir}")
            return True
        except Exception as e:
            print(f"删除目录时发生错误: {e}")
            return False
    else:
        print(f"目录不存在: {output_dir}")
        return False


if __name__ == '__main__':
    show_allure_report()
    # clean_output_directory()

