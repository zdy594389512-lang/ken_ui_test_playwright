# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: recorded_script_to_excel.py
@time: 2026-01-21 11:15
"""
from utils.codegen_to_excel import CodegenToExcel

if __name__ == '__main__':
    tool = CodegenToExcel()

    tool.convert_file(
        script_path="1.py",  # Codegen生成的脚本文件
        output_path='change_to_excel_cases.xlsx',  # 输出Excel文件
        case_title="转换用例",  # 测试用例标题
        screenshot_default="Y"  # 默认截图
    )
