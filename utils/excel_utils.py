# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: excel_utils.py
@time: 2026-01-19 12:05
"""
from pathlib import Path
from typing import Dict
from typing import List

import pandas as pd

from dto_and_enum.excel_case_dto import TestCase, TestStep, TestPlan

group_by_column_name = '案例标题'

ExcelTestPlan = Dict[str, List[dict]]  # {sheet名: [用例列表]}


def load_excel_test_plan(file: str) -> ExcelTestPlan:
    file = Path(file)
    if not file.exists():
        raise FileNotFoundError(file)

    plan = {}
    xls = pd.ExcelFile(file)
    for sheet in xls.sheet_names:
        # 去掉空行
        df = xls.parse(sheet).dropna(how='all')
        if df.empty:
            continue

        # 首列名要求
        if df.columns[0] != group_by_column_name:
            raise ValueError(f"Sheet[{sheet}] 首列必须是 {group_by_column_name}")

        # 将 nan 值替换为空字符串
        df = df.fillna('')

        cases = []
        for cn, grp in df.groupby(group_by_column_name, sort=False):
            steps = grp.to_dict(orient='records')
            cases.append({
                'case_title': cn,
                'case_steps': steps
            })
        plan[sheet] = cases
    return plan


def excel_to_test_plan_dto(excel_file_path: str) -> List[TestPlan]:
    test_plan_data = load_excel_test_plan(excel_file_path)

    test_plan_dtos = []

    for sheet_name, cases_data in test_plan_data.items():
        # 转换每个用例
        test_cases = []
        for case_data in cases_data:
            # 创建TestStep对象列表
            steps = [
                TestStep(
                    case_step_name=step.get('案例步骤', ''),
                    locator=step.get('定位', ''),
                    action=step.get('操作', ''),
                    argument=step.get('附加参数', '') if step.get('附加参数', '') else None,
                    screenshot=step.get('是否截图', '')
                )
                for step in case_data['case_steps']
            ]

            # 创建TestCase对象
            test_case = TestCase(
                case_title=case_data['case_title'],
                steps=steps
            )
            test_cases.append(test_case)

        test_plan_dtos.append(TestPlan(test_plan_name=sheet_name, cases=test_cases))

    return test_plan_dtos
