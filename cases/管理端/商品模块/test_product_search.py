import time

import allure
import pytest

from config import config, logger
from flows.管理端.product_flow import  ProductFlow


@allure.feature("管理端 - 商品管理")
@allure.story("商品查询")
class TestProductSearch:

    @pytest.fixture(autouse=True)
    def setup_flow(self, pages_manager):
        """初始化流程，登录并进入商品模块"""
        self.flow = ProductFlow(pages_manager.page)

        with allure.step("登录管理端"):
            self.flow.login(
                config.env_data.管理端数据.user,
                config.env_data.管理端数据.pwd
            )

        with allure.step("进入商品模块"):
            self.flow.enter_product_module()

    @allure.title("用配料状态查询")
    def test_search_by_product_prod_plstatus(self):
        """
        测试场景: 产品类型切换
        """
        items = ['全部', '基础护理', '产品','促销卡','储值卡']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result =self.flow.search_product_none("配料状态")

            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"筛选状态: 配料状态结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )


    @allure.title("用产品品牌查询")
    def test_search_by_product_prod_brand(self):
        """
        测试场景: 产品类型切换
        """
        items = ['全部', '基础护理', '产品', '促销卡', '储值卡']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.search_product_none("产品品牌")

            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"筛选状态: 产品品牌结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )


    @allure.title("用商品名称 / 价格查询")
    def test_search_by_product_prod_price(self):
        """
        测试场景: 产品类型切换
        """
        items = ['全部', '基础护理', '产品', '促销卡', '储值卡']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.search_product_none("商品名称/价格")

            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"筛选状态: 商品名称/价格结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

    @allure.title("用上架状态查询")
    def test_search_by_product_prod_sale(self):
        """
        测试场景: 产品类型切换
        """
        items = ['全部', '基础护理', '产品', '促销卡', '储值卡']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.search_product_none("上架状态")

            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"筛选状态: 上架状态结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

    @allure.title("用是否允许改价查询")
    def test_search_by_product_prod_change_price(self):
        """
        测试场景: 产品类型切换
        """
        items = ['全部', '基础护理', '产品', '促销卡']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.search_product_none("是否允许改价")

            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"筛选状态: 是否允许改价结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

    @allure.title("用小程序展示查询")
    def test_search_by_product_prod_mini(self):
        """
        测试场景: 产品类型切换
        """
        items = ['全部', '基础护理', '产品', '促销卡']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.search_product_none("小程序展示")

            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"筛选状态: 小程序展示结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

    @allure.title("用可售门店查询")
    def test_search_by_product_prod_sale_shop(self):
        """
        测试场景: 产品类型切换
        """
        items = ['全部', '基础护理', '产品', '促销卡']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.search_product_none("可售门店")

            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"筛选状态: 可售门店结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

    @allure.title("用可耗门店查询")
    def test_search_by_product_prod_use_shop(self):
        """
        测试场景: 产品类型切换
        """
        items = ['全部', '基础护理', '产品']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.search_product_none("可耗门店")

            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"筛选状态: 可耗门店结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )


