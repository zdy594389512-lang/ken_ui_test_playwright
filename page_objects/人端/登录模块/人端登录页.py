# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 人端登录页.py
@time: 2026-03-30 14:55
"""
from config import config, logger
from driver.base_page import BasePage


class 人端登录页(BasePage):
    """人端登录页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.page_url = config.env_data.人端数据.login_url

        # 登录表单元素
        self.用户名 = page.get_by_role("textbox", name="账 号")
        self.密码 = page.get_by_role("textbox", name="密 码")
        self.登录按钮 = page.get_by_role("button", name="登 录")

        # 协议勾选
        self.同意隐私协议 = page.get_by_text("阅读并同意").locator("..").locator("..").locator("i")

        # 其他链接
        self.忘记密码链接 = page.get_by_text("忘记密码？")
        self.验证码登录链接 = page.get_by_text("验证码登录")

        # 检查是否为移动端上下文（使用 viewport 判断）
        viewport = page.viewport_size
        self.is_mobile = viewport and viewport["width"] <= 768  # 移动端通常小于768px

        if self.is_mobile:
            logger.info(f"人端登录页：检测到移动端上下文，视口: {viewport}")

    def 输入用户名(self, username: str):
        """输入用户名"""
        self.用户名.fill(username)

    def 输入密码(self, password: str):
        """输入密码"""
        self.密码.fill(password)



    def 选择同意隐私协议(self):
        """勾选同意隐私协议"""
        if 'icon-checkboxchecked' not in self.同意隐私协议.get_attribute('class'):
            self.同意隐私协议.click()


    def 点击登录按钮(self):
        """点击登录按钮"""
        self.登录按钮.click()

    def 点击忘记密码(self):
        """点击忘记密码链接"""
        self.忘记密码链接.click()

    def 点击验证码登录(self):
        """点击验证码登录链接"""
        self.验证码登录链接.click()

    def 处理伊美众用户弹窗(self):
        """处理伊美众用户弹窗"""
        try:
            iframe = self.page.wait_for_selector("iframe[src*='private.html']", timeout=5000)
            # x 调弹窗
            if iframe:
                self.page.locator("ons-dialog i").click()
        except Exception as e:
            logger.error(f"伊美众用户弹窗 iframe 处理失败: {e}")

    def 登录人端(self, username: str, password: str):
        """
        完整的登录流程
        :param username: 用户名
        :param password: 密码
        """
        self.goto(self.page_url)
        self.等待页面稳定()


        self.处理伊美众用户弹窗()
        self.page.wait_for_timeout(300)
        self.输入用户名(username)
        self.输入密码(password)
        self.选择同意隐私协议()
        self.点击登录按钮()
        self.等待页面稳定()


