# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: asserts.py
@time: 2026-01-12 17:58
"""
from playwright.sync_api import expect

from driver.base_page import BasePage


class 断言(BasePage):

    @staticmethod
    def 元素可见(locator):
        """
        断言元素存在可见
        :param locator:
        :return:
        """
        if locator is None:
            raise AssertionError("元素定位器不能为空")
        expect(locator).to_be_visible()

    @staticmethod
    def 元素包含文本(locator, text):
        """
        断言元素存在文本
        :param locator:
        :param text:
        :return:
        """
        if locator is None:
            raise AssertionError("元素定位器不能为空")
        expect(locator).to_contain_text(text)

    @staticmethod
    def 元素被隐藏(locator):
        """
        断言元素被隐藏
        :param locator:
        :return:
        """
        if locator is None:
            raise AssertionError("元素定位器不能为空")
        expect(locator).to_be_hidden()
