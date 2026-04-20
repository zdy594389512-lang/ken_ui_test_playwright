# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约_起始页.py
@time: 2026-04-17 10:07
"""
from typing import Dict

from config import logger
from driver.base_page import BasePage


class 人端_预约_起始页(BasePage):
    """人端_预约_起始页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 页面标题
        self.预约_起始页_标题 = page.get_by_text("新建预约", exact=True)

        # 客户区域
        self.客户名称信息 = page.locator(":scope .apt-customer-card .jz-flex-center-center + div")

        self.预约日期 = page.locator(".jz-card.apt-edit-card").locator("div[ng-click='dayScroller.show()']")

        self.服务人员 = page.locator(".jz-card.apt-edit-card").locator("div[ng-click='toEmployeeSelect(-1)']")

        self.预约人数 = page.locator(".jz-card.apt-edit-card").locator("input[ng-change='changeNumber()']")
        self.选择房间 = page.locator(".jz-card.apt-edit-card").locator("div[ng-click='toSelectRoom()']")
        self.预约项目 = page.locator(".jz-card.apt-edit-card").locator("div[ng-click='toSelectProduct()']")

        self.员工备注 = page.locator(".jz-card.apt-edit-card").locator("div[ng-click='commentDialog.show()']")

        self.确认预约 = page.get_by_text("确认预约", exact=True)

    def 验证在人端_预约_起始页(self) -> Dict:
        """验证当前在人端_预约_起始页"""
        try:
            self.预约_起始页_标题.wait_for(state="visible")
            self.客户名称信息.wait_for(state="visible")
            self.预约日期.wait_for(state="visible")
            self.服务人员.wait_for(state="visible")
            self.预约人数.wait_for(state="visible")
            self.选择房间.wait_for(state="visible")
            self.预约项目.wait_for(state="visible")
            self.员工备注.wait_for(state="visible")

            起始页_标题 = self.预约_起始页_标题.inner_text()
            exp_title = '新建预约'
            assert 起始页_标题 == exp_title, f"页面的标题不是:【{exp_title}】，而是【{起始页_标题}】"
            logger.info("成功进入了:人端_预约_起始页")
            return {'success': True, 'message': "进入了预约_起始页"}
        except Exception as e:
            return {'success': False, 'message': e}

    def 进入_服务人员选择(self):
        """进入服务人员选择页"""
        self.服务人员.click()
        self.等待页面稳定()


