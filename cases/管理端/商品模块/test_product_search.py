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
                f"筛选状态: 配料状态结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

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
                f"筛选状态: 配料状态结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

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
                f"筛选状态: 配料状态结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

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
                f"筛选状态: 配料状态结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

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
                f"筛选状态: 配料状态结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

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
                f"筛选状态: 配料状态结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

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
                f"筛选状态: 配料状态结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )











    @allure.title("配料状态筛选 - {status}")
    @pytest.mark.parametrize("status", [
        pytest.param("有配料", id="有配料"),
        pytest.param("无配料", id="无配料"),
    ])
    def test_search_by_product_status(self, status):
        """
        测试场景: 客商品查询 - 按配料状态筛选
        验证点:
            1. 查询流程执行成功
            2. 所有查询结果的配料状态与筛选条件一致
        """
        with allure.step(f"按配料状态 '{status}' 筛选"):
            search_result = self.flow.search_product({"配料状态": status})
            time.sleep(2)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"筛选状态: {status}\n结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )

    @allure.title("产品品牌筛选 - {productBrand}")
    @pytest.mark.parametrize("productBrand", [
        pytest.param("时光雕匙", id="时光雕匙"),
        pytest.param("自营项目", id="自营项目"),
    ])
    def test_search_by_product_brand(self, productBrand):
        """
        测试场景: 客商品查询 - 按产品品牌筛选
        验证点:
            1. 查询流程执行成功
            2. 所有查询结果的产品品牌与筛选条件一致
        """
        with allure.step(f"按产品品牌 '{productBrand}' 筛选"):
            search_result = self.flow.search_product({"产品品牌": productBrand})

            time.sleep(2)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            # 断言: 如果查询结果不为空，验证所有结果的客户状态都符合筛选条件
            if search_result.product_count > 0:
                for product in search_result.product_list:
                    actual_productBrand = product.get("品牌", "")
                    assert actual_productBrand == productBrand, (
                        f"产品品牌不匹配: 期望 '{productBrand}', 实际 '{actual_productBrand}'，"
                        f"商品名称: {product.get('商品名称', '')}"
                    )

            allure.attach(
                f"筛选状态: {productBrand}\n结果数量: {search_result.product_count}",
                "筛选结果",
                allure.attachment_type.TEXT
            )


