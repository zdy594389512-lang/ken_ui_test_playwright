# -*- coding: utf-8 -*-
"""
人端-消耗模块-促销卡-分组任选卡
"""
import allure
import pytest

from config import config
from cases.人端.消耗模块.emp_consume_case_helper import (
    初始化人端消耗flow,
    创建促销卡消耗订单并校验详情,
    密码签名确认消耗,
    撤销消耗订单,
)


consume_data = config.test_data_emp.开单测试数据.开卡.促销卡_分组任选卡
card_label = "促销卡-分组任选卡"
consume_item_names = ["面部补水护理", "面部瑜伽", "魔鬼糖", "棒棒糖", "阿华牌面膜"]


@allure.feature("人端 - 消耗模块")
@allure.story("消耗 - 促销卡-分组任选卡")
class TestEmpConsumeCuXiaoFenZuRenXuanKa:

    @pytest.fixture(autouse=True)
    def setup_flow(self, module_flow_factory_fixture):
        初始化人端消耗flow(self, module_flow_factory_fixture, consume_data)

    @allure.title("测试人端-消耗订单（促销卡-分组任选卡）")
    def test_consume_cu_xiao__fen_zu_ren_xuan_ka(self):
        """测试消耗 - 促销卡-分组任选卡"""
        card_name = consume_data["开卡商品"]
        创建促销卡消耗订单并校验详情(
            self,
            card_name,
            card_label,
            detail_any_keywords=consume_item_names,
        )
        密码签名确认消耗(self, card_label)

    @allure.title("测试人端-消耗订单（促销卡-分组任选卡）-撤销消耗")
    def test_consume_cu_xiao__fen_zu_ren_xuan_ka_revoke(self):
        """测试消耗 - 促销卡-分组任选卡 - 撤销消耗"""
        card_name = consume_data["开卡商品"]
        创建促销卡消耗订单并校验详情(
            self,
            card_name,
            card_label,
            detail_any_keywords=consume_item_names,
        )
        撤销消耗订单(self, card_label)
