# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: emp_customer_flow.py
@time: 2026-03-12
"""
import allure
import re
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

from config import config, logger
from page_objects.人端.客户模块.人端_客户宝页 import 人端客户宝页
from page_objects.人端.客户模块.人端_客户详情页 import 人端客户详情页
from page_objects.人端.客户模块.人端_客户编辑页 import 人端客户编辑页
from utils.manage_api_biz_utils import ManageAPIBizUtils


@dataclass
class CustomerResult:
    """客户操作结果"""
    success: bool
    message: str
    customer_name: str = ""
    customer_phone: str = ""
    customer_count: int = 0
    customer_list: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class CustomerDetailResult:
    """客户详情结果"""
    success: bool
    message: str
    customer_name: str = ""
    member_level: str = ""
    customer_status: str = ""
    customer_phone: str = ""


@dataclass
class CustomerAssetResult:
    """客户资产结果"""
    success: bool
    message: str
    balance: str = ""
    points: str = ""
    coupons: str = ""
    cards: str = ""


class EmpCustomerFlow:
    """人端客户业务Flow"""

    def __init__(self, page):
        self.page = page
        self.customer_bao_page = 人端客户宝页(page)
        self.customer_detail_page = 人端客户详情页(page)
        self.customer_edit_page = 人端客户编辑页(page)
        self._manage_api_biz_utils = None

    @property
    def manage_api_biz_utils(self):
        """管理端API工具（延迟初始化）"""
        if self._manage_api_biz_utils is None:
            self._manage_api_biz_utils = ManageAPIBizUtils()
        return self._manage_api_biz_utils

    def search_customer(self, search_data: Dict[str, str]) -> CustomerResult:
        """
        搜索客户
        :param search_data: 搜索条件字典，如 {"关键字": "张"}
        :return: CustomerResult
        """
        try:
            keyword = search_data.get("关键字", "")

            with allure.step(f"搜索客户: {keyword}"):
                if keyword:
                    self.customer_bao_page.搜索客户(keyword)
                else:
                    # 如果没有关键字，只是刷新列表
                    self.customer_bao_page.等待页面稳定()

            with allure.step("获取搜索结果"):
                # 等待搜索结果加载
                self.page.wait_for_timeout(1000)

                # 获取客户数量 - 通过"共筛出X人"文本
                customer_count = 0
                try:
                    # 尝试多种方式获取数量
                    result_text = self.page.get_by_text(re.compile(r"共筛出\d+人")).inner_text()
                    match = re.search(r"共筛出(\d+)人", result_text)
                    if match:
                        customer_count = int(match.group(1))
                except Exception as e:
                    logger.warning(f"获取客户数量失败: {e}")


                # 获取客户列表详情
                customer_list = []
                try:
                    customer_items = self.page.locator("div .customer-items").locator("div[ng-click='toCustomerDetail(customer)']").all()
                    for customer_item in customer_items:
                        customer = {
                            "姓名":customer_item.locator("sapn").inner_text(),
                            "手机号":customer_item.locator("div .contact-info").locator("span").nth(0).inner_text(),
                        }
                        logger.info(f"搜到客户信息： {customer}")
                        customer_list.append(customer)
                    pass

                except Exception as e:
                    logger.warning(f"获取客户列表详情失败: {e}")

                if customer_count > 0:
                    return CustomerResult(
                        success=True,
                        message=f"搜索成功，找到 {customer_count} 个客户",
                        customer_name=keyword,
                        customer_count=customer_count,
                        customer_list=customer_list
                    )
                else:
                    return CustomerResult(
                        success=True,
                        message="搜索完成，未找到客户",
                        customer_name=keyword,
                        customer_count=0,
                        customer_list=[]
                    )

        except Exception as e:
            logger.error(f"搜索客户失败: {str(e)}")
            return CustomerResult(
                success=False,
                message=f"搜索失败: {str(e)}",
                customer_count=0,
                customer_list=[]
            )

    def view_customer_detail(self, customer_name: str) -> CustomerDetailResult:
        """
        查看客户详情
        :param customer_name: 客户姓名
        :return: CustomerDetailResult
        """
        try:
            with allure.step(f"搜索客户: {customer_name}"):
                # 先搜索客户
                search_result = self.search_customer({"关键字": customer_name})
                if not search_result.success or search_result.customer_count == 0:
                    return CustomerDetailResult(
                        success=False,
                        message=f"未找到客户: {customer_name}"
                    )

                # 验证搜索结果中包含目标客户
                found = False
                for customer in search_result.customer_list:
                    if customer.get("姓名") == customer_name:
                        found = True
                        break

                if not found:
                    return CustomerDetailResult(
                        success=False,
                        message=f"搜索结果中未找到客户: {customer_name}"
                    )

            with allure.step(f"点击客户: {customer_name}"):
                self.customer_bao_page.点击客户姓名(customer_name)

            with allure.step("验证进入客户详情页"):
                if not self.customer_detail_page.验证在客户详情页():
                    return CustomerDetailResult(
                        success=False,
                        message="未进入客户详情页面"
                    )

            with allure.step("获取客户信息"):
                allure.attach(
                    f"客户姓名: {self.customer_detail_page.客户姓名.inner_text()}",
                    f"客户等级: {self.customer_detail_page.会员等级.inner_text()}",
                    "客户基本信息"
                )

            return CustomerDetailResult(
                success=True,
                message="进入客户详情页成功",
                customer_name=self.customer_detail_page.客户姓名.inner_text(),
                member_level=self.customer_detail_page.会员等级.inner_text()
            )

        except Exception as e:
            logger.error(f"查看客户详情失败: {str(e)}")
            return CustomerDetailResult(
                success=False,
                message=f"查看客户详情失败: {str(e)}"
            )

    def get_customer_assets(self) -> CustomerAssetResult:
        """
        获取客户资产信息
        :return: CustomerAssetResult
        """
        try:
            with allure.step("获取客户资产信息"):
                asset_info = self.customer_detail_page.获取客户资产信息()

                return CustomerAssetResult(
                    success=True,
                    message="获取客户资产成功",
                    balance=asset_info.get("余额", ""),
                    points=asset_info.get("积分", ""),
                    coupons=asset_info.get("优惠券", ""),
                    cards=asset_info.get("卡项", "")
                )

        except Exception as e:
            logger.error(f"获取客户资产失败: {str(e)}")
            return CustomerAssetResult(
                success=False,
                message=f"获取客户资产失败: {str(e)}"
            )

    def create_customer(self, customer_data: Dict[str, Any]) -> CustomerResult:
        """
        新建客户
        :param customer_data: 客户数据字典
        :return: CustomerResult
        """
        try:
            with allure.step("点击添加客户按钮"):
                self.customer_bao_page.点击添加客户()

            with allure.step("验证进入新建客户页"):
                if not self.customer_edit_page.验证在新建客户页():
                    return CustomerResult(
                        success=False,
                        message="未进入新建客户页面"
                    )

            with allure.step("填写客户信息"):
                # 填写客户姓名
                if "姓名" in customer_data:
                    self.customer_edit_page.填写客户姓名(customer_data["姓名"])

                # 填写手机号
                if "手机号" in customer_data:
                    self.customer_edit_page.填写手机号(customer_data["手机号"])

                # 选择性别
                if "性别" in customer_data:
                    self.customer_edit_page.选择性别(customer_data["性别"])

                # 选择生日
                if "生日" in customer_data:
                    # 解析生日格式 YYYY-MM-DD
                    birthday = customer_data["生日"]
                    if isinstance(birthday, str) and "-" in birthday:
                        parts = birthday.split("-")
                        year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                        self.customer_edit_page.选择生日(year, month, day)

                # 选择来源
                if "来源" in customer_data:
                    self.customer_edit_page.选择来源(customer_data["来源"])

                # 填写卡号
                if "卡号" in customer_data:
                    self.customer_edit_page.填写卡号(customer_data["卡号"])

                # 选择知情状态
                if "家人知情" in customer_data:
                    self.customer_edit_page.选择知情状态(customer_data["家人知情"])

                # 选择支持状态
                if "家人支持" in customer_data:
                    self.customer_edit_page.选择支持状态(customer_data["家人支持"])

                # 选择主跟员工
                if "主跟员工" in customer_data:
                    self.customer_edit_page.选择主跟员工(customer_data["主跟员工"])

                # 选择跟进销售
                if "跟进销售" in customer_data:
                    self.customer_edit_page.选择跟进销售(customer_data["跟进销售"])

                # 选择跟进服务
                if "跟进服务" in customer_data:
                    self.customer_edit_page.选择跟进服务(customer_data["跟进服务"])

            with allure.step("点击确认新建"):
                self.customer_edit_page.点击确认新建()

            # 确认保存后是跳转到客户详情页
            self.customer_edit_page.page.wait_for_timeout(500)

            return CustomerResult(
                success=True,
                message="客户创建成功",
                customer_name=customer_data.get("姓名", ""),
                customer_phone=customer_data.get("手机号", "")
            )

        except Exception as e:
            logger.error(f"创建客户失败: {str(e)}")
            return CustomerResult(
                success=False,
                message=f"创建失败: {str(e)}"
            )

    def delete_customer_by_manage_api(self, phone: str) -> bool:
        """
        通过管理端API删除客户（用于测试清理）
        :param phone: 客户手机号
        :return: 是否删除成功
        """
        try:
            logger.info(f"通过管理端API删除客户，手机号: {phone}")
            self.manage_api_biz_utils.find_and_delete_custom_in_manager_by_phone(phone)
            logger.info(f"客户删除成功，手机号: {phone}")
            return True
        except Exception as e:
            logger.error(f"删除客户失败: {str(e)}")
            return False

    def edit_customer(self, edit_data: Dict[str, Any]) -> CustomerResult:
        """
        编辑客户信息
        前置条件：已经在客户详情页
        :param edit_data: 编辑数据字典
        :return: CustomerResult
        """
        try:
            with allure.step("点击客户姓名进入编辑页"):
                self.customer_detail_page.点击客户姓名进入编辑()

            with allure.step("验证进入编辑客户页"):
                if not self.customer_edit_page.验证在编辑客户页():
                    return CustomerResult(
                        success=False,
                        message="未进入编辑客户页面"
                    )

            with allure.step("修改客户信息"):
                # 修改客户姓名
                if "新姓名" in edit_data:
                    self.customer_edit_page.填写客户姓名(edit_data["新姓名"])
                    logger.info(f"客户姓名字段更新为: {edit_data['新姓名']}")

                # 修改手机号
                if "新手机号" in edit_data:
                    self.customer_edit_page.填写手机号(edit_data["新手机号"])


                # 修改卡号
                if "新卡号" in edit_data:
                    self.customer_edit_page.填写卡号(edit_data["新卡号"])

                self.customer_edit_page.等待页面稳定()
                self.customer_edit_page.page.wait_for_timeout(500)

            with allure.step("点击确认修改"):
                self.customer_edit_page.点击确认修改()
                logger.info("客户编辑-确认修改,已点击")

            with allure.step("验证返回客户详情页"):
                if not self.customer_detail_page.验证在客户详情页():
                    return CustomerResult(
                        success=False,
                        message="保存后未返回客户详情页"
                    )

            return CustomerResult(
                success=True,
                message="客户编辑成功",
                customer_name=edit_data.get("新姓名", ""),
                customer_phone=edit_data.get("新手机号", "")
            )

        except Exception as e:
            logger.error(f"编辑客户失败: {str(e)}")
            return CustomerResult(
                success=False,
                message=f"编辑失败: {str(e)}"
            )

    def toggle_favorite(self, customer_name: str) -> bool:
        """
        切换客户收藏状态
        :param customer_name: 客户姓名
        :return: bool
        """
        try:
            with allure.step(f"切换客户 {customer_name} 的收藏状态"):
                self.customer_bao_page.点击收藏按钮(customer_name)
                return True
        except Exception as e:
            logger.error(f"切换收藏状态失败: {str(e)}")
            return False

    def return_to_customer_list(self) -> bool:
        """
        返回客户列表页
        :return: bool
        """
        try:
            with allure.step("点击返回按钮"):
                self.customer_detail_page.点击返回()
                return True
        except Exception as e:
            logger.error(f"返回客户列表页失败: {str(e)}")
            return False

    def enter_customer_order_menu(self, order_menu_name: str) -> Dict[str, Any]:
        """
        在客户详情页，进入操作菜单
        :param order_menu_name: 开单名称（预约/收银/开卡/消耗/退换/退款。。。）
        :return: {"success": bool, "message": str}
        """
        try:
            # 根据模块名称点击对应菜单
            menu_map = {
                "预约": getattr(self.customer_detail_page, "预约按钮", None),
                "收银": getattr(self.customer_detail_page, "收银按钮", None),
                "开卡": getattr(self.customer_detail_page, "开卡按钮", None),
                "消耗": getattr(self.customer_detail_page, "消耗按钮", None),
                "退换": getattr(self.customer_detail_page, "退换按钮", None),
                "退款": getattr(self.customer_detail_page, "退款按钮", None),
            }

            menu_button_locator = menu_map.get(order_menu_name)
            if not menu_button_locator:
                return {
                    "success": False,
                    "message": f"未知的模块: {order_menu_name}"
                }
            # 点击按钮
            menu_button_locator.click()
            self.customer_detail_page.等待页面稳定()

            logger.info(f"进入 {order_menu_name} 模块ing")
            return {
                "success": True,
                "page": self.customer_detail_page.page,
                "message": f"进入 {order_menu_name} 模块ing"
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"进入 {order_menu_name} 模块失败: {str(e)}"
            }