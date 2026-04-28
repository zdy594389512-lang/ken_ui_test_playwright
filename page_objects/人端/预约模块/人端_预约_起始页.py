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



    def 进入_日期选择(self):
        """进入日期选择页"""
        self.预约日期.click()
        self.等待页面稳定()

    def 进入_项目选择(self):
        """进入项目选择页"""
        try:
            # 尝试滚动到元素并点击
            self.预约项目.scroll_into_view_if_needed()
            self.page.wait_for_timeout(300)
            self.预约项目.click()
            self.等待页面稳定()
        except Exception as e:
            logger.warning(f"常规点击预约项目失败: {e}，尝试使用 JavaScript")
            # 使用 JavaScript 点击
            self.page.evaluate("""
                () => {
                    const el = document.querySelector("div[ng-click='toSelectProduct()']");
                    if (el) {
                        el.click();
                        return true;
                    }
                    return false;
                }
            """)
            self.page.wait_for_timeout(500)

    def 设置预约人数(self, 人数: int):
        """设置预约人数
        :param 人数: 预约人数
        """
        try:
            # 先滚动到元素可见
            self.预约人数.scroll_into_view_if_needed()
            self.page.wait_for_timeout(300)
            # 清除并填充
            self.预约人数.clear()
            self.预约人数.fill(str(人数))
            self.page.wait_for_timeout(300)
            # 触发 blur 事件确保值被保存
            self.page.keyboard.press("Tab")
            self.page.wait_for_timeout(200)
            logger.info(f"成功设置预约人数: {人数}")
        except Exception as e:
            logger.error(f"设置预约人数失败: {e}")
            # 尝试使用 JavaScript 设置值
            try:
                self.page.evaluate(f"""
                    () => {{
                        const input = document.querySelector("input[ng-change='changeNumber()']");
                        if (input) {{
                            input.value = '{人数}';
                            input.dispatchEvent(new Event('input'));
                            input.dispatchEvent(new Event('change'));
                            input.dispatchEvent(new Event('blur'));
                            return true;
                        }}
                        return false;
                    }}
                """)
                self.page.wait_for_timeout(300)
                logger.info(f"使用 JavaScript 成功设置预约人数: {人数}")
            except Exception as e2:
                logger.error(f"JavaScript 设置预约人数也失败: {e2}")
                raise e

    def 获取已选项目信息(self) -> str:
        """获取已选项目信息"""
        try:
            # 项目选择后会显示在页面上
            项目信息 = self.page.locator(".jz-card.apt-edit-card").get_by_text("分钟").inner_text()
            return 项目信息
        except:
            return ""

    def 点击确认预约(self):
        """点击确认预约按钮"""
        try:
            # 尝试滚动到元素并点击
            self.确认预约.scroll_into_view_if_needed()
            self.page.wait_for_timeout(300)
            self.确认预约.click()
            self.等待页面稳定()
        except Exception as e:
            logger.warning(f"常规点击确认预约失败: {e}，尝试使用 JavaScript")
            # 使用 JavaScript 点击
            self.page.evaluate("""
                () => {
                    const btn = document.querySelector('ons-button[ng-click="beforeSave()"]');
                    if (btn) {
                        btn.click();
                        return true;
                    }
                    return false;
                }
            """)
            self.page.wait_for_timeout(500)

    def 获取客户名称(self) -> str:
        """获取客户名称"""
        try:
            return self.客户名称信息.inner_text()
        except:
            return ""


