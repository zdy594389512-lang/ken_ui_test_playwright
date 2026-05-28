# -*- coding: utf-8 -*-
"""
人端消耗模块 case 层复用步骤
"""
import allure
import pytest

from config import base_dir, config
from flows.人端.emp_consume_flow import EmpConsumeFlow


signature_image_path = base_dir / "datas" / "test_data" / "bzh_hm.jpg"


def 初始化人端消耗flow(test_instance, module_flow_factory_fixture, consume_data):
    customer_name = consume_data["客户姓名"]
    test_instance.flow_ke_hu_bao = module_flow_factory_fixture("客户宝")
    result_customer_detail = test_instance.flow_ke_hu_bao.view_customer_detail(customer_name)
    if not result_customer_detail.success:
        pytest.skip(f"进入客户详情页失败：{result_customer_detail.message}")

    result_consume = test_instance.flow_ke_hu_bao.enter_customer_order_menu("消耗")
    if not result_consume["success"]:
        pytest.skip(f"进入消耗页失败：{result_consume['message']}")

    test_instance.flow_emp_consume = EmpConsumeFlow(result_consume["page"])

    result_consume_init_page = test_instance.flow_emp_consume.consume_init_page.验证在人端_消耗_起始页()
    if not result_consume_init_page["success"]:
        pytest.skip(f"未进入消耗起始页：{result_consume_init_page['message']}")


def 创建促销卡消耗订单并校验详情(
    test_instance,
    card_name: str,
    card_label: str,
    detail_keywords=None,
    detail_any_keywords=None,
):
    with allure.step(f"添加待消耗{card_label}"):
        res_add_card = test_instance.flow_emp_consume.select_card_to_consume(card_name)
        assert res_add_card["success"], f"添加卡项[{card_name}]失败：{res_add_card['message']}"
        allure.attach(
            f"待消耗{card_label}：{card_name}\n"
            f"搜索结果条数：{res_add_card['card_count']}\n"
            f"已选数量：{res_add_card['selected_card_num']}",
            name=f"已添加{card_label}信息",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("分配业绩"):
        res_assign_achievement = test_instance.flow_emp_consume.assign_achievement()
        assert res_assign_achievement["success"], f"分配业绩失败：{res_assign_achievement['message']}"

    with allure.step("结算消耗订单"):
        res_settle_order = test_instance.flow_emp_consume.settle_order()
        if not res_settle_order["success"]:
            allure.attach(
                test_instance.flow_emp_consume.consume_init_page.获取消耗起始页内容(),
                name=f"{card_label}消耗结算失败时页面内容",
                attachment_type=allure.attachment_type.TEXT,
            )
            附加当前页面截图(test_instance, f"{card_label}消耗结算失败时截图")
        assert res_settle_order["success"], f"结算消耗订单失败：{res_settle_order['message']}"
        allure.attach(
            f"结算重试次数：{res_settle_order.get('retry_count', 0)}",
            name=f"{card_label}消耗结算结果",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step(f"验证{card_label}消耗订单详情"):
        res_verify_order = test_instance.flow_emp_consume.verify_order_detail(
            card_name,
            detail_keywords=detail_keywords,
            detail_any_keywords=detail_any_keywords,
        )
        if not res_verify_order["success"]:
            allure.attach(
                test_instance.flow_emp_consume.consume_order_detail_page.获取订单详情内容(),
                name=f"{card_label}消耗订单详情页失败时内容",
                attachment_type=allure.attachment_type.TEXT,
            )
            附加当前页面截图(test_instance, f"{card_label}消耗订单详情页失败时截图")
        assert res_verify_order["success"], f"消耗订单详情校验失败：{res_verify_order['message']}"
        allure.attach(
            res_verify_order["content"],
            name=f"{card_label}消耗订单详情页内容",
            attachment_type=allure.attachment_type.TEXT,
        )
        if detail_any_keywords:
            assert res_verify_order["matched_keywords"], (
                f"订单详情页未包含{card_label}任一消耗项目：{detail_any_keywords}"
            )
            allure.attach(
                "\n".join(res_verify_order["matched_keywords"]),
                name=f"本次{card_label}实际消耗项目",
                attachment_type=allure.attachment_type.TEXT,
            )
        附加当前页面截图(test_instance, f"{card_label}消耗订单详情页截图")
    return res_verify_order


def 密码签名确认消耗(test_instance, card_label: str):
    with allure.step("密码确认并上传签名完成消耗"):
        res_confirm_consume = test_instance.flow_emp_consume.confirm_consume_by_password_and_signature(
            config.env_data.base.base_pwd,
            str(signature_image_path),
        )
        assert res_confirm_consume["success"], f"签名确认消耗失败：{res_confirm_consume['message']}"
        allure.attach(
            res_confirm_consume["content"],
            name=f"签名确认后{card_label}消耗订单详情页内容",
            attachment_type=allure.attachment_type.TEXT,
        )
        附加当前页面截图(test_instance, f"签名确认后{card_label}消耗订单详情页截图")


def 撤销消耗订单(test_instance, card_label: str):
    with allure.step("撤销消耗订单"):
        res_revoke_order = test_instance.flow_emp_consume.revoke_order()
        assert res_revoke_order["success"], f"撤销消耗订单失败：{res_revoke_order['message']}"
        allure.attach(
            res_revoke_order["content"],
            name=f"撤销后{card_label}消耗订单详情页内容",
            attachment_type=allure.attachment_type.TEXT,
        )
        附加当前页面截图(test_instance, f"撤销后{card_label}消耗订单详情页截图")


def 附加当前页面截图(test_instance, name: str):
    allure.attach(
        test_instance.flow_emp_consume.page.screenshot(full_page=True),
        name=name,
        attachment_type=allure.attachment_type.PNG,
    )
