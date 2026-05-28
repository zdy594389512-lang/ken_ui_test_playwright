# -*- coding: utf-8 -*-
"""
人端收银模块 case 层复用步骤
"""
import allure
import pytest

from config import base_dir, config
from flows.人端.emp_cashier_flow import EmpCashierFlow


signature_image_path = base_dir / "datas" / "test_data" / "bzh_hm.jpg"


def 初始化人端收银flow(test_instance, module_flow_factory_fixture, cashier_data):
    customer_name = cashier_data["客户姓名"]
    test_instance.flow_ke_hu_bao = module_flow_factory_fixture("客户宝")
    result_customer_detail = test_instance.flow_ke_hu_bao.view_customer_detail(customer_name)
    if not result_customer_detail.success:
        pytest.skip(f"进入客户详情页失败：{result_customer_detail.message}")

    result_cashier = test_instance.flow_ke_hu_bao.enter_customer_order_menu("收银")
    if not result_cashier["success"]:
        pytest.skip(f"进入收银页失败：{result_cashier['message']}")

    test_instance.flow_emp_cashier = EmpCashierFlow(result_cashier["page"])
    result_cashier_init_page = test_instance.flow_emp_cashier.cashier_init_page.验证在人端_收银_起始页()
    if not result_cashier_init_page["success"]:
        pytest.skip(f"未进入收银起始页：{result_cashier_init_page['message']}")


def 创建促销卡卡项收银订单并校验详情(
    test_instance,
    cashier_data,
    card_label: str,
    detail_any_keywords,
):
    card_name = cashier_data["开卡商品"]
    customer_name = cashier_data["客户姓名"]

    with allure.step(f"添加待收银{card_label}卡项"):
        res_add_card = test_instance.flow_emp_cashier.select_card_to_cashier(
            card_name,
            expected_item_names=detail_any_keywords,
        )
        assert res_add_card["success"], f"添加卡项[{card_name}]失败：{res_add_card['message']}"
        assert int(res_add_card["selected_card_num"]) >= 1, (
            f"待收银卡项[{card_name}]添加失败：已选数量为{res_add_card['selected_card_num']}"
        )
        allure.attach(
            f"卡项名称：{card_name}\n"
            f"起始页匹配内容：{', '.join(res_add_card.get('matched_keywords', []))}\n"
            f"搜索命中数量：{res_add_card['card_count']}\n"
            f"已选数量：{res_add_card['selected_card_num']}",
            name=f"已添加收银{card_label}信息",
            attachment_type=allure.attachment_type.TEXT,
        )
        allure.attach(
            res_add_card["content"],
            name=f"收银起始页已添加{card_label}内容",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("提交收银订单进入收银结算页"):
        res_submit_order = test_instance.flow_emp_cashier.submit_from_cashier_init_page()
        assert res_submit_order["success"], f"提交收银订单失败：{res_submit_order['message']}"
        total_price = res_submit_order["total_price"]
        allure.attach(
            f"收银订单应付金额：{total_price}\n支付方式：疗程卡支付",
            name=f"{card_label}收银提交结果",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("确认疗程卡支付已生效"):
        res_card_payment = test_instance.flow_emp_cashier.verify_therapy_card_payment()
        assert res_card_payment["success"], f"疗程卡支付校验失败：{res_card_payment['message']}"
        allure.attach(
            res_card_payment["content"],
            name=f"疗程卡支付后{card_label}收银结算页内容",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("分配业绩"):
        res_assign_achievement = test_instance.flow_emp_cashier.assign_achievement()
        assert res_assign_achievement["success"], f"分配业绩失败：{res_assign_achievement['message']}"
        allure.attach(
            res_assign_achievement["content"],
            name=f"业绩分配后{card_label}收银结算页内容",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("确认收银"):
        res_confirm_cashier = test_instance.flow_emp_cashier.confirm_cashier()
        assert res_confirm_cashier["success"], f"确认收银失败：{res_confirm_cashier['message']}"

    with allure.step(f"验证{card_label}收银订单详情"):
        res_verify_order = test_instance.flow_emp_cashier.verify_order_detail(
            customer_name,
            card_name,
            total_price,
            payment_keyword="疗程卡支付",
            item_type_keyword="",
            detail_any_keywords=detail_any_keywords,
            require_item_name=False,
        )
        if not res_verify_order["success"]:
            allure.attach(
                test_instance.flow_emp_cashier.cashier_order_detail_page.获取订单详情内容(),
                name=f"{card_label}收银订单详情页失败时内容",
                attachment_type=allure.attachment_type.TEXT,
            )
            附加当前页面截图(test_instance, f"{card_label}收银订单详情页失败时截图")
        assert res_verify_order["success"], f"收银订单详情校验失败：{res_verify_order['message']}"
        allure.attach(
            res_verify_order["content"],
            name=f"{card_label}收银订单详情页内容",
            attachment_type=allure.attachment_type.TEXT,
        )
        assert res_verify_order["matched_keywords"], (
            f"订单详情页未包含{card_label}任一实际消耗项目：{detail_any_keywords}"
        )
        allure.attach(
            "\n".join(res_verify_order["matched_keywords"]),
            name=f"本次{card_label}实际收银项目",
            attachment_type=allure.attachment_type.TEXT,
        )
        附加当前页面截图(test_instance, f"{card_label}收银订单详情页截图")


def 密码签名确认收银单(test_instance, card_label: str):
    with allure.step("密码确认并上传签名完成消耗确认"):
        res_confirm_consume = test_instance.flow_emp_cashier.confirm_consume_by_password_and_signature(
            config.env_data.base.base_pwd,
            str(signature_image_path),
        )
        assert res_confirm_consume["success"], f"收银单消耗确认失败：{res_confirm_consume['message']}"
        allure.attach(
            res_confirm_consume["content"],
            name=f"消耗确认后{card_label}收银订单详情页内容",
            attachment_type=allure.attachment_type.TEXT,
        )
        附加当前页面截图(test_instance, f"消耗确认后{card_label}收银订单详情页截图")


def 附加当前页面截图(test_instance, name: str):
    allure.attach(
        test_instance.flow_emp_cashier.page.screenshot(full_page=True),
        name=name,
        attachment_type=allure.attachment_type.PNG,
    )
