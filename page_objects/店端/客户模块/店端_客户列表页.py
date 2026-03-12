# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 店端_客户列表页.py
@time: 2026-03-09
"""
from typing import List, Dict, Any

from config import logger
from driver.base_page import BasePage


class 店端客户列表页(BasePage):
    """店端客户列表页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 页面元素 - 按钮
        self.新建客户按钮 = page.get_by_role("button", name="新建客户").first

        # 查询按钮 - 使用CSS选择器，找到包含"查询"文本的按钮
        # 先找到所有按钮，然后筛选出包含"查询"文本的
        self.查询按钮 = None  # 将在方法中动态查找

        # 重置按钮
        self.重置按钮 = None  # 将在方法中动态查找

        # 搜索区域 - 查找页面中所有el-input下的输入框
        self.关键字输入框 = page.locator(".el-input input").first

        # 下拉选择框
        self.会员级别下拉 = page.locator(".el-select").filter(has_text="会员级别").first
        self.客户状态下拉 = page.locator(".el-select").filter(has_text="客户状态").first

        # 表格相关
        self.表格行 = page.locator("table tbody tr")
        self.下一页按钮 = page.get_by_role("button", name="下一页")
        self.末页按钮 = page.locator(".el-pagination__sizes").locator("..").get_by_text("末页")

    def 点击新建客户按钮(self):
        """点击新建客户按钮"""
        self.新建客户按钮.click()
        self.page.wait_for_load_state("networkidle")

    def 输入关键字(self, keyword: str):
        """输入搜索关键字"""
        # 等待输入框可见后再输入
        self.关键字输入框.wait_for(state="visible", timeout=10000)
        self.关键字输入框.fill(keyword)
        logger.info(f"输入搜索关键字: {keyword}")
        self.等待页面稳定()



    def 点击查询按钮(self):
        """点击查询按钮"""
        # 使用多种策略定位查询按钮
        # 策略1: 通过button标签内的span文本
        try:
            query_button = self.page.get_by_role("button", name="搜索").first
            query_button.wait_for(state="visible", timeout=5000)
            query_button.click()
            self.等待页面稳定()
            self.page.wait_for_timeout(800)
        except:
            # 策略2: 通过el-button--primary类
            try:
                query_button = self.page.locator(".el-button--primary").filter(
                    has=self.page.locator("span:has-text('查询')")).first
                query_button.wait_for(state="visible", timeout=5000)
                query_button.click()
            except:
                # 策略3: 直接通过文本内容查找
                query_button = self.page.get_by_text("查询", exact=False).locator("..")
                query_button.wait_for(state="visible", timeout=5000)
                query_button.click()

        self.等待页面稳定()
        self.page.wait_for_timeout(1000)

    def 点击重置按钮(self):
        """点击重置按钮"""
        # 动态查找重置按钮
        reset_button = self.page.locator("button").filter(has=self.page.locator("text=重置")).first
        reset_button.click()
        self.page.wait_for_load_state("networkidle")
        self.page.wait_for_timeout(500)

    def 获取表格数据(self) -> List[Dict[str, Any]]:
        """获取客户列表表格数据"""
        customers = []
        rows = self.表格行.all()

        for row in rows:
            try:
                cells = row.locator("td").all()
                logger.info(f"当前行数据: {[cell.inner_text() for cell in cells]}")
                if len(cells) >= 8:
                    customer = {
                        "姓名": cells[0].inner_text(),
                        "电话": cells[1].inner_text(),
                        "会员卡号": cells[2].inner_text() if len(cells) > 2 else "",
                        "会员级别": cells[3].inner_text() if len(cells) > 3 else "",
                        "客户状态": cells[4].inner_text() if len(cells) > 4 else "",
                    }
                    customers.append(customer)
                    logger.info(f"成功解析客户数据: {customer}")
            except Exception as e:
                logger.warning(f"解析表格行失败: {str(e)}")
                continue
        logger.info(f"成功解析 {len(customers)} 条客户数据")
        return customers

    def 点击客户编辑按钮(self, customer_name: str):
        """点击指定客户的编辑按钮"""
        # 先找到包含客户姓名的行，然后点击该行的编辑按钮
        row = self.page.locator("table tbody tr").filter(has_text=customer_name).first
        edit_button = row.locator("button").filter(has_text="编辑").first
        edit_button.click()
        self.page.wait_for_load_state("networkidle")

    def 点击客户删除按钮(self, customer_name: str):
        """点击指定客户的删除按钮"""
        # 先找到包含客户姓名的行，然后点击该行的删除按钮
        row = self.page.locator("table tbody tr").filter(has_text=customer_name).first
        delete_button = row.locator("button").filter(has_text="删除").first
        delete_button.click()
        self.page.wait_for_timeout(500)

    def 确认删除弹窗(self):
        """确认删除弹窗"""
        # 点击确认删除按钮
        confirm_button = self.page.locator(".el-message-box__btns").get_by_role("button", name="确定")
        confirm_button.click()
        self.page.wait_for_load_state("networkidle")
        self.page.wait_for_timeout(500)

    def 获取末页页码(self) -> int:
        """获取末页页码（用于判断总页数）"""
        try:
            # 查找分页组件中的总页数信息
            pagination_text = self.page.locator(".el-pagination__total").inner_text()
            # 格式通常是 "共 X 条"，需要提取数字
            import re
            match = re.search(r'(\d+)', pagination_text)
            if match:
                total_count = int(match.group(1))
                # 假设每页10条
                return (total_count + 9) // 10
        except Exception as e:
            logger.warning(f"获取末页页码失败: {str(e)}")
        return 1

    def 验证在客户列表页(self) -> bool:
        """验证当前在客户列表页面"""
        logger.info(f"现在验证是否在客户列表页！")
        self.新建客户按钮.wait_for(state="visible", timeout=5000)
        return "/customer" in self.page.url and self.新建客户按钮.is_visible()
