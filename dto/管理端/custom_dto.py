# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: custom_dto.py
@time: 2026-03-06 10:50
"""
from typing import Dict, Any, List

from pydantic import BaseModel

class CreateCustomerResult(BaseModel):
    """新增客户结果"""
    success: bool
    message: str
    customer_name: str
    customer_phone: str


class EditCustomerResult(BaseModel):
    """编辑客户结果"""
    success: bool
    message: str
    old_name: str
    new_name: str
    new_phone: str


class SearchCustomerResult(BaseModel):
    """查询客户结果"""
    success: bool
    message: str
    customer_list: List[Dict[str, str]]
    customer_count: int
    search_conditions: Dict[str, Any]
    # last_page_number: int
