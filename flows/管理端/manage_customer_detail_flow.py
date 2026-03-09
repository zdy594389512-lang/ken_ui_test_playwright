# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: manage_customer_detail_flow.py
@time: 2026-03-07 17:01
"""

from typing import Dict, Any

import allure

from config import logger
from dto_and_enum.管理端.custom_dto import CustomerDetailResult, CustomerBalanceResult, CustomerAssetResult
from page_objects.管理端.客户模块.管理端_客户列表页 import 客户列表页
from page_objects.管理端.客户模块.管理端_客户详情页 import 客户详情页


class CustomerDetailFlow:
    """客户详情业务流程封装"""

    def __init__(self, page):
        self.page = page
        self.customer_list_page = 客户列表页(page)
        self.customer_detail_page = 客户详情页(page)

    def view_customer_detail(self, customer_name: str) -> CustomerDetailResult:
        """
        查看客户详情流程
        :param customer_name: 客户姓名
        :return: CustomerDetailResult
        """
        try:
            with allure.step(f"搜索客户: {customer_name}"):
                # 搜索客户
                search_result = self.customer_list_page.输入关键字(customer_name)
                self.customer_list_page.等待页面稳定()

            with allure.step(f"点击客户姓名进入详情: {customer_name}"):
                # 点击客户姓名进入详情页
                customer_link = self.page.locator("tr").filter(has_text=customer_name).locator("td").first
                customer_link.click()
                self.customer_detail_page.等待页面稳定()
                self.customer_detail_page.验证在客户详情页()

            with allure.step("获取客户基本信息"):
                # 获取客户基本信息
                name = self.customer_detail_page.获取客户姓名()
                level = self.customer_detail_page.获取会员级别()
                status = self.customer_detail_page.获取客户状态()

                # self.customer_detail_page.点击卡项余额眼睛图标()
                # card_balance = self.customer_detail_page.获取卡项余额()
                # recharge_balance = self.customer_detail_page.获取充值余额()
                # gift_balance = self.customer_detail_page.获取赠送余额()

                customer_detail_info = {
                    f"客户姓名: {name}"
                    f"会员级别: {level}"
                    f"客户状态: {status}",
                }
                logger.info(f"客户基本信息1: {customer_detail_info}")
                allure.attach(
                    f"客户姓名: {name}\n"
                    f"会员级别: {level}\n"
                    f"客户状态: {status}\n",
                    "客户基本信息",
                    allure.attachment_type.TEXT
                )

            return CustomerDetailResult(
                success=True,
                message="查看客户详情成功",
                customer_name=name,
                member_level=level,
                customer_status=status
            )

        except Exception as e:
            return CustomerDetailResult(
                success=False,
                message=f"查看客户详情失败: {str(e)}",
                customer_name=customer_name
            )

    def view_customer_balance(self) -> CustomerBalanceResult:
        """
        查看客户余额信息（点击眼睛图标显示余额）
        :return: CustomerBalanceResult
        """
        try:
            with allure.step("点击显示所有余额"):
                # 点击三个眼睛图标显示余额
                self.customer_detail_page.点击显示所有余额()

            with allure.step("获取余额信息"):
                # 获取余额信息
                card_balance = self.customer_detail_page.获取卡项余额()
                recharge_balance = self.customer_detail_page.获取充值余额()
                gift_balance = self.customer_detail_page.获取赠送余额()
                points = self.customer_detail_page.获取积分()
                coupons = self.customer_detail_page.获取优惠券数量()

                allure.attach(
                    f"卡项余额: {card_balance}\n"
                    f"充值余额: {recharge_balance}\n"
                    f"赠送余额: {gift_balance}\n"
                    f"积分: {points}\n"
                    f"优惠券: {coupons}",
                    "客户余额信息",
                    allure.attachment_type.TEXT
                )

            return CustomerBalanceResult(
                success=True,
                message="查看客户余额成功",
                card_balance=card_balance,
                recharge_balance=recharge_balance,
                gift_balance=gift_balance,
                points=points,
                coupons=coupons
            )

        except Exception as e:
            return CustomerBalanceResult(
                success=False,
                message=f"查看客户余额失败: {str(e)}"
            )

    def view_customer_assets(self) -> CustomerAssetResult:
        """
        查看客户资产信息（卡项剩余和账户剩余）
        :return: CustomerAssetResult
        """
        try:
            with allure.step("点击客户资产页签"):
                # 点击客户资产页签
                self.customer_detail_page.点击客户资产页签()

            # 查看卡项剩余
            with allure.step("查看卡项剩余"):
                self.customer_detail_page.点击卡项剩余子页签()
                card_list = self.customer_detail_page.获取卡项列表数据()
                card_count = len(card_list)

                allure.attach(
                    f"卡项数量: {card_count}\n"
                    f"卡项列表: {card_list[:3] if card_list else '无'}",
                    "卡项剩余信息",
                    allure.attachment_type.TEXT
                )

            # 查看账户剩余
            with allure.step("查看账户剩余"):
                self.customer_detail_page.点击账户剩余子页签()
                account_list = self.customer_detail_page.获取账户列表数据()
                account_count = len(account_list)

                allure.attach(
                    f"账户数量: {account_count}\n"
                    f"账户列表: {account_list[:3] if account_list else '无'}",
                    "账户剩余信息",
                    allure.attachment_type.TEXT
                )

            return CustomerAssetResult(
                success=True,
                message="查看客户资产成功",
                card_count=card_count,
                account_count=account_count,
                card_list=card_list,
                account_list=account_list
            )

        except Exception as e:
            return CustomerAssetResult(
                success=False,
                message=f"查看客户资产失败: {str(e)}"
            )

    def view_customer_info_tab(self) -> Dict[str, Any]:
        """
        查看客户信息页签的所有内容
        :return: dict
        """
        try:
            with allure.step("点击客户信息页签"):
                self.customer_detail_page.点击客户信息页签()

            # 获取客户基本信息
            customer_info = {
                "客户姓名": self.customer_detail_page.获取客户姓名(),
                "会员级别": self.customer_detail_page.获取会员级别(),
                "客户状态": self.customer_detail_page.获取客户状态(),
            }

            # 获取余额信息（需要点击眼睛图标）
            balance_result = self.view_customer_balance()
            if balance_result.success:
                customer_info.update({
                    "卡项余额": balance_result.card_balance,
                    "充值余额": balance_result.recharge_balance,
                    "赠送余额": balance_result.gift_balance,
                    "积分": balance_result.points,
                    "优惠券": balance_result.coupons,
                })

            allure.attach(
                str(customer_info),
                "客户信息页签完整数据",
                allure.attachment_type.TEXT
            )

            return {
                "success": True,
                "message": "查看客户信息页签成功",
                "data": customer_info
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"查看客户信息页签失败: {str(e)}"
            }
