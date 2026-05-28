# -*- coding: utf-8 -*-
"""
人端-收银-卡项开单-促销卡-任选套卡
"""
import allure
import pytest

from config import config
from cases.人端.收银模块.emp_cashier_case_helper import (
    初始化人端收银flow,
    创建促销卡卡项收银订单并校验详情,
    密码签名确认收银单,
)


cashier_data = config.test_data_emp.开单测试数据.开卡.促销卡_任选套卡
card_label = "促销卡-任选套卡"
consume_item_names = ["魔鬼糖", "棒棒糖", "阿华牌面膜", "面部补水护理", "面部瑜伽", "平分固定奖励产品"]


@allure.feature("人端 - 收银模块")
@allure.story("收银 - 卡项开单 - 促销卡-任选套卡")
class TestEmpCashierKaXiangCuXiaoRenXuanTaoKa:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        初始化人端收银flow(self, module_flow_factory_fixture, cashier_data)

    @allure.title("测试人端-收银订单（卡项开单-促销卡-任选套卡）")
    def test_cashier_ka_xiang_cu_xiao__ren_xuan_tao_ka(self):
        创建促销卡卡项收银订单并校验详情(
            self,
            cashier_data,
            card_label,
            detail_any_keywords=consume_item_names,
        )
        密码签名确认收银单(self, card_label)
