# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 管理端_客户列表页.py
@time: 2026-03-04
"""
import time
from typing import List, Dict

from config import logger
from driver.base_page import BasePage


class 客户列表页(BasePage):
    """客户列表页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 筛选条件
        self.服务门店下拉 = page.get_by_role("combobox", name="服务门店")
        self.客户状态下拉 = page.get_by_label("客户列表").get_by_text("请选择客户状态")
        self.会员级别下拉 = page.get_by_role("combobox", name="会员级别")
        self.关键字输入 = page.get_by_role("textbox", name="关键字")

        # 操作按钮
        self.新增按钮 = page.get_by_role("button", name="新增")
        self.全部导出按钮 = page.get_by_role("button", name="全部导出")
        self.查询按钮 = page.get_by_role("button", name="查询")
        self.重置按钮 = page.get_by_role("button", name="重置")

        # 页签
        self.客户列表页签 = page.get_by_role("tab", name="客户列表")
        self.客户筛选页签 = page.get_by_role("tab", name="客户筛选")
        self.客户跟进页签 = page.get_by_role("tab", name="客户跟进")
        self.客户评价页签 = page.get_by_role("tab", name="客户评价")
        self.客户分配页签 = page.get_by_role("tab", name="客户分配")
        self.客户资产操作记录页签 = page.get_by_role("tab", name="客户资产操作记录")

        # 分页
        self.上一页按钮 = page.get_by_role("button", name="上一页")
        self.下一页按钮 = page.get_by_role("button", name="下一页")
        self.每页条数下拉 = page.get_by_role("combobox", name="10 条/页")
        self.末页数 = page.get_by_role("listitem").nth(-1)

    def 点击新增按钮(self):
        """点击新增客户按钮"""
        self.新增按钮.click()
        self.等待页面稳定("load")

    def 输入关键字(self, keyword):
        """输入关键字搜索"""
        logger.info(f"输入搜索关键字: {keyword}")
        self.关键字输入.fill(keyword)
        self.等待页面稳定("load")
        time.sleep(1)

    def 点击查询(self):
        """点击查询按钮"""
        self.查询按钮.click()
        self.等待页面稳定()

    def 点击重置(self):
        """点击重置按钮"""
        self.重置按钮.click()
        self.等待页面稳定()

    def 选择服务门店(self, store_name):
        """选择服务门店"""
        self.服务门店下拉.click()
        self.page.get_by_text(store_name).click()
        self.等待页面稳定()

    def 选择客户状态(self, status):
        """选择客户状态"""
        self.客户状态下拉.click()
        self.manager_common_components.管理端_下拉列表待选择组件(status)
        self.等待页面稳定()

    def 选择会员级别(self, level):
        """选择会员级别"""
        self.会员级别下拉.click()
        self.manager_common_components.管理端_下拉列表待选择组件(level)
        self.等待页面稳定()

    def 点击编辑客户(self, customer_name):
        """点击编辑指定客户"""
        customer_row = self.page.locator("tr").filter(has_text=customer_name).first
        edit_btn = customer_row.get_by_role("button", name="编辑")
        edit_btn.click()
        self.page.wait_for_load_state("networkidle")

    def 点击删除客户(self, customer_name):
        """点击删除指定客户"""
        customer_row = self.page.locator("tr").filter(has_text=customer_name).first
        delete_btn = customer_row.get_by_role("button", name="删除")
        delete_btn.click()
        self.page.wait_for_load_state("networkidle")

    def 点击编辑按钮(self, row_index: int = 0):
        """
        点击指定行的编辑按钮
        :param row_index: 行索引，默认第一行
        """
        logger.info(f"点击第 {row_index + 1} 行的编辑按钮")

        # 获取指定行的编辑按钮
        edite_button = self.page.locator("tbody tr").nth(row_index).locator("td").nth(-1).locator("text=编辑")

        edite_button.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 点击删除按钮(self, row_index: int = 0):
        """
        点击指定行的删除按钮
        :param row_index: 行索引，默认第一行
        """
        logger.info(f"点击第 {row_index + 1} 行的删除按钮")

        # 获取指定行的删除按钮
        delete_button = self.page.locator("tbody tr").nth(row_index).locator("td").nth(-1).locator("text=删除")

        delete_button.click()

        # 等待确认对话框出现
        self.page.wait_for_selector(".el-dialog, .el-message-box", timeout=5000)

    def 确认删除对话框(self):
        """在删除确认对话框中点击确定"""
        logger.info("确认删除对话框")

        # 等待对话框出现
        dialog = self.page.locator(".el-message-box, .el-dialog").filter(has_text="确定")

        # 点击确定按钮
        confirm_button = self.page.get_by_role("button", name="确定")
        confirm_button.click()

        # 等待对话框消失
        self.page.wait_for_timeout(1000)

        # 等待页面稳定
        self.等待页面稳定()

    def 获取客户列表数据(self) -> List[Dict[str, str]]:
        """获取客户列表数据"""
        rows = self.page.locator("tbody tr").all()
        customer_list = []
        for row in rows:
            tds = row.locator("td")
            if tds.count() >= 17:
                customer_data = {
                    "姓名": tds.nth(0).inner_text().strip(),
                    "电话": tds.nth(1).inner_text().strip(),
                    "会员卡号": tds.nth(2).inner_text().strip(),
                    "会员级别": tds.nth(4).inner_text().strip(),
                    "服务门店": tds.nth(5).inner_text().strip(),
                    "客户状态": tds.nth(17).inner_text().strip(),
                }
                logger.info(f"获取客户数据: {customer_data}")
                customer_list.append(customer_data)
        return customer_list

    def 验证在客户列表页(self) -> bool:
        """验证当前在客户列表页"""
        self.page.wait_for_url("**/customer/home")
        return True

    def 客户是否存在(self, customer_name: str) -> bool:
        """检查客户是否在列表中"""
        customer_row = self.page.locator("tr").filter(has_text=customer_name).first
        return customer_row.count() > 0


    def 获取列表的末页数(self) -> int:
        return int(self.末页数.inner_text().strip())
