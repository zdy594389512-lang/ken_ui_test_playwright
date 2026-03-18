# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: shop_customer_flow.py
@time: 2026-03-09
"""
from typing import Dict, Any

import allure
from allure_commons.utils import now

from config import logger
from dto_and_enum.管理端.custom_dto import CreateCustomerResult, SearchCustomerResult
from page_objects.店端.主菜单.店端_主页 import 店端主页
from page_objects.店端.客户模块.店端_客户列表页 import 店端客户列表页
from page_objects.店端.客户模块.店端_客户详情页 import 店端客户详情页
from page_objects.店端.客户模块.店端_新建客户页 import 店端新建客户页
from utils.common_utils import now_time
from utils.manage_api_biz_utils import ManageAPIBizUtils


class ShopCustomerFlow:
    """店端客户管理业务流程封装"""

    def __init__(self, page):
        self.page = page
        self.shop_main_page = 店端主页(page)
        self.customer_list_page = 店端客户列表页(page)
        self.create_customer_page = 店端新建客户页(page)
        self.customer_detail_page = 店端客户详情页(page)
        self._manage_api_biz_utils = None

    @property
    def manage_api_biz_utils(self):
        if self._manage_api_biz_utils is None:
            self._manage_api_biz_utils = ManageAPIBizUtils()
        return self._manage_api_biz_utils

    def navigate_to_customer_list(self):
        """导航到客户列表页"""
        with allure.step("导航到客户列表"):
            self.page.get_by_role("menuitem", name="客户").click()
            self.page.wait_for_load_state("networkidle")
            logger.info("已导航到客户列表页")

    def search_customer(self, search_conditions: Dict[str, str]) -> SearchCustomerResult:
        """
        查询客户流程
        :param search_conditions: dict, 包含查询条件，如 {"关键字": "张三", "会员级别": "游客", "客户状态": "活动"}
        :return: SearchCustomerResult
        """
        try:
            # 输入关键字
            if "关键字" in search_conditions:
                self.customer_list_page.输入关键字(search_conditions["关键字"])


            # 点击查询
            self.customer_list_page.点击查询按钮()

            logger.info(f"已点击查询按钮，查询条件: {search_conditions}")

            # 获取查询结果
            customer_list = self.customer_list_page.获取表格数据()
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
        """
        重置搜索条件
        :return: dict, 包含重置结果
        """
        try:
            with allure.step("点击重置按钮"):
                self.customer_list_page.点击重置按钮()

            return {
                "success": True,
                "message": "重置成功"
            }
        except Exception as e:
            logger.error(f"重置搜索失败: {str(e)}")
            return {
                "success": False,
                "message": f"重置失败: {str(e)}"
            }

    def get_last_page_number(self) -> Dict[str, Any]:
        """
        获取末页页码
        :return: dict, 包含末页页码
        """
        try:
            last_page = self.customer_list_page.获取末页页码()
            return {
                "success": True,
                "last_page_number": last_page
            }
        except Exception as e:
            logger.error(f"获取末页页码失败: {str(e)}")
            return {
                "success": False,
                "message": f"获取末页页码失败: {str(e)}"
            }

    def create_customer(self, customer_info: Dict[str, Any]) -> CreateCustomerResult:
        """
        店端新增客户完整流程
        :param customer_info: dict, 包含客户所有信息
        :return: CreateCustomerResult
        """
        try:
            with allure.step("点击新建客户按钮"):
                self.customer_list_page.点击新建客户按钮()

            with allure.step("填写客户基本信息"):
                # 填写姓名
                self.create_customer_page.填写姓名(customer_info["姓名"])

                # 选择性别
                if "性别" in customer_info:
                    self.create_customer_page.选择性别(customer_info["性别"])

                # 填写手机号
                self.create_customer_page.填写手机号(customer_info["手机号"])

                # 选择生日
                birthday_parts = customer_info["生日"].split("-")
                self.create_customer_page.选择公历生日(
                    int(birthday_parts[0]),
                    int(birthday_parts[1]),
                    int(birthday_parts[2])
                )

                # 选择来源
                self.create_customer_page.选择来源(customer_info["来源"])

            with allure.step("填写客户扩展信息"):
                # 选择家人知情情况
                if "家人知情" in customer_info:
                    self.create_customer_page.选择家人知情(customer_info["家人知情"])

                # 选择家人支持情况
                if "家人支持" in customer_info:
                    self.create_customer_page.选择家人支持(customer_info["家人支持"])

            with allure.step("选择员工"):
                # 选择主跟员工
                self.create_customer_page.选择主跟员工(customer_info["主跟员工"])

                # 选择跟进销售
                self.create_customer_page.选择跟进销售(customer_info["跟进销售"])

                # 选择跟进服务
                self.create_customer_page.选择跟进服务(customer_info["跟进服务"])

            with allure.step("填写备注"):
                if "备注" in customer_info:
                    self.create_customer_page.填写备注(customer_info["备注"])

            with allure.step("保存客户信息"):
                self.create_customer_page.点击保存()
                self.create_customer_page.等待页面稳定()

            return CreateCustomerResult(
                success=True,
                message="客户新增成功",
                customer_name=customer_info["姓名"],
                customer_phone=customer_info["手机号"]
            )

        except Exception as e:
            logger.error(f"店端客户新增失败: {str(e)}")
            return CreateCustomerResult(
                success=False,
                message=f"客户新增失败：{str(e)}",
                customer_name=customer_info.get("姓名", ""),
                customer_phone=customer_info.get("手机号", "")
            )

    def edit_customer_from_detail(self, edit_data: Dict[str, Any]) -> CreateCustomerResult:
        """
        从客户详情页编辑客户信息
        前置条件：已经在客户详情页
        店端特有流程：点击客户头像进入编辑页（详情页没有编辑按钮）
        :param edit_data: dict, 包含要修改的字段
        :return: CreateCustomerResult
        """
        try:
            with allure.step("点击客户头像进入编辑页"):
                self.customer_detail_page.点击客户头像进入编辑页()

            with allure.step("修改客户信息"):
                # 修改姓名
                if "新姓名" in edit_data:
                    self.create_customer_page.填写姓名(edit_data["新姓名"])
                    logger.info(f"修改姓名为: {edit_data['新姓名']}")

                # 修改手机号
                if "新手机号" in edit_data:
                    self.create_customer_page.填写手机号(edit_data["新手机号"])
                    logger.info(f"修改手机号为: {edit_data['新手机号']}")

                # 修改备注
                if "新备注" in edit_data:
                    new_remark = edit_data["新备注"] + now_time()
                    self.create_customer_page.填写备注(new_remark)
                    logger.info(f"修改备注为: {new_remark}")


            with allure.step("保存修改"):
                self.create_customer_page.点击保存()

            # 验证是否回到客户详情页（店端编辑后返回详情页）
            with allure.step("验证保存成功"):
                if self.customer_detail_page.验证在客户详情页():
                    return CreateCustomerResult(
                        success=True,
                        message="客户编辑成功",
                        customer_name=edit_data.get("新姓名", ""),
                        customer_phone=edit_data.get("新手机号", "")
                    )
                else:
                    return CreateCustomerResult(
                        success=False,
                        message="保存后未返回客户详情页",
                        customer_name=edit_data.get("原姓名", ""),
                        customer_phone=""
                    )

        except Exception as e:
            logger.error(f"编辑客户失败: {str(e)}")
            return CreateCustomerResult(
                success=False,
                message=f"编辑失败: {str(e)}",
                customer_name=edit_data.get("新姓名", ""),
                customer_phone=edit_data.get("新手机号", "")
            )

    def ensure_customer_exists_for_test(self, customer_data: Dict[str, Any]) -> bool:
        """
        确保测试客户存在，如果不存在则创建
        :param customer_data: 客户数据
        :return: bool, 是否成功确保客户存在
        """
        try:
            phone = customer_data.get("手机号", "")
            name = customer_data.get("姓名", "")

            # 搜索客户
            search_result = self.search_customer({"关键字": phone})

            if search_result.success and search_result.customer_count > 0:
                for customer in search_result.customer_list:
                    if customer.get("电话") == phone:
                        logger.info(f"找到已有客户: {customer.get('姓名')}")
                        return True

            # 客户不存在，创建新客户
            logger.info(f"客户不存在，创建新客户: {name}")
            create_result = self.create_customer(customer_data)
            return create_result.success

        except Exception as e:
            logger.error(f"确保客户存在失败: {str(e)}")
            return False


    def delete_customer_by_manage_api(self, phone: str) -> bool:
        self.manage_api_biz_utils.find_and_delete_custom_in_manager_by_phone(phone)


