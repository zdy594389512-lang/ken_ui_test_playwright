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

                # 如果上面的方式失败，尝试通过客户列表项统计
                if customer_count == 0:
                    try:
                        # 客户列表项通常包含会员等级标识
                        customer_items = self.page.locator("text=黄金会员").all()
                        customer_count = len(customer_items)
                    except:
                        pass

                # 获取客户列表详情
                customer_list = []
                try:
                    # 获取所有包含客户信息的行
                    # 根据CDP看到的结构，客户信息在同一层级
                    all_texts = self.page.locator(".customer-list .item, .list-container .item, .customer-item").all()
                    
                    # 如果上面的选择器没找到，尝试更通用的方式
                    if not all_texts:
                        # 通过文本特征定位客户姓名（排除标签、按钮等）
                        all_elements = self.page.locator("text").all()
                        seen_names = set()
                        for el in all_elements:
                            try:
                                text = el.inner_text().strip()
                                # 过滤条件：不是标签、不是按钮、不是提示文字
                                if (text and 
                                    text not in ["动态", "新客", "生日", "卡券", "拓新", "沉睡", "流失", "品项", 
                                                "全部客户", "我的收藏", "到店次数", "筛选", "收藏",
                                                "首页", "客户宝", "运营宝", "我的"] and
                                    len(text) >= 2 and len(text) <= 20 and
                                    text not in seen_names):
                                    # 检查是否是客户姓名（后面跟着会员等级）
                                    parent = el.locator("..")
                                    if parent.locator("text=黄金会员").count() > 0 or \
                                       parent.locator("text=白银会员").count() > 0 or \
                                       parent.locator("text=钻石会员").count() > 0:
                                        seen_names.add(text)
                                        customer_list.append({"姓名": text, "电话": ""})
                            except:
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
            with allure.step(f"点击客户: {customer_name}"):
                self.customer_bao_page.点击客户姓名(customer_name)

            with allure.step("验证进入客户详情页"):
                if not self.customer_detail_page.验证在客户详情页():
                    return CustomerDetailResult(
                        success=False,
                        message="未进入客户详情页面"
                    )

            with allure.step("获取客户信息"):
                member_level = self.customer_detail_page.获取会员等级()

                allure.attach(
                    f"客户姓名: {customer_name}\n"
                    f"会员等级: {member_level}",
                    "客户基本信息"
                )

            return CustomerDetailResult(
                success=True,
                message="进入客户详情页成功",
                customer_name=customer_name,
                member_level=member_level
            )

        except Exception as e:
            logger.error(f"查看客户详情失败: {str(e)}")
            return CustomerDetailResult(
                success=False,
                message=f"查看详情失败: {str(e)}"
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

                # 填写卡号
                if "卡号" in customer_data:
                    self.customer_edit_page.填写卡号(customer_data["卡号"])

                # 选择知情状态
                if "消费家人是否知情" in customer_data:
                    self.customer_edit_page.选择知情状态(customer_data["消费家人是否知情"])

                # 选择支持状态
                if "消费家人是否支持" in customer_data:
                    self.customer_edit_page.选择支持状态(customer_data["消费家人是否支持"])

            with allure.step("点击确认新建"):
                self.customer_edit_page.点击确认新建()

            # TODO: 验证保存后的跳转页面
            # 需要确认保存后是跳转到客户详情页还是客户列表页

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

                # 修改手机号
                if "新手机号" in edit_data:
                    self.customer_edit_page.填写手机号(edit_data["新手机号"])

                # 修改卡号
                if "新卡号" in edit_data:
                    self.customer_edit_page.填写卡号(edit_data["新卡号"])

            with allure.step("点击确认修改"):
                self.customer_edit_page.点击确认修改()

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
