# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: customer_flow.py
@time: 2026-03-04
"""
from typing import Dict, Any, List

from pydantic import BaseModel

from page_objects.管理端.主菜单.管理端主页 import 管理端主页
from page_objects.管理端.客户模块.客户列表页 import 客户列表页
from page_objects.管理端.客户模块.编辑客户页 import 编辑客户页
from page_objects.管理端.登录模块.管理端登录页 import 管理端登录页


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


class CustomerFlow:
    """客户管理业务流程封装"""

    def __init__(self, page):
        self.page = page
        self.login_page = 管理端登录页(page)
        self.home_page = 管理端主页(page)
        self.customer_list_page = 客户列表页(page)
        self.edit_customer_page = 编辑客户页(page)

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """
        登录管理端
        :return: dict, 包含 success 和 message 字段
        """
        try:
            self.login_page.登录管理端(username, password)
            is_on_home = self.home_page.验证在主页()
            return {
                "success": is_on_home,
                "message": "登录成功" if is_on_home else "登录后未在主页"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"登录失败: {str(e)}"
            }

    def enter_customer_module(self) -> Dict[str, Any]:
        """
        进入客户模块
        :return: dict, 包含 success 和 message 字段
        """
        try:
            self.home_page.点击客户菜单()
            is_on_list = self.customer_list_page.验证在客户列表页()
            return {
                "success": is_on_list,
                "message": "进入客户模块成功" if is_on_list else "未在客户列表页"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"进入客户模块失败: {str(e)}"
            }

    def create_customer(self, customer_info: Dict[str, Any]) -> CreateCustomerResult:
        """
        新增客户完整流程
        :param customer_info: dict, 包含客户所有信息
        :return: CreateCustomerResult
        """
        try:
            # 点击新增按钮
            self.customer_list_page.点击新增按钮()

            # 填写基本信息
            self.edit_customer_page.填写客户基本信息(
                customer_info["姓名"],
                customer_info["手机号"],
                customer_info["生日"],
                customer_info["来源"]
            )

            # 选择性别
            if "性别" in customer_info:
                self.edit_customer_page.选择性别(customer_info["性别"])

            # 选择家人知情情况
            if "家人知情" in customer_info:
                self.edit_customer_page.选择家人知情(customer_info["家人知情"])

            # 选择家人支持情况
            if "家人支持" in customer_info:
                self.edit_customer_page.选择家人支持(customer_info["家人支持"])

            # 选择员工
            self.edit_customer_page.选择员工("主跟员工", customer_info["主跟员工"])
            self.edit_customer_page.选择员工("跟进销售", customer_info["跟进销售"])
            self.edit_customer_page.选择员工("跟进服务", customer_info["跟进服务"])

            # 填写备注
            if "备注" in customer_info:
                self.edit_customer_page.填写备注(customer_info["备注"])

            # 保存
            self.edit_customer_page.点击保存()

            return CreateCustomerResult(
                success=True,
                message="客户新增成功",
                customer_name=customer_info["姓名"],
                customer_phone=customer_info["手机号"]
            )
        except Exception as e:
            return CreateCustomerResult(
                success=False,
                message=f"客户新增失败：{str(e)}",
                customer_name=customer_info.get("姓名", ""),
                customer_phone=customer_info.get("手机号", "")
            )

    def edit_customer(self, customer_name: str, edit_info: Dict[str, Any]) -> EditCustomerResult:
        """
        编辑客户完整流程
        :param customer_name: 要编辑的客户姓名
        :param edit_info: dict, 包含要修改的信息
        :return: EditCustomerResult
        """
        try:
            # 点击编辑按钮
            self.customer_list_page.点击编辑客户(customer_name)

            # 修改姓名
            if "新姓名" in edit_info:
                self.edit_customer_page.姓名输入.fill(edit_info["新姓名"])

            # 修改手机号
            if "新手机号" in edit_info:
                self.edit_customer_page.手机号输入.fill(edit_info["新手机号"])

            # 修改备注
            if "新备注" in edit_info:
                self.edit_customer_page.填写备注(edit_info["新备注"])

            # 保存
            self.edit_customer_page.点击保存()

            return EditCustomerResult(
                success=True,
                message="客户编辑成功",
                old_name=customer_name,
                new_name=edit_info.get("新姓名", customer_name),
                new_phone=edit_info.get("新手机号", "")
            )
        except Exception as e:
            return EditCustomerResult(
                success=False,
                message=f"客户编辑失败：{str(e)}",
                old_name=customer_name,
                new_name=edit_info.get("新姓名", ""),
                new_phone=edit_info.get("新手机号", "")
            )

    def search_customer(self, search_conditions: Dict[str, Any]) -> SearchCustomerResult:
        """
        查询客户流程
        :param search_conditions: dict, 包含查询条件
        :return: SearchCustomerResult
        """
        try:
            # 输入关键字
            if "关键字" in search_conditions:
                self.customer_list_page.输入关键字(search_conditions["关键字"])

            # 选择会员级别
            if "会员级别" in search_conditions:
                self.customer_list_page.选择会员级别(search_conditions["会员级别"])

            # 选择客户状态
            if "客户状态" in search_conditions:
                self.customer_list_page.选择客户状态(search_conditions["客户状态"])

            # 点击查询 -- 管理端不需要点查询都可以发起查询 --注释260305
            # self.customer_list_page.点击查询()

            # 获取查询结果
            customer_list = self.customer_list_page.获取客户列表数据()
            customer_count = len(customer_list)

            return SearchCustomerResult(
                success=True,
                message="查询成功",
                customer_list=customer_list,
                customer_count=customer_count,
                search_conditions=search_conditions

            )
        except Exception as e:
            return SearchCustomerResult(
                success=False,
                message=f"查询失败：{str(e)}",
                customer_list=[],
                customer_count=0,
                search_conditions=search_conditions,
                last_page_number=0
            )

    def reset_search(self) -> Dict[str, Any]:
        """重置查询条件"""
        try:
            self.customer_list_page.点击重置()
            return {"success": True, "message": "重置成功"}
        except Exception as e:
            return {"success": False, "message": f"重置失败：{str(e)}"}

    def get_last_page_number(self) -> Dict[str, Any]:
        """重置查询条件并再次查询"""
        try:
            # 获取列表的末页数
            last_page_number = self.customer_list_page.获取列表的末页数()
            return {"success": True, "message": "获取列表的末页数:成功", "last_page_number": last_page_number}
        except Exception as e:
            return {"success": False, "message": f"获取列表的末页数失败：{str(e)}", "last_page_number": 0}

    def check_customer_exists(self, customer_name: str) -> Dict[str, Any]:
        """检查客户是否存在"""
        exists = self.customer_list_page.客户是否存在(customer_name)
        return {
            "success": True,
            "exists": exists,
            "customer_name": customer_name
        }
