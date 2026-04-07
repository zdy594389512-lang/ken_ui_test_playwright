from typing import List, Dict, Any

from config import logger
from driver.base_page import BasePage


class 店端_查单_订单列表页(BasePage):

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.订单列表 = page.get_by_text("订单列表").first
        self.搜索按钮 = page.get_by_role("button", name="搜索")
        self.表格行 = page.locator("table tbody tr")
        # 搜索区域 - 查找页面中所有el-input下的输入框
        self.关键字输入框 =page.get_by_role("textbox", name="客户名称/手机搜索").first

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

    def 获取表格数据(self) -> List[Dict[str, Any]]:
        orders = []
        rows = self.表格行.all()

        for row in rows:
            try:
                cells = row.locator("td").all()
                logger.info(f"当前行数据: {[cell.inner_text() for cell in cells]}")
                if len(cells) >= 8:
                    order = {
                        "订单号": cells[0].inner_text(),
                        "订单日期": cells[1].inner_text(),
                        "客户": cells[2].inner_text() if len(cells) > 2 else "",
                        "手机号": cells[3].inner_text() if len(cells) > 3 else "",
                        "订单类型": cells[4].inner_text() if len(cells) > 4 else "",
                    }
                    orders.append(order)
                    logger.info(f"成功解析客户数据: {order}")
            except Exception as e:
                logger.warning(f"解析表格行失败: {str(e)}")
                continue
        logger.info(f"成功解析 {len(orders)} 条客户数据")
        return orders

    def 验证在订单列表页(self) -> bool:
        logger.info(f"现在验证是否在订单列表页！")
        self.订单列表.wait_for(state="visible", timeout=5000)
        return "/orderList" in self.page.url