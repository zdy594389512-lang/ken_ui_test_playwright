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


from typing import Dict, List

from pydantic import BaseModel


class CustomerDetailResult(BaseModel):
    """客户详情查看结果"""
    success: bool
    message: str
    customer_name: str = ""
    member_level: str = ""
    customer_status: str = ""


class CustomerAssetResult(BaseModel):
    """客户资产查看结果"""
    success: bool
    message: str
    card_count: int = 0
    account_count: int = 0
    card_list: List[Dict[str, str]] = []
    account_list: List[Dict[str, str]] = []


class CustomerBalanceResult(BaseModel):
    """客户余额查看结果"""
    success: bool
    message: str
    card_balance: str = ""
    recharge_balance: str = ""
    gift_balance: str = ""
    points: str = ""
    coupons: str = ""
