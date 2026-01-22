# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_with_excel.py
@time: 2026-01-12 21:28
"""
import allure

from config import case_data_dir
from driver.gen_test_dynamic import run_step
from utils.excel_utils import excel_to_test_plan_dto

excel = case_data_dir / 'test_cases.xlsx'

test_plan_dtos = excel_to_test_plan_dto(excel)
print(test_plan_dtos)

for test_plan_dto in test_plan_dtos:
    test_plan_name = test_plan_dto.test_plan_name
    cls_name = f"Test{test_plan_name.replace('-', '_')}"


    class Meta(type):
        def __new__(mcs, name, bases, attrs):
            for idx, test_case in enumerate(test_plan_dto.cases):
                def _test(self, page, case=test_case):  # 使用page参数适配Playwright
                    # 使用案例标题作为allure标题
                    allure.dynamic.title(case.case_title)

                    # 执行测试步骤
                    for step in case.steps:
                        # 调用执行步骤的方法，传入page对象和步骤信息
                        run_step(page, step)

                # 动态创建测试方法
                attrs[f"test_{idx:03d}_{test_case.case_title}"] = _test
            return type.__new__(mcs, name, bases, attrs)


    # 创建测试类
    test_class = Meta(cls_name, (), {"__module__": __name__})
    decorated_class = allure.feature(test_plan_name)(test_class)
    globals()[cls_name] = decorated_class
