# -*- coding: utf-8 -*-
"""
人端-收银-商品开单-产品
"""
import allure
import pytest

from config import base_dir, config
from flows.人端.emp_cashier_flow import EmpCashierFlow


cashier_data = config.test_data_emp.开单测试数据.开卡.产品
signature_image_path = base_dir / "datas" / "test_data" / "bzh_hm.jpg"


@allure.feature("人端 - 收银模块")
@allure.story("收银 - 商品开单 - 产品")
class TestEmpCashierShangPinChanPin:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        customer_name = cashier_data["客户姓名"]
        self.flow_ke_hu_bao = module_flow_factory_fixture("客户宝")
        result_customer_detail = self.flow_ke_hu_bao.view_customer_detail(customer_name)
        if not result_customer_detail.success:
            pytest.skip(f"进入客户详情页失败：{result_customer_detail.message}")

        result_cashier = self.flow_ke_hu_bao.enter_customer_order_menu("收银")
        if not result_cashier["success"]:
            pytest.skip(f"进入收银页失败：{result_cashier['message']}")

        self.flow_emp_cashier = EmpCashierFlow(result_cashier["page"])
        result_cashier_init_page = self.flow_emp_cashier.cashier_init_page.验证在人端_收银_起始页()
        if not result_cashier_init_page["success"]:
            pytest.skip(f"未进入收银起始页：{result_cashier_init_page['message']}")

    @allure.title("测试人端-收银订单（商品开单-产品）")
    def test_cashier_shang_pin_chan_pin(self):
        product_name = cashier_data["开卡商品"]
        customer_name = cashier_data["客户姓名"]

        with allure.step("添加待收银商品"):
            res_add_product = self.flow_emp_cashier.select_product_to_cashier(product_name)
            assert res_add_product["success"], f"添加商品[{product_name}]失败：{res_add_product['message']}"
            assert int(res_add_product["selected_product_num"]) >= 1, (
                f"待收银商品[{product_name}]添加失败：已选数量为{res_add_product['selected_product_num']}"
            )
            product_type = res_add_product["product_type"]
            allure.attach(
                f"商品名称：{product_name}\n"
                f"商品类型：{product_type}\n"
                f"商品价格：{res_add_product['price']}\n"
                f"已选数量：{res_add_product['selected_product_num']}",
                name="已添加收银商品信息",
                attachment_type=allure.attachment_type.TEXT,
            )
            allure.attach(
                res_add_product["content"],
                name="收银起始页已添加商品内容",
                attachment_type=allure.attachment_type.TEXT,
            )

        with allure.step("提交收银订单进入收银结算页"):
            res_submit_order = self.flow_emp_cashier.submit_from_cashier_init_page()
            assert res_submit_order["success"], f"提交收银订单失败：{res_submit_order['message']}"
            total_price = res_submit_order["total_price"]
            allure.attach(
                f"收银订单总金额：{total_price}",
                name="收银订单提交结果",
                attachment_type=allure.attachment_type.TEXT,
            )

        with allure.step("整单支付"):
            res_pay_order = self.flow_emp_cashier.pay_order("微信")
            assert res_pay_order["success"], f"整单支付失败：{res_pay_order['message']}"
            allure.attach(
                res_pay_order["content"],
                name="整单支付后收银结算页内容",
                attachment_type=allure.attachment_type.TEXT,
            )

        with allure.step("分配业绩"):
            res_assign_achievement = self.flow_emp_cashier.assign_achievement()
            assert res_assign_achievement["success"], f"分配业绩失败：{res_assign_achievement['message']}"
            allure.attach(
                res_assign_achievement["content"],
                name="业绩分配后收银结算页内容",
                attachment_type=allure.attachment_type.TEXT,
            )

        with allure.step("确认收银"):
            res_confirm_cashier = self.flow_emp_cashier.confirm_cashier()
            assert res_confirm_cashier["success"], f"确认收银失败：{res_confirm_cashier['message']}"

        with allure.step("验证收银订单详情"):
            res_verify_order = self.flow_emp_cashier.verify_order_detail(
                customer_name,
                product_name,
                total_price,
                item_type_keyword=product_type,
            )
            assert res_verify_order["success"], f"收银订单详情校验失败：{res_verify_order['message']}"
            allure.attach(
                res_verify_order["content"],
                name="收银产品订单详情页内容",
                attachment_type=allure.attachment_type.TEXT,
            )
            allure.attach(
                self.flow_emp_cashier.page.screenshot(full_page=True),
                name="收银产品订单详情页截图",
                attachment_type=allure.attachment_type.PNG,
            )

        with allure.step("密码确认并上传签名完成消耗确认"):
            res_confirm_consume = self.flow_emp_cashier.confirm_consume_by_password_and_signature(
                config.env_data.base.base_pwd,
                str(signature_image_path),
            )
            assert res_confirm_consume["success"], f"收银单消耗确认失败：{res_confirm_consume['message']}"
            allure.attach(
                res_confirm_consume["content"],
                name="消耗确认后收银产品订单详情页内容",
                attachment_type=allure.attachment_type.TEXT,
            )
            allure.attach(
                self.flow_emp_cashier.page.screenshot(full_page=True),
                name="消耗确认后收银产品订单详情页截图",
                attachment_type=allure.attachment_type.PNG,
            )
