# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: shop_customer_detail_flow.py
@time: 2026-03-11
"""
from typing import Dict, Any

import allure

from config import logger
from dto_and_enum.管理端.custom_dto import CustomerDetailResult, CustomerBalanceResult, CustomerAssetResult
from page_objects.店端.客户模块.店端_客户列表页 import 店端客户列表页
from page_objects.店端.客户模块.店端_客户详情页 import 店端客户详情页


class ShopCustomerDetailFlow:
    """店端客户详情业务流程封装"""

    def __init__(self, page):
        self.page = page
        self.customer_list_page = 店端客户列表页(page)
        self.customer_detail_page = 店端客户详情页(page)

    def view_customer_detail(self, customer_name: str) -> CustomerDetailResult:
        """
        查看客户详情流程
        :param customer_name: 客户姓名
        :return: CustomerDetailResult
        """
        try:
            with allure.step(f"搜索客户: {customer_name}"):
                # 搜索客户
                self.customer_list_page.输入关键字(customer_name)
                self.customer_list_page.点击查询按钮()


            with allure.step(f"点击客户姓名进入详情: {customer_name}"):
                # 点击客户姓名进入详情页
                customer_link = self.page.locator("tr").filter(has_text=customer_name).locator("td").first
                customer_link.click()
                self.customer_detail_page.等待页面稳定()

                self.page.wait_for_load_state("networkidle")
                self.page.wait_for_timeout(1000)
                self.customer_detail_page.验证在客户详情页()

            with allure.step("获取客户基本信息"):
                # 获取客户基本信息
                name = self.customer_detail_page.获取客户姓名()
                member_level = self.customer_detail_page.获取会员级别()
                customer_age = self.customer_detail_page.获取客户年龄()

                customer_detail_info = {
                    "客户姓名": name,
                    "会员级别": member_level,
                    "客户年龄": customer_age,
                }
                logger.info(f"客户基本信息: {customer_detail_info}")
                allure.attach(
                    f"客户姓名: {name}\n"
                    f"会员级别: {member_level}\n"
                    f"客户年龄: {customer_age}",
                    "客户基本信息",
                    allure.attachment_type.TEXT
                )

            return CustomerDetailResult(
                success=True,
                message="查看客户详情成功",
                customer_name=name,
                member_level=member_level,
                customer_status=customer_age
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
                # 点击眼睛图标显示余额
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
        查看客户资产信息
        :return: CustomerAssetResult
        """
        try:
            with allure.step("切换到客户资产Tab"):
                self.customer_detail_page.点击客户资产Tab()

            with allure.step("获取资产信息"):
                # 获取资产列表数据
                # 店端可能显示卡项、账户等资产信息
                card_list = []
                account_list = []

                # 尝试获取卡项列表
                try:
                    card_rows = self.page.locator("table tbody tr").all()
                    for row in card_rows:
                        cells = row.locator("td").all()
                        if len(cells) >= 3:
                            card_info = {
                                "卡项名称": cells[0].inner_text(),
                                "剩余次数": cells[1].inner_text() if len(cells) > 1 else "",
                                "有效期": cells[2].inner_text() if len(cells) > 2 else "",
                            }
                            card_list.append(card_info)
                except Exception as e:
                    logger.warning(f"获取卡项列表失败: {str(e)}")

                card_count = len(card_list)
                account_count = len(account_list)

                allure.attach(
                    f"卡项数量: {card_count}\n"
                    f"账户数量: {account_count}\n"
                    f"卡项列表前3条: {card_list[:3] if card_list else '无'}",
                    "客户资产信息",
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
