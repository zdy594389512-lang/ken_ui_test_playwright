# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 管理端_客户详情页.py
@time: 2026-03-07 17:00
"""

from config import logger
from driver.base_page import BasePage


class 客户详情页(BasePage):
    """客户详情页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        page.locator(".customer-header").locator("span").filter(has_text="客户姓名").first
        # 客户头部信息
        self.客户姓名 = page.locator(".customer-header .name, .customer-name").first
        self.会员级别 = page.locator(".customer-header .items-center .el-tag--warning").locator("span").first
        self.客户状态 = page.locator(".flex-middle .dot").locator("..").locator("span").nth(1)
        self.客户年龄 = page.locator(".customer-header .age, .customer-age").first
        self.客户电话 = page.locator(".customer-header:has-text('电话：'), .customer-phone").first
        self.客户门店 = page.locator(".customer-header:has-text('门店：'), .customer-store").first

        # 操作按钮
        self.编辑按钮 = page.get_by_role("button", name="编辑")
        self.修改密码按钮 = page.get_by_role("button", name="修改密码")
        self.账户合并按钮 = page.get_by_role("button", name="账户合并")
        self.级别调整按钮 = page.get_by_role("button", name="级别调整")
        self.账户调整按钮 = page.get_by_role("button", name="账户调整")
        self.客户调店按钮 = page.get_by_role("button", name="客户调店")
        self.冻结按钮 = page.get_by_role("button", name="冻结")
        self.重算新客日期按钮 = page.get_by_role("button", name="重算新客日期")

        # 页签
        self.客户信息页签 = page.get_by_role("tab", name="客户信息")
        self.客户资产页签 = page.get_by_role("tab", name="客户资产")
        self.消费记录页签 = page.get_by_role("tab", name="消费记录")
        self.消耗记录页签 = page.get_by_role("tab", name="消耗记录")
        self.退换记录页签 = page.get_by_role("tab", name="退换记录")
        self.客户动态页签 = page.get_by_role("tab", name="客户动态")
        self.跟进日报页签 = page.get_by_role("tab", name="跟进日报")
        self.客户画像页签 = page.get_by_role("tab", name="客户画像")
        self.家庭信息页签 = page.get_by_role("tab", name="家庭信息")
        self.更多页签 = page.get_by_role("tab", name="更多")

        # 客户信息页签 - 资产统计
        self.卡项余额标签 = page.locator(
            ".statistic-item:has-text('卡项余额'), .el-statistic:has-text('卡项余额')").first
        self.充值余额标签 = page.locator(
            ".statistic-item:has-text('充值余额'), .el-statistic:has-text('充值余额')").first
        self.赠送余额标签 = page.locator(
            ".statistic-item:has-text('赠送余额'), .el-statistic:has-text('赠送余额')").first
        self.积分标签 = page.locator(".statistic-item:has-text('积分'), .el-statistic:has-text('积分')").first
        self.优惠券标签 = page.locator(".statistic-item:has-text('优惠券'), .el-statistic:has-text('优惠券')").first

        # 眼睛图标
        self.卡项余额眼睛图标 = page.locator(
            ".statistic-item:has-text('卡项余额') svg, .el-statistic:has-text('卡项余额') svg").first
        self.充值余额眼睛图标 = page.locator(
            ".statistic-item:has-text('充值余额') svg, .el-statistic:has-text('充值余额') svg").first
        self.赠送余额眼睛图标 = page.locator(
            ".statistic-item:has-text('赠送余额') svg, .el-statistic:has-text('赠送余额') svg").first

        # 余额数值
        self.卡项余额数值 = page.locator(
            ".statistic-item:has-text('卡项余额') .el-statistic__number, .el-statistic:has-text('卡项余额') .el-statistic__number").first
        self.充值余额数值 = page.locator(
            ".statistic-item:has-text('充值余额') .el-statistic__number, .el-statistic:has-text('充值余额') .el-statistic__number").first
        self.赠送余额数值 = page.locator(
            ".statistic-item:has-text('赠送余额') .el-statistic__number, .el-statistic:has-text('赠送余额') .el-statistic__number").first
        self.积分数值 = page.locator(
            ".statistic-item:has-text('积分') .el-statistic__number, .el-statistic:has-text('积分') .el-statistic__number").first
        self.优惠券数值 = page.locator(
            ".statistic-item:has-text('优惠券') .el-statistic__number, .el-statistic:has-text('优惠券') .el-statistic__number").first

        # 基础信息区域
        self.基础信息区域 = page.locator("text=基础信息").first
        self.卡号标签 = page.locator("text=卡号").first
        self.客户ID标签 = page.locator("text=客户ID").first
        self.农历生日标签 = page.locator("text=农历生日").first
        self.地址标签 = page.locator("text=地址").first
        self.备注标签 = page.locator("text=备注").first

        # 消费信息区域
        self.消费信息区域 = page.locator("text=消费信息").first
        self.本月消费标签 = page.locator("text=本月消费").first
        self.本月消耗标签 = page.locator("text=本月消耗").first
        self.本月到店标签 = page.locator("text=本月到店").first
        self.最后到店标签 = page.locator("text=最后到店").first
        self.累计消费标签 = page.locator("text=累计消费").first
        self.累计消耗标签 = page.locator("text=累计消耗").first
        self.欠款金额标签 = page.locator("text=欠款金额").first
        self.交易密码标签 = page.locator("text=交易密码").first

        # 客户资产页签 - 子页签
        self.卡项剩余子页签 = page.get_by_role("button", name="卡项剩余")
        self.账户剩余子页签 = page.get_by_role("button", name="账户剩余")
        self.优惠券子页签 = page.get_by_role("button", name="优惠券")

        # 卡项剩余列表表头
        self.卡项名称表头 = page.locator("th:has-text('卡项名称'), .el-table__header:has-text('卡项名称')").first
        self.卡项类型表头 = page.locator("th:has-text('类型'), .el-table__header:has-text('类型')").first
        self.订单编号表头 = page.locator("th:has-text('订单编号'), .el-table__header:has-text('订单编号')").first
        self.总次数表头 = page.locator("th:has-text('总次数'), .el-table__header:has-text('总次数')").first
        self.剩余次数表头 = page.locator("th:has-text('剩余次数'), .el-table__header:has-text('剩余次数')").first
        self.购买时间表头 = page.locator("th:has-text('购买时间'), .el-table__header:has-text('购买时间')").first
        self.有效期表头 = page.locator("th:has-text('有效期'), .el-table__header:has-text('有效期')").first
        self.欠款金额表头 = page.locator("th:has-text('欠款金额'), .el-table__header:has-text('欠款金额')").first
        self.卡项状态表头 = page.locator("th:has-text('状态'), .el-table__header:has-text('状态')").first
        self.卡项操作表头 = page.locator("th:has-text('操作'), .el-table__header:has-text('操作')").first

        # 账户剩余列表表头
        self.账户名称表头 = page.locator("th:has-text('账户名称'), .el-table__header:has-text('账户名称')").first
        self.充值余额表头 = page.locator("th:has-text('充值余额'), .el-table__header:has-text('充值余额')").first
        self.赠送余额表头 = page.locator("th:has-text('赠送余额'), .el-table__header:has-text('赠送余额')").first
        self.充值总额表头 = page.locator("th:has-text('充值总额'), .el-table__header:has-text('充值总额')").first
        self.赠送总额表头 = page.locator("th:has-text('赠送总额'), .el-table__header:has-text('赠送总额')").first
        self.已耗金额表头 = page.locator("th:has-text('已耗金额'), .el-table__header:has-text('已耗金额')").first

    def 点击客户信息页签(self):
        """点击客户信息页签"""
        logger.info("点击客户信息页签")
        self.客户信息页签.click()
        self.等待页面稳定()

    def 点击客户资产页签(self):
        """点击客户资产页签"""
        logger.info("点击客户资产页签")
        self.客户资产页签.click()
        self.等待页面稳定()

    def 点击卡项剩余子页签(self):
        """点击卡项剩余子页签"""
        logger.info("点击卡项剩余子页签")
        self.卡项剩余子页签.click()
        self.等待页面稳定()

    def 点击账户剩余子页签(self):
        """点击账户剩余子页签"""
        logger.info("点击账户剩余子页签")
        self.账户剩余子页签.click()
        self.等待页面稳定()

    def 点击优惠券子页签(self):
        """点击优惠券子页签"""
        logger.info("点击优惠券子页签")
        self.优惠券子页签.click()
        self.等待页面稳定()

    def 点击卡项余额眼睛图标(self):
        """点击卡项余额的眼睛图标显示余额"""
        logger.info("点击卡项余额眼睛图标")
        self.卡项余额眼睛图标.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 点击充值余额眼睛图标(self):
        """点击充值余额的眼睛图标显示余额"""
        logger.info("点击充值余额眼睛图标")
        self.充值余额眼睛图标.click()
        self.等待页面稳定()

    def 点击赠送余额眼睛图标(self):
        """点击赠送余额的眼睛图标显示余额"""
        logger.info("点击赠送余额眼睛图标")
        self.赠送余额眼睛图标.click()
        self.等待页面稳定()

    def 点击显示所有余额(self):
        """点击显示所有余额（三个眼睛图标）"""
        logger.info("点击显示所有余额")
        self.点击卡项余额眼睛图标()


    def 获取卡项余额(self) -> str:
        """获取卡项余额数值"""
        return self.卡项余额数值.inner_text().strip()

    def 获取充值余额(self) -> str:
        """获取充值余额数值"""
        return self.充值余额数值.inner_text().strip()

    def 获取赠送余额(self) -> str:
        """获取赠送余额数值"""
        return self.赠送余额数值.inner_text().strip()

    def 获取积分(self) -> str:
        """获取积分数值"""
        return self.积分数值.inner_text().strip()

    def 获取优惠券数量(self) -> str:
        """获取优惠券数量"""
        return self.优惠券数值.inner_text().strip()

    def 获取客户姓名(self) -> str:
        """获取客户姓名"""
        return self.客户姓名.inner_text().strip()

    def 获取会员级别(self) -> str:
        """获取会员级别"""
        return self.会员级别.inner_text().strip()

    def 获取客户状态(self) -> str:
        """获取客户状态"""
        return self.客户状态.inner_text().strip()

    def 验证在客户详情页(self) -> bool:
        """验证当前在客户详情页"""
        self.page.wait_for_url("**/customer/detail**")
        return True

    def 获取卡项列表数据(self) -> list:
        """获取卡项剩余列表数据"""
        rows = self.page.locator("tbody tr").all()
        card_list = []
        for row in rows:
            tds = row.locator("td")
            if tds.count() >= 9:
                card_data = {
                    "卡项名称": tds.nth(0).inner_text().strip(),
                    "类型": tds.nth(1).inner_text().strip(),
                    "订单编号": tds.nth(2).inner_text().strip(),
                    "总次数": tds.nth(3).inner_text().strip(),
                    "剩余次数": tds.nth(4).inner_text().strip(),
                    "购买时间": tds.nth(5).inner_text().strip(),
                    "有效期": tds.nth(6).inner_text().strip(),
                    "欠款金额": tds.nth(7).inner_text().strip(),
                    "状态": tds.nth(8).inner_text().strip(),
                }
                logger.info(f"获取卡项数据: {card_data}")
                card_list.append(card_data)
        return card_list

    def 获取账户列表数据(self) -> list:
        """获取账户剩余列表数据"""
        rows = self.page.locator("tbody tr").all()
        account_list = []
        for row in rows:
            tds = row.locator("td")
            if tds.count() >= 9:
                account_data = {
                    "账户名称": tds.nth(0).inner_text().strip(),
                    "订单编号": tds.nth(1).inner_text().strip(),
                    "充值余额": tds.nth(2).inner_text().strip(),
                    "赠送余额": tds.nth(3).inner_text().strip(),
                    "充值总额": tds.nth(4).inner_text().strip(),
                    "赠送总额": tds.nth(5).inner_text().strip(),
                    "已耗金额": tds.nth(6).inner_text().strip(),
                    "购买时间": tds.nth(7).inner_text().strip(),
                    "有效期": tds.nth(8).inner_text().strip(),
                    "状态": tds.nth(9).inner_text().strip() if tds.count() > 9 else "",
                }
                logger.info(f"获取账户数据: {account_data}")
                account_list.append(account_data)
        return account_list
