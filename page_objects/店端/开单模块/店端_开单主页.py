# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: 店端_开单主页.py
@time: 2026-04-03 11:02
"""
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, expect
import re

from config import logger
from driver.base_page import BasePage


class 店端_开单主页(BasePage):
    """店端开单主页"""

    def __init__(self, page):
        """初始化开单主页常用定位器。"""
        super().__init__(page)
        self.page = page
        self.客户选择输入框 = self.page.locator("div.customer-select")
        self.customer_search_container = self.page.locator("div.customer-select").first
        self.customer_search_input = self.customer_search_container.locator("input").first

    def 验证在开单主页(self):
        """验证是否在开单主页"""
        try:
            self.客户选择输入框.wait_for(state="visible")
            self.page.locator("div.right").locator("div.title").wait_for(state="visible")
            expect(self.page.locator("div.right").locator("div.title")).to_have_text("请选择开单内容")
            return True
        except Exception:
            return False

    def 切换开单类型(self, order_type: str):
        """
        切换开单类型
        :param order_type: 开单类型: 消耗、开卡、收银、充值、核销
        """
        开单类型按钮 = self.page.get_by_role("tab", name=order_type)
        开单类型按钮.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(200)
        expect(开单类型按钮).to_have_attribute("aria-selected", "true")
        logger.info(f"已切换到开单类型【{order_type}】")

    def search_and_select_customer(self, customer_keyword: str):
        """在开单页搜索并选中客户。"""
        self.customer_search_container.wait_for(state="visible")
        self.customer_search_input.wait_for(state="visible")
        self.customer_search_input.click()
        self.customer_search_input.fill(customer_keyword)
        self.customer_search_input.press("Enter")
        self.page.wait_for_timeout(300)
        customer_dropdown = self.page.locator(".el-select__popper:visible").filter(
            has_text=customer_keyword
        ).last
        customer_dropdown.wait_for(state="visible", timeout=5000)
        customer_option = customer_dropdown.locator(
            ".el-select-dropdown__item:not([style*='display: none'])"
        ).filter(has_text=customer_keyword).first
        customer_option.wait_for(state="visible", timeout=5000)
        customer_option.click()
        self.等待页面稳定()
        logger.info(f"开单页已选中客户: {customer_keyword}")

    def search_product_and_add_to_order(self, product_name: str):
        """在右侧开单内容区域搜索商品并点击 + 添加。"""
        content_area = self.page.locator("div.right").first
        content_area.wait_for(state="visible")

        search_input = content_area.locator("input[placeholder*='搜索']").first
        search_input.wait_for(state="visible")
        search_input.click()
        search_input.fill("")
        search_input.fill(product_name)

        search_button = content_area.get_by_role("button", name="搜索").first
        search_button.wait_for(state="visible")
        search_button.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

        if self._select_first_search_card_items(content_area, product_name) == 0:
            self._add_first_search_product(content_area, product_name)
        self.等待页面稳定()
        self.page.wait_for_timeout(500)
        self.confirm_discount_dialog_if_present()
        self.select_optional_package_items_if_present()
        logger.info(f"开单页已添加商品: {product_name}")

    def add_product_ingredient(self, ingredient_name: str, dosage: str = "1") -> bool:
        """消耗页：给已添加的第一个商品添加配料。"""
        self.page.get_by_text("添加商品配料").last.click()
        dialog = self.page.locator(".el-dialog:visible").filter(has_text="配料").last
        dialog.wait_for(state="visible")
        if self._has_selected_ingredients(dialog):
            dialog.get_by_role("button", name="取消").last.click()
            self.等待页面稳定()
            dialog.wait_for(state="hidden", timeout=3000)
            logger.info("消耗页配料弹窗已有默认配料，跳过配料添加")
            return False

        search_input = dialog.locator("input[placeholder*='搜索']").first
        search_input.fill(ingredient_name)
        dialog.get_by_role("button", name="搜索").first.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

        dialog.locator(".ingredient-list svg:visible").first.click(force=True)
        self.page.wait_for_timeout(300)

        dialog.locator("input:visible").last.fill(dosage)

        dialog.get_by_role("button", name="确认").last.click()
        self.等待页面稳定()
        dialog.wait_for(state="hidden", timeout=3000)
        logger.info(f"消耗页已添加商品配料: {ingredient_name}，单次用量: {dosage}")
        return True

    def add_product_ingredient_if_present(self, ingredient_name: str, dosage: str = "1") -> bool:
        """消耗页：如果商品展示配料入口，则添加配料；否则跳过。"""
        ingredient_button = self.page.get_by_text("添加商品配料").last
        try:
            ingredient_button.wait_for(state="visible", timeout=1500)
        except PlaywrightTimeoutError:
            logger.info("消耗页未展示添加商品配料入口，跳过配料添加")
            return False

        return self.add_product_ingredient(ingredient_name, dosage)

    def _has_selected_ingredients(self, dialog) -> bool:
        """判断配料弹窗右侧是否已有默认选中的配料。"""
        selected_text = dialog.inner_text(timeout=1000).split("已选配料", 1)[-1].split("取消", 1)[0]
        return bool(re.search(r"单次用量\s+\S+", selected_text))

    def add_consume_employee_performance(self, sales_employee: str = None, service_employee: str = None):
        """消耗页：为当前所有可见的卡项按弹窗实际岗位添加员工业绩。"""
        performance_buttons = self.page.get_by_text("添加员工业绩")
        performance_buttons.first.wait_for(state="visible")
        button_count = performance_buttons.count()

        for index in range(button_count - 1, -1, -1):
            performance_buttons.nth(index).click()
            self._confirm_consume_employee_performance_dialog(sales_employee, service_employee)

        logger.info(f"消耗页已为 {button_count} 个卡项完成员工业绩添加")

    def _confirm_consume_employee_performance_dialog(self, sales_employee: str = None, service_employee: str = None):
        """消耗页：确认当前员工业绩弹窗。"""
        dialog = self.page.locator(".el-dialog:visible").filter(has_text="员工业绩").last
        dialog.wait_for(state="visible")

        selected_employees = [
            employee
            for employee in [
                self._select_performance_employee_if_role_visible(dialog, "销售岗", sales_employee),
                self._select_performance_employee_if_role_visible(dialog, "服务岗", service_employee),
            ]
            if employee
        ]
        self.page.wait_for_timeout(500)
        dialog.get_by_role("button", name="确认").last.click()
        self.等待页面稳定()
        for employee_name in selected_employees:
            self._assert_visible_body_text(employee_name)

    def _confirm_cashier_employee_performance_dialog(self, sales_employee: str = None, service_employee: str = None):
        """收银结算页：确认当前员工业绩弹窗。"""
        self._confirm_consume_employee_performance_dialog(sales_employee, service_employee)

    def fill_consume_order_remark(self, order_remark: str):
        """消耗页：填写单据备注。"""
        remark_input = self.page.get_by_text("单据备注", exact=True).locator(
            "xpath=ancestor::*[.//textarea or .//input][1]"
        ).locator("textarea, input").last
        remark_input.wait_for(state="visible")
        remark_input.fill(order_remark)
        expect(remark_input).to_have_value(order_remark)
        logger.info(f"消耗页已填写单据备注: {order_remark}")

    def consume_settle_and_wait_order_detail(self):
        """消耗页：点击结算，进入订单明细页后停留 3 秒。"""
        settlement_button = self.page.get_by_role("button", name="结算").last
        settlement_button.wait_for(state="visible")
        expect(settlement_button).to_be_enabled(timeout=5000)
        settlement_button.click()
        self.等待页面稳定()
        self.assert_on_order_detail_page()
        self.page.wait_for_timeout(3000)
        logger.info("消耗页已点击结算并进入订单明细页，停留 3 秒")

    def assert_consume_order_detail(
            self,
            customer_name: str,
            product_name: str,
            order_remark: str,
    ):
        """消耗订单明细页：断言核心数据。"""
        self.assert_on_order_detail_page()
        detail_text = self._normalized_body_text()
        for field_name, expected_text in {
            "客户姓名": customer_name,
            "消耗商品": product_name,
            "单据备注": order_remark,
        }.items():
            assert expected_text in detail_text, (
                f"订单明细页未展示{field_name}【{expected_text}】，当前页面文本: {detail_text[:500]}"
            )
        logger.info("消耗订单明细页核心数据断言通过")

    def confirm_discount_dialog_if_present(self):
        """添加商品后如果出现选择折扣弹窗/抽屉，则直接确认。"""
        discount_dialog = self.page.locator(
            ".el-dialog:visible, .el-drawer:visible, .el-overlay:visible"
        ).filter(has_text="选择折扣").last
        try:
            discount_dialog.wait_for(state="visible", timeout=1500)
        except PlaywrightTimeoutError:
            return

        confirm_button = discount_dialog.get_by_role("button", name="确认").last
        confirm_button.wait_for(state="visible")
        confirm_button.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)
        logger.info("添加商品后出现选择折扣弹窗，已点击确认")

    def select_optional_package_items_if_present(self):
        """任选套卡添加商品后如果出现选择项目抽屉，则按提示数量选择项目。"""
        package_drawer = self.page.locator(
            ".el-drawer:visible, .el-dialog:visible, .el-overlay:visible"
        ).filter(has_text="购买的项目").last
        try:
            package_drawer.wait_for(state="visible", timeout=2000)
        except PlaywrightTimeoutError:
            return

        drawer_text = package_drawer.inner_text(timeout=5000)
        match = re.search(r"请选择\s*(\d+)\s*个购买的项目", drawer_text)
        if not match:
            raise AssertionError(f"任选套卡选择项目抽屉未找到购买数量提示，当前抽屉文本: {drawer_text[:500]}")

        need_select_count = int(match.group(1))
        project_options = package_drawer.locator("label.el-checkbox:visible").filter(has_not_text="全选")
        if project_options.count() < need_select_count:
            project_options = package_drawer.locator(".el-checkbox__input:not(.is-checked):visible")

        for index in range(need_select_count):
            option = project_options.nth(index)
            option.wait_for(state="visible")
            option.click()
            self.page.wait_for_timeout(500)

        confirm_button = package_drawer.get_by_role("button", name="确认").last
        confirm_button.wait_for(state="visible")
        confirm_button.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)
        logger.info(f"任选套卡选择项目抽屉已选择 {need_select_count} 个项目并确认")

    def _add_first_search_product(self, content_area, product_name: str):
        """搜索结果不是子项目卡片时，按原逻辑点击第一个商品的 +。"""
        product_row = content_area.locator(".prod-item:visible, .product-card:visible").filter(
            has_text=product_name
        ).first
        product_row.wait_for(state="visible")
        add_button = product_row.locator("svg:visible").last
        add_button.wait_for(state="visible")
        add_button.click(force=True)

    def _select_first_search_card_items(self, content_area, product_name: str) -> int:
        """搜索结果首个卡片有可选子项目时，选择一个或前两个，返回选择数量。"""
        try:
            first_card = self._first_search_result_card(content_area, product_name)
        except PlaywrightTimeoutError:
            return 0

        item_rows = []
        remaining_texts = first_card.get_by_text(re.compile(r"剩余\s*:\s*\d+"))
        for index in range(remaining_texts.count()):
            item_row = self._card_item_row_from_remaining_text(remaining_texts.nth(index))
            if item_row:
                item_rows.append(item_row)

        if item_rows:
            item_count = len(item_rows)
            for item_row in item_rows[:2]:
                self._click_card_item_add_button(item_row.locator("svg:visible").last)
        else:
            add_buttons = first_card.locator("svg:visible")
            item_count = add_buttons.count()
            for index in range(min(2, item_count)):
                self._click_card_item_add_button(add_buttons.nth(index))

        selected_count = min(2, item_count)
        if selected_count:
            logger.info(f"搜索结果首个卡片可选子项目数量为 {item_count}，已选择前 {selected_count} 个子项目")
        return selected_count

    def _click_card_item_add_button(self, add_button):
        """点击卡项的添加按钮并等待页面稳定。"""
        add_button.wait_for(state="visible", timeout=3000)
        add_button.click(force=True)
        self.等待页面稳定()
        self.page.wait_for_timeout(300)

    def _first_search_result_card(self, content_area, product_name: str):
        """获取搜索结果中的首个商品卡片。"""
        try:
            product_title = content_area.get_by_text(product_name, exact=True).first
            product_title.wait_for(state="visible", timeout=1000)
            first_card = product_title.locator(
                "xpath=ancestor::*[contains(normalize-space(.), '开卡日期') "
                "or contains(normalize-space(.), '剩余金额')][1]"
            )
        except PlaywrightTimeoutError:
            first_card = content_area.locator(
                ".product-card:visible, .prod-item:visible"
            ).filter(has_text=product_name).first

        first_card.wait_for(state="visible", timeout=1000)
        return first_card

    def _card_item_row_from_remaining_text(self, remaining_text):
        """根据“剩余”文本定位可点击的卡项行。"""
        try:
            item_row = remaining_text.locator(
                "xpath=ancestor::*[.//*[name()='svg'] and "
                "(contains(normalize-space(.), '¥') or contains(normalize-space(.), '￥'))][1]"
            )
            item_row_text = item_row.inner_text(timeout=500)
        except PlaywrightTimeoutError:
            return None

        if item_row_text.count("剩余") == 1 and ("¥" in item_row_text or "￥" in item_row_text):
            return item_row
        return None

    def click_settlement_button(self):
        """点击结算按钮并等待进入开卡结算页。"""
        settlement_button = self.page.get_by_role("button", name="结算").first
        settlement_button.wait_for(state="visible")
        try:
            expect(settlement_button).to_be_enabled(timeout=2000)
        except AssertionError:
            self.confirm_discount_dialog_if_present()
            expect(settlement_button).to_be_enabled(timeout=5000)
        settlement_button.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)
        self.verify_on_open_card_settlement_page()

    def verify_on_open_card_settlement_page(self):
        """验证进入开卡或收银结算页面。"""
        settlement_title = self.page.get_by_text(re.compile(r"^(开卡|收银)结算$")).first
        settlement_title.wait_for(state="visible")
        expect(settlement_title).to_be_visible()
        logger.info(f"已进入{settlement_title.inner_text()}页面")
        return True

    def whole_order_pay_by_wechat(self):
        """开卡结算页：整单支付，选择微信支付并确认。"""
        self.verify_on_open_card_settlement_page()

        self.page.get_by_text("整单支付", exact=True).click()
        self.page.wait_for_timeout(300)

        wechat_pay_text = self.page.get_by_text("微信支付", exact=True).last
        wechat_pay_text.wait_for(state="visible")
        wechat_pay_text.locator("xpath=ancestor::*[.//input][1]").locator("input").click()
        self.page.wait_for_timeout(300)

        wechat_pay_text.locator(
            "xpath=ancestor::*[@role='dialog' or contains(@class, 'el-dialog')][1]"
        ).get_by_role("button", name="确定").last.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)
        self.assert_wechat_payment_completed()
        logger.info("开卡结算页已完成整单微信支付选择")

    def add_employee_performance(self, sales_employee: str = None, service_employee: str = None):
        """开卡结算页：按弹窗实际出现的岗位添加员工业绩。"""
        self.verify_on_open_card_settlement_page()

        self.page.get_by_text("+ 添加员工业绩", exact=True).click()
        dialog = self.page.locator(".el-dialog:visible").filter(has_text="员工业绩").last
        dialog.wait_for(state="visible")

        selected_employees = [
            employee
            for employee in [
                self._select_performance_employee_if_role_visible(dialog, "销售岗", sales_employee),
                self._select_performance_employee_if_role_visible(dialog, "服务岗", service_employee),
            ]
            if employee
        ]
        self.page.wait_for_timeout(1000)
        dialog.get_by_role("button", name="确认").last.click()
        self.等待页面稳定()
        for employee_name in selected_employees:
            self._assert_visible_body_text(employee_name)
        logger.info("开卡结算页已完成员工业绩添加")

    def add_cashier_employee_performance(self, sales_employee: str = None, service_employee: str = None):
        """收银结算页：为当前所有可见卡项按弹窗实际岗位添加员工业绩。"""
        self.verify_on_open_card_settlement_page()

        performance_buttons = self.page.get_by_text("添加员工业绩")
        performance_buttons.first.wait_for(state="visible")
        button_count = performance_buttons.count()

        for index in range(button_count - 1, -1, -1):
            performance_buttons.nth(index).click()
            self._confirm_cashier_employee_performance_dialog(sales_employee, service_employee)

        logger.info(f"收银结算页已为 {button_count} 个卡项完成员工业绩添加")

    def has_cashier_unpaid_amount(self) -> bool:
        """收银结算页：判断当前单据是否仍有欠款。"""
        page_text = self._normalized_body_text()
        return "欠款：¥0" not in page_text

    def confirm_cashier_and_assert_card_item_order_detail(
            self,
            customer_name: str,
            card_item_name: str,
            order_remark: str,
    ):
        """收银结算页：点击确认收银，并断言卡项订单明细页数据。"""
        self.verify_on_open_card_settlement_page()
        confirm_cashier_button = self.page.get_by_role("button", name="确认收银").last
        confirm_cashier_button.wait_for(state="visible")
        expect(confirm_cashier_button).to_be_enabled(timeout=5000)
        confirm_cashier_button.click()
        self.等待页面稳定()
        try:
            expect(confirm_cashier_button).to_be_hidden(timeout=20000)
        except AssertionError as exc:
            page_text = self.page.locator("body").inner_text(timeout=5000)
            raise AssertionError(f"点击确认收银后仍停留在结算页，当前页面文本: {page_text[:500]}") from exc

        detail_text = self._normalized_body_text()
        assert "order/detail" in self.page.url or "订单" in detail_text, (
            f"确认收银后未进入订单明细页，当前URL: {self.page.url}，页面文本: {detail_text[:500]}"
        )

        expected_texts = {
            "客户姓名": customer_name,
            "收银卡项": card_item_name,
            "单据备注": order_remark,
        }
        body = self.page.locator("body")
        expect(body).to_contain_text("订单明细", timeout=20000)
        for field_name, expected_text in expected_texts.items():
            try:
                expect(body).to_contain_text(expected_text, timeout=20000)
            except AssertionError as exc:
                detail_text = self._normalized_body_text()
                raise AssertionError(
                    f"订单明细页未展示{field_name}【{expected_text}】，当前页面文本: {detail_text[:500]}"
                ) from exc

        detail_text = self._normalized_body_text()
        for field_name, expected_text in expected_texts.items():
            assert expected_text in detail_text, (
                f"订单明细页未展示{field_name}【{expected_text}】，当前页面文本: {detail_text[:500]}"
            )

    def fill_order_remark(self, order_remark: str):
        """开卡结算页：填写单据备注。"""
        self.verify_on_open_card_settlement_page()

        remark_input = self.page.get_by_text("单据备注", exact=True).locator(
            "xpath=ancestor::*[.//textarea or .//input][1]"
        ).locator("textarea, input").last
        remark_input.wait_for(state="visible")
        remark_input.fill(order_remark)
        expect(remark_input).to_have_value(order_remark)
        logger.info(f"开卡结算页已填写单据备注: {order_remark}")

    def confirm_cashier_and_assert_order_detail(
            self,
            customer_name: str = None,
            product_name: str = None,
            order_remark: str = None,
    ):
        """开卡结算页：点击确认收银，并断言订单明细页数据。"""
        self.verify_on_open_card_settlement_page()
        confirm_cashier_button = self.page.get_by_role("button", name="确认收银").last
        confirm_cashier_button.wait_for(state="visible")
        confirm_cashier_button.click()
        self.等待页面稳定()
        self.assert_cashier_confirmed(customer_name, product_name, order_remark)
        self.page.wait_for_timeout(2000)
        logger.info("开卡结算页已点击确认收银并完成订单明细断言")

    def revoke_open_card_order(self):
        """订单明细页：撤销开卡单。"""
        self._revoke_order_from_detail()
        logger.info("订单明细页已完成开卡单撤销")

    def revoke_consume_order(self):
        """订单明细页：撤销消耗单。"""
        self._revoke_order_from_detail()
        logger.info("订单明细页已完成消耗单撤销")

    def _revoke_order_from_detail(self):
        """订单明细页：点击撤销并确认。"""
        self.assert_on_order_detail_page()
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        self.page.wait_for_timeout(500)

        revoke_button = self.page.locator("button").filter(has_text="撤销").filter(
            has_not_text="撤销重录"
        ).last
        revoke_button.wait_for(state="visible")
        revoke_button.click()
        self.等待页面稳定()

        confirm_dialog = self.page.locator(
            ".el-dialog:visible, .el-overlay:visible, .el-message-box:visible"
        ).filter(has_text="撤销").last
        confirm_dialog.wait_for(state="visible")
        confirm_dialog.get_by_role("button", name="确认撤销").last.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(1000)
        self.assert_order_revoked()

    def assert_on_order_detail_page(self):
        """断言当前在订单明细页。"""
        page_text = self._normalized_body_text()
        assert "order/detail" in self.page.url or "订单" in page_text, (
            f"当前未在订单明细页，URL: {self.page.url}，页面文本: {page_text[:500]}"
        )

    def assert_wechat_payment_completed(self):
        """断言微信支付已选中且订单已全额支付。"""
        page_text = self._normalized_body_text()
        assert "微信支付" in page_text, f"未看到微信支付，当前页面文本: {page_text[:500]}"
        assert "欠款：¥0" in page_text, f"微信支付后欠款未归零，当前页面文本: {page_text[:500]}"

    def assert_cashier_confirmed(
            self,
            customer_name: str = None,
            product_name: str = None,
            order_remark: str = None,
    ):
        """断言确认收银后进入订单明细页，且核心订单数据正确。"""
        self.page.wait_for_timeout(1000)
        confirm_cashier_button = self.page.get_by_role("button", name="确认收银").last
        try:
            expect(confirm_cashier_button).to_be_hidden(timeout=20000)
        except AssertionError as exc:
            page_text = self._normalized_body_text()
            raise AssertionError(f"点击确认收银后仍停留在结算页，当前页面文本: {page_text[:500]}") from exc

        detail_text = self._normalized_body_text()
        assert "order/detail" in self.page.url or "订单" in detail_text, (
            f"确认收银后未进入订单明细页，当前URL: {self.page.url}，页面文本: {detail_text[:500]}"
        )

        expected_texts = {
            "客户姓名": customer_name,
            "开卡商品": product_name,
            "单据备注": order_remark,
        }
        for field_name, expected_text in expected_texts.items():
            if expected_text:
                assert expected_text in detail_text, (
                    f"订单明细页未展示{field_name}【{expected_text}】，当前页面文本: {detail_text[:500]}"
                )

        assert "微信支付" in detail_text, f"订单明细页未展示微信支付，当前页面文本: {detail_text[:500]}"

    def assert_order_revoked(self):
        """断言订单撤销成功。"""
        page_text = self._normalized_body_text()
        assert "已撤销" in page_text or "撤销成功" in page_text, (
            f"撤销开卡单后未看到撤销成功状态，当前页面文本: {page_text[:500]}"
        )

    def _normalized_body_text(self) -> str:
        """统一页面文本里的空白字符，方便做业务断言。"""
        return self.page.locator("body").inner_text(timeout=5000).replace("\xa0", "").replace(" ", "")

    def _select_performance_employee_if_role_visible(self, dialog, role_name: str, employee_name: str = None):
        """岗位存在时选择对应员工；岗位不存在则跳过。"""
        if not employee_name:
            return None

        role = dialog.get_by_text(role_name, exact=True).first
        try:
            role.wait_for(state="visible", timeout=1000)
        except PlaywrightTimeoutError:
            logger.info(f"员工业绩弹窗未出现【{role_name}】，跳过")
            return None

        role.click()
        self.page.wait_for_timeout(200)

        employee_candidates = [
            self.page.locator(
                ".el-select__popper:visible .el-select-dropdown__item:not([style*='display: none'])"
            ).filter(has_text=employee_name).first,
            self.page.locator(
                ".el-popper:visible .el-select-dropdown__item:not([style*='display: none'])"
            ).filter(has_text=employee_name).first,
            dialog.get_by_text(employee_name, exact=True).first,
        ]

        for employee in employee_candidates:
            try:
                employee.wait_for(state="visible", timeout=2000)
                employee.click()
                logger.info(f"员工业绩【{role_name}】已选择员工: {employee_name}")
                return employee_name
            except PlaywrightTimeoutError:
                continue

        raise AssertionError(f"员工业绩【{role_name}】未找到员工: {employee_name}")

    def _assert_visible_body_text(self, expected_text: str, timeout: int = 5000):
        """用 body.innerText 校验可见文本"""
        try:
            self.page.wait_for_function(
                "text => document.body.innerText.includes(text)",
                arg=expected_text,
                timeout=timeout,
            )
        except PlaywrightTimeoutError as exc:
            page_text = self._normalized_body_text()
            raise AssertionError(
                f"页面可见文本未展示【{expected_text}】，当前页面文本: {page_text[:500]}"
            ) from exc

    def search_product_add_and_settle(self, product_name: str):
        """搜索商品、点击 + 添加，并进入开卡结算页。"""
        self.search_product_and_add_to_order(product_name)
        self.click_settlement_button()
