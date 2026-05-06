# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约_服务人员选择页.py
@time: 2026-04-17 12:14
"""


from typing import Dict

from config import logger
from driver.base_page import BasePage


class 人端_预约_服务人员选择页(BasePage):
    """人端_预约_服务人员选择页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 页面标题
        self.预约_服务人员选择页_标题 = page.get_by_text("选择服务人员", exact=True)

        # 预约时间选择
        self.开始时间 = page.get_by_text("09:00").first
        self.结束时间 = page.get_by_text("10:30").first

        # 服务时长选择
        self.时长选项 = page.locator(
            "text=0.5小时,1.0小时,1.5小时,2.0小时,2.5小时,3.0小时,3.5小时,4.0小时,4.5小时,5.0小时,5.5小时,自定义")

        # 服务人员列表
        self.服务人员列表 = page.locator("div.employee-list")
        self.仅显示无预约人员开关 = page.get_by_text("仅显示")

        # 底部按钮
        self.已选数量 = page.get_by_text("已选（0）")
        # 使用更精确的定位方式，选择 ons-button 类型的确定按钮
        self.确定按钮 = page.locator("ons-button").filter(has_text="确定")

    def 验证在人端_预约_服务人员选择页(self) -> Dict:
        """验证当前在人端_预约_服务人员选择页"""
        try:
            self.预约_服务人员选择页_标题.wait_for(state="visible")

            服务人员选择页_标题 = self.预约_服务人员选择页_标题.inner_text()
            exp_title = '选择服务人员'
            assert 服务人员选择页_标题 == exp_title, f"页面的标题不是:【{exp_title}】，而是【{服务人员选择页_标题}】"
            logger.info("成功进入了:人端_预约_服务人员选择页")
            return {'success': True, 'message': "进入了预约_服务人员选择页"}
        except Exception as e:
            return {'success': False, 'message': e}

    def 选择服务时长(self, 时长: str):
        """选择服务时长
        :param 时长: 时长文本，如 '1.0小时'
        """
        self.page.get_by_text(时长, exact=True).click()
        self.page.wait_for_timeout(500)

    def 选择指定的服务人员(self, 人员姓名: str) -> bool:
        """选择服务人员
        :param 人员姓名: 服务人员姓名
        :return: 是否选择成功
        """
        # 服务人员card
        服务人员_选择区域 = self.page.locator("div.zt-title").filter(has_text="服务人员").nth(1).locator("..")

        try:
            # 查找服务人员元素
            人员文本 = 服务人员_选择区域.get_by_text(人员姓名)

            # 检查元素数量
            count = 人员文本.count()
            if count == 0:
                logger.warning(f"未找到服务人员: {人员姓名}")
                return False

            # 遍历所有匹配的元素，找到可见的那个
            for i in range(count):
                try:
                    元素 = 人员文本.nth(i)
                    # 尝试滚动到元素并点击
                    元素.scroll_into_view_if_needed()
                    self.page.wait_for_timeout(300)
                    元素.click()
                    self.page.wait_for_timeout(500)
                    # 判断选项被勾选 :等待icon被选中了
                    元素.locator("i[ng-show='p.select']:not(.ng-hide)").wait_for()
                    已选人员姓名 = 元素.inner_text().strip()
                    logger.info(f"成功选择服务人员: {已选人员姓名}")
                    return True
                except Exception as e:
                    continue
        except Exception as e:
            logger.error(f"选择服务人员失败: {e}")
            return False

    def 选择第一个可用服务人员(self) -> bool:
        """选择第一个可用服务人员
        :return: 是否选择成功
        """
        # 服务人员card
        服务人员_选择区域 = self.page.locator("div.zt-title").filter(has_text="服务人员").nth(1).locator("..")

        try:
            # 检查有几个可用的服务人员元素
            服务人员元素 = 服务人员_选择区域.locator("ons-list-item")

            # 检查元素数量
            count = 服务人员元素.count()
            if count == 0:
                logger.warning(f"没有可用的服务人员")
                return False
            else:
                # 选择第一个可用的服务人员
                元素 = 服务人员元素.nth(0)
                # 尝试滚动到元素并点击
                元素.scroll_into_view_if_needed()
                self.page.wait_for_timeout(300)
                元素.click()
                self.page.wait_for_timeout(500)
                # 判断选项被勾选 :等待icon被选中了
                元素.locator("i[ng-show='p.select']:not(.ng-hide)").wait_for()

                # 选择的服务人员姓名
                人员姓名 = 元素.inner_text().strip()
                logger.info(f"成功选择服务人员: {人员姓名}")
                return True


            # 遍历所有匹配的元素，找到可见的那个
            for i in range(count):
                try:
                    元素 = 人员文本.nth(i)
                    # 尝试滚动到元素并点击
                    元素.scroll_into_view_if_needed()
                    self.page.wait_for_timeout(300)
                    元素.click()
                    self.page.wait_for_timeout(500)
                    # 判断选项被勾选 :等待icon被选中了
                    元素.locator("i[ng-show='p.select']:not(.ng-hide)").wait_for()
                    logger.info(f"成功选择服务人员: {人员姓名}")
                    return True
                except Exception as e:
                    continue
        except Exception as e:
            logger.error(f"选择服务人员失败: {e}")
            return False

    def 点击确定(self):
        """点击确定按钮"""
        self.确定按钮.click()
        self.等待页面稳定()

    def 点击返回(self):
        """点击返回按钮"""
        self.page.locator("img[alt='ios-back-button-icon']").click()
        self.等待页面稳定()
