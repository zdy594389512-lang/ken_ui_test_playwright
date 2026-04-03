# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: shop_open_order_flow.py
@time: 2026-04-03 10:55
"""
from page_objects.店端.主菜单.店端_主页 import 店端主页
from page_objects.店端.开单模块.店端_开单主页 import 店端_开单主页


class ShopOpenOrderFlow:
    """店端开单业务流程封装"""

    def __init__(self, page):
        self.page = page
        self.shop_main_page = 店端主页(page)
        self.open_order_main_page = 店端_开单主页(page)
        self._manage_api_biz_utils = None

    def switch_open_order_type(self, order_type: str):
        """切换开单类型"""
        self.open_order_main_page.切换开单类型(order_type)
