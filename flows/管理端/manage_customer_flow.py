# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: manage_customer_flow.py
@time: 2026-03-04
"""
from typing import Dict, Any

import allure

from config import logger
from dto_and_enum.管理端.custom_dto import CreateCustomerResult, EditCustomerResult, SearchCustomerResult
from page_objects.管理端.客户模块.管理端_客户列表页 import 客户列表页
from page_objects.管理端.客户模块.管理端_编辑客户页 import 编辑客户页
from utils.common_utils import now_time


class CustomerFlow:
    """客户管理业务流程封装"""

    def __init__(self, page):
        self.page = page
        self.customer_list_page = 客户列表页(page)
        self.edit_customer_page = 编辑客户页(page)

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

            # 选择门店
            if "门店" in customer_info:
                self.edit_customer_page.选择门店(customer_info["门店"])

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

            self.edit_customer_page.等待页面稳定()

            return CreateCustomerResult(
                success=True,
                message="客户新增成功",
                customer_name=customer_info["姓名"],
                customer_phone=customer_info["手机号"]
            )
        except Exception as e:
            # raise AssertionError(f"客户新增失败-操作异常: {e}") from e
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
            edit_info["新备注"] = edit_info["新备注"] + " - " + now_time()

            # 点击客户列表中，第1行的编辑按钮
            self.customer_list_page.点击编辑按钮(0)

            # 修改姓名
            if "新姓名" in edit_info:
                self.edit_customer_page.姓名输入.fill(edit_info["新姓名"])
                self.edit_customer_page.等待页面稳定()
                logger.info(f"修改了客户姓名为: {edit_info['新姓名']}")

            # 修改手机号
            if "新手机号" in edit_info:
                self.edit_customer_page.手机号输入.fill(edit_info["新手机号"])
                self.edit_customer_page.等待页面稳定()
                logger.info(f"修改了客户手机号为: {edit_info['新手机号']}")

            # 修改备注
            if "新备注" in edit_info:
                self.edit_customer_page.填写备注(edit_info["新备注"])
                self.edit_customer_page.等待页面稳定()
                logger.info(f"修改了客户备注为: {edit_info['新备注']}")

            # 保存
            self.edit_customer_page.点击保存()
            self.edit_customer_page.等待页面稳定()

            return EditCustomerResult(
                success=True,
                message="客户编辑成功",
                old_name=customer_name,
                new_name=edit_info.get("新姓名"),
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

            # 点击查询
            self.customer_list_page.点击查询()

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

    def delete_customer(self, keyword: str) -> Dict[str, Any]:
        """
        删除客户
        :param keyword: 搜索关键字（手机号或姓名）
        :return: dict, 包含 success、message 字段
        """
        try:
            with allure.step(f"搜索客户: {keyword}"):
                # 搜索客户
                search_result = self.search_customer({"关键字": keyword})
                if not search_result.success:
                    return {
                        "success": False,
                        "message": f"搜索客户失败: {search_result.message}"
                    }

                # 检查是否有匹配的客户
                if search_result.customer_count == 0:
                    return {
                        "success": False,
                        "message": f"未找到关键字 '{keyword}' 的客户"
                    }

                # 获取第一条记录的客户信息
                target_customer = search_result.customer_list[0]
                customer_name = target_customer.get("姓名", "")
                customer_phone = target_customer.get("电话", "")

                allure.attach(
                    f"客户姓名: {customer_name}\n"
                    f"客户电话: {customer_phone}",
                    "待删除客户信息"
                )

            with allure.step("点击删除按钮"):
                # 点击第一条记录的删除按钮
                self.customer_list_page.点击删除按钮(0)

            with allure.step("确认删除"):
                # 确认删除对话框
                self.customer_list_page.确认删除对话框()

            with allure.step("验证删除成功"):
                # 再次搜索验证是否已删除
                search_result = self.search_customer({"关键字": keyword})
                if search_result.customer_count > 0:
                    return {
                        "success": False,
                        "message": f"删除后仍能搜索到客户，删除可能失败"
                    }

                return {
                    "success": True,
                    "message": f"客户 '{customer_name}' 删除成功",
                    "deleted_customer": {
                        "姓名": customer_name,
                        "电话": customer_phone
                    }
                }

        except Exception as e:
            return {
                "success": False,
                "message": f"删除客户失败: {str(e)}"
            }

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
