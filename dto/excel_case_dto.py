# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: excel_case_dto.py
@time: 2026-01-19 09:13
"""

from typing import List, Optional
import inspect

from pydantic import BaseModel, Field, field_validator

from driver.base_page import BasePage


class TestStep(BaseModel):
    # 案例步骤
    case_step_name: str
    # 定位
    locator: str
    # 操作
    action: str
    # 附加参数
    argument: Optional[str] = None
    # 是否截图
    screenshot: str = Field(default="N")

    @field_validator('action')
    def validate_action(cls, v):
        # allowed = {'click', 'fill', 'check', 'select', 'exist', 'visible', 'not_visible', 'contain_text'}
        allowed = set()
        for base_class in inspect.getmro(BasePage):
            for name, method in inspect.getmembers(base_class, predicate=inspect.isfunction):
                if not name.startswith('_') and name != 'do':
                    allowed.add(name)

        if v not in allowed:
            raise ValueError(f'操作： {v} 还不支持！')
        return v

    @field_validator('screenshot', mode='before')
    def validate_screenshot(cls, v: str):
        if not v or v.strip() == "":
            return "N"
        if v.upper() not in ["Y", "N"]:
            raise ValueError("步骤截图字段取值应是： 'Y' 或者 'N'")
        return v.upper()


class TestCase(BaseModel):
    case_title: str  # 案例标题(首列)
    steps: List[TestStep]


class TestPlan(BaseModel):
    test_plan_name: str  # sheet名
    cases: List[TestCase]
