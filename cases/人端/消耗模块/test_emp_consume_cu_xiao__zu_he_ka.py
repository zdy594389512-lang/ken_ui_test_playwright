# -*- coding: utf-8 -*-
"""
人端-消耗模块-促销卡-组合卡
"""
import allure
import pytest

from config import base_dir, config
from flows.人端.emp_consume_flow import EmpConsumeFlow


consume_data = config.test_data_emp.开单测试数据.开卡.促销卡_组合卡
consume_item_names = ["魔鬼糖", "面部补水护理", "面部瑜伽"]
signature_image_path = base_dir / "datas" / "test_data" / "bzh_hm.jpg"


@allure.feature("人端 - 消耗模块")
@allure.story("消耗 - 促销卡-组合卡")
class TestEmpConsumeCuXiaoZuHeKa:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        global consume_data

        customer_name = consume_data["客户姓名"]
        self.flow_ke_hu_bao = module_flow_factory_fixture("客户宝")
        result_customer_detail = self.flow_ke_hu_bao.view_customer_detail(customer_name)
        if not result_customer_detail.success:
            pytest.skip(f"进入客户详情页失败：{result_customer_detail.message}")

        result_consume = self.flow_ke_hu_bao.enter_customer_order_menu("消耗")
        if not result_consume["success"]:
            pytest.skip(f"进入消耗页失败：{result_consume['message']}")

        self.flow_emp_consume = EmpConsumeFlow(result_consume["page"])

        result_consume_init_page = self.flow_emp_consume.consume_init_page.验证在人端_消耗_起始页()
        if not result_consume_init_page["success"]:
            pytest.skip(f"未进入消耗起始页：{result_consume_init_page['message']}")

    @allure.title("测试人端-消耗订单（促销卡-组合卡）")
    def test_consume_cu_xiao__zu_he_ka(self):
        """测试消耗 - 促销卡-组合卡"""
        global consume_data
        card_name = consume_data["开卡商品"]

        self._创建促销卡组合卡消耗订单并校验详情(card_name)

        with allure.step("密码确认并上传签名完成消耗"):
            res_confirm_consume = self.flow_emp_consume.confirm_consume_by_password_and_signature(
                config.env_data.base.base_pwd,
                str(signature_image_path),
            )
            assert res_confirm_consume["success"], f"签名确认消耗失败：{res_confirm_consume['message']}"
            allure.attach(
                res_confirm_consume["content"],
                name="签名确认后促销卡-组合卡消耗订单详情页内容",
                attachment_type=allure.attachment_type.TEXT,
            )
            self._附加当前页面截图("签名确认后促销卡-组合卡消耗订单详情页截图")

    @allure.title("测试人端-消耗订单（促销卡-组合卡）-撤销消耗")
    def test_consume_cu_xiao__zu_he_ka_revoke(self):
        """测试消耗 - 促销卡-组合卡 - 撤销消耗"""
        global consume_data
        card_name = consume_data["开卡商品"]

        self._创建促销卡组合卡消耗订单并校验详情(card_name)

        with allure.step("撤销消耗订单"):
            res_revoke_order = self.flow_emp_consume.revoke_order()
            assert res_revoke_order["success"], f"撤销消耗订单失败：{res_revoke_order['message']}"
            allure.attach(
                res_revoke_order["content"],
                name="撤销后促销卡-组合卡消耗订单详情页内容",
                attachment_type=allure.attachment_type.TEXT,
            )
            self._附加当前页面截图("撤销后促销卡-组合卡消耗订单详情页截图")

    def _创建促销卡组合卡消耗订单并校验详情(self, card_name: str):
        global consume_item_names
        with allure.step("添加待消耗促销卡-组合卡"):
            res_add_card = self.flow_emp_consume.select_card_to_consume(card_name)
            assert res_add_card["success"], f"添加卡项[{card_name}]失败：{res_add_card['message']}"
            allure.attach(
                f"待消耗促销卡-组合卡：{card_name}\n搜索结果条数：{res_add_card['card_count']}\n已选数量：{res_add_card['selected_card_num']}",
                name="已添加促销卡-组合卡信息",
                attachment_type=allure.attachment_type.TEXT,
            )

        with allure.step("分配业绩"):
            res_assign_achievement = self.flow_emp_consume.assign_achievement()
            assert res_assign_achievement["success"], f"分配业绩失败：{res_assign_achievement['message']}"

        with allure.step("结算消耗订单"):
            res_settle_order = self.flow_emp_consume.settle_order()
            assert res_settle_order["success"], f"结算消耗订单失败：{res_settle_order['message']}"

        with allure.step("验证促销卡-组合卡消耗订单详情"):
            res_verify_order = self.flow_emp_consume.verify_order_detail(
                card_name,
                detail_any_keywords=consume_item_names,
            )
            assert res_verify_order["success"], f"消耗订单详情校验失败：{res_verify_order['message']}"
            allure.attach(
                res_verify_order["content"],
                name="促销卡-组合卡消耗订单详情页内容",
                attachment_type=allure.attachment_type.TEXT,
            )
            assert res_verify_order["matched_keywords"], (
                f"订单详情页未包含促销卡-组合卡任一消耗项目：{consume_item_names}"
            )
            allure.attach(
                "\n".join(res_verify_order["matched_keywords"]),
                name="本次促销卡-组合卡实际消耗项目",
                attachment_type=allure.attachment_type.TEXT,
            )
            self._附加当前页面截图("促销卡-组合卡消耗订单详情页截图")
        return res_verify_order

    def _附加当前页面截图(self, name: str):
        allure.attach(
            self.flow_emp_consume.page.screenshot(full_page=True),
            name=name,
            attachment_type=allure.attachment_type.PNG,
        )
