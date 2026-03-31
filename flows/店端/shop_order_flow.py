from pydoc import visiblename
from typing import Dict, Any

import allure
from allure_commons.utils import now
from numpy.f2py.crackfortran import true_intent_list

from config import logger
from dto_and_enum.订单.order_dto import SearchOrderResult
from page_objects.店端.主菜单.店端_主页 import 店端主页
from page_objects.店端.订单.店端_订单列表页 import 店端订单列表页
from utils.manage_api_biz_utils import ManageAPIBizUtils


class ShopOrderFlow:

    def __init__(self, page):
        self.page = page
        self.shop_main_page = 店端主页(page)
        self.order_list_page = 店端订单列表页(page)
        self._manage_api_biz_utils = None

    @property
    def manage_api_biz_utils(self):
        if self._manage_api_biz_utils is None:
            self._manage_api_biz_utils = ManageAPIBizUtils()
        return self._manage_api_biz_utils

    def navigate_to_order_list(self):
        """导航到订单列表页"""
        with allure.step("导航到订单列表"):
            self.page.get_by_role("menuitem", name="查单").click()
            self.page.wait_for_load_state("networkidle")
            logger.info("已导航到订单列表页")

    def search_order(self, search_conditions: Dict[str, str]) -> SearchOrderResult:
        try:

            self.page.get_by_role("textbox", name="客户名称/手机搜索").fill(search_conditions["关键字"])
            self.order_list_page.page.wait_for_timeout(3000)
            # self.page.locator('.el-scrollbar').wait_for(state="hidden", timeout=5000)
            # self.order_list_page.page.locator("el-scrollbar").is_visible(state="visible")
            result_count= self.page.get_by_role("option", name=search_conditions["关键字"]).count()
            if result_count>1:
                self.page.get_by_role("option", name=search_conditions["关键字"]).first.click()
            elif result_count == 1:
                self.page.get_by_role("option", name=search_conditions["关键字"]).click()
            else:
                logger.info(f"关键字没有查到数据: {search_conditions}")

            self.page.get_by_role("button", name="搜索").click()
            # 点击查询
            self.order_list_page.点击查询按钮()

            logger.info(f"已点击查询按钮，查询条件: {search_conditions}")

            # 获取查询结果
            order_list = self.order_list_page.获取表格数据()
            order_count = len(order_list)

            return SearchOrderResult(
                success=True,
                message="查询成功",
                order_list=order_list,
                order_count=order_count,
                search_conditions=search_conditions
            )
        except Exception as e:
            return SearchOrderResult(
                success=False,
                message=f"查询失败：{str(e)}",
                order_list=[],
                order_count=0,
                search_conditions=search_conditions,
                last_page_number=0
            )
