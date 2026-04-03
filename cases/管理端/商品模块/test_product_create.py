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

    @pytest.fixture
    def check_and_cleanup_product(self):
        # 获取待创建商品和编码
        product_info = config.test_data_manage.商品测试数据.新增产品
        product_name = product_info["商品名称"]
        product_code = product_info["商品编号"]

        # 前置：检查商品是否已存在
        with allure.step(f"前置检查：是否已存在商品（商品名称: {product_name}）"):
            search_result = self.flow.search_product_name(product_name)
            if search_result.success and search_result.product_count > 0:
                # 检查是否有匹配商品名称
                existing_products = [
                    c for c in search_result.product_list
                    if c.get("商品名称") == product_name
                ]
                if existing_products:
                    logger.warning(f"商品名称 {product_name} 已存在商品: {existing_products}")
                    allure.attach(
                        f"商品名称: {product_name}\n"
                        f"现有商品名称: {existing_products}",
                        "商品名称已存在警告",
                        allure.attachment_type.TEXT
                    )
                    # 跳过后续测试
                    pytest.skip(f"已存在商品名称 {product_name} 的商品，跳过新建客户的测试")

        yield product_info  # 执行测试

        # 后置：清理 - 按商品名称查找并删除
        with allure.step(f"后置清理：删除测试创建的商品（商品名称: {product_name}）"):
            try:
                # 先搜索该客户
                search_result = self.flow.search_product_name(product_name)
                if search_result.success and search_result.product_count > 0:
                    # 找到匹配的商品
                    target_product = None
                    for product in search_result.product_list:
                        if product.get("商品名称") == product_name:
                            target_product = product
                            break

                    if target_product:
                        product_name = target_product.get("商品名称", "")
                        logger.info(f"找到待删除商品: {product_name}, 商品名称: {product_name}")

                        self.flow.delete_product(product_name)

                        allure.attach(
                            f"商品名称: {product_name}\n"
                            f"商品编号: {product_code}",
                            "已删除的商品信息",
                            allure.attachment_type.TEXT
                        )
                    else:
                        logger.info(f"未找到商品编号 {product_code} 的商品，无需清理")
                else:
                    logger.info(f"未找到商品编号 {product_code} 的商品，无需清理")
            except Exception as e:
                logger.error(f"清理客户时出错: {str(e)}")
                allure.attach(str(e), "清理失败错误信息", allure.attachment_type.TEXT)

    @allure.title("录入新商品信息并保存提交")
    def test_create_product(self,check_and_cleanup_product):
        """
        测试场景: 产品类型切换
        """

        # 准备测试数据
        product_info = check_and_cleanup_product

        items = ['产品','基础护理']

        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.create_product(item,product_info)
            self.flow.search_product_name(product_info['商品名称']+item)
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.保存并上架()
            self.flow.search_product_name(product_info['商品名称']+item)
            self.flow.edit_product_page.下架()
            self.flow.edit_product_page.点击进入详情页(product_info['商品名称']+item)
            self.flow.edit_product_page.删除()
            time.sleep(2)
            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"商品名称: {product_info['商品名称']+item}\n"
                f"商品编号: {product_info['商品编号']}\n"
                f"创建结果: {search_result.message}",
                "商品创建信息",
                allure.attachment_type.TEXT
            )

    @allure.title("录入次卡并保存提交")
    def test_create_times_card_success(self,check_and_cleanup_product):
        """
                测试场景：新增次卡 - 标准流程
                验证点:
                    1. 新增流程执行成功
                    2. 商品信息正确
                """
        # 准备测试数据
        product_info = check_and_cleanup_product

        items = ['促销']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.create_times_card(item,product_info)
            self.flow.search_product_name(product_info['商品名称2'])
            self.flow.edit_product_page.搜索并添加卡项()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.保存并上架()
            self.flow.search_product_name(product_info['商品名称2'])
            self.flow.edit_product_page.下架()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.次卡删除()
            time.sleep(2)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"商品名称: {product_info['商品名称2'] + item}\n"
                f"商品编号: {product_info['商品编号2']}\n"
                f"创建结果: {search_result.message}",
                "商品创建信息",
                allure.attachment_type.TEXT
            )

    @allure.title("录入组合卡并保存提交")
    def test_create_combination_card_success(self, check_and_cleanup_product):
        """
                测试场景：新增组合卡 - 标准流程
                验证点:
                    1. 新增流程执行成功
                    2. 商品信息正确
                """
        # 准备测试数据
        product_info = check_and_cleanup_product

        items = ['促销']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.create_combination_card(item, product_info)
            self.flow.search_product_name(product_info['商品名称2'])
            # self.flow.edit_product_page.搜索并添加多个卡项_组合卡()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.保存并上架()
            self.flow.search_product_name(product_info['商品名称2'])
            self.flow.edit_product_page.下架()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.次卡删除()
            time.sleep(2)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"商品名称: {product_info['商品名称2'] + item}\n"
                f"商品编号: {product_info['商品编号2']}\n"
                f"创建结果: {search_result.message}",
                "商品创建信息",
                allure.attachment_type.TEXT
            )

    @allure.title("录入任选次卡并保存提交")
    def test_optional_card_success(self, check_and_cleanup_product):
        """
                测试场景：新增任选次卡 - 标准流程
                验证点:
                    1. 新增流程执行成功
                    2. 商品信息正确
                """

        # 准备测试数据
        product_info = check_and_cleanup_product

        items = ['促销']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.create_optional_card(item, product_info)
            self.flow.search_product_name(product_info['商品名称2'])
            # self.flow.edit_product_page.搜索并添加多个卡项_组合卡()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.保存并上架()
            self.flow.search_product_name(product_info['商品名称2'])
            self.flow.edit_product_page.下架()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.次卡删除()
            time.sleep(2)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"商品名称: {product_info['商品名称2'] + item}\n"
                f"商品编号: {product_info['商品编号2']}\n"
                f"创建结果: {search_result.message}",
                "商品创建信息",
                allure.attachment_type.TEXT
            )

    @allure.title("录入任选套卡并保存提交")
    def test_bundle_card_success(self, check_and_cleanup_product):
        """
                测试场景：新增任选套卡 - 标准流程
                验证点:
                    1. 新增流程执行成功
                    2. 商品信息正确
                """

        # 准备测试数据
        product_info = check_and_cleanup_product

        items = ['促销']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.create_bundle_card(item, product_info)
            self.flow.search_product_name(product_info['商品名称2'])
            # self.flow.edit_product_page.搜索并添加多个卡项_组合卡()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.保存并上架()
            self.flow.search_product_name(product_info['商品名称2'])
            self.flow.edit_product_page.下架()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.次卡删除()
            time.sleep(2)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"商品名称: {product_info['商品名称2'] + item}\n"
                f"商品编号: {product_info['商品编号2']}\n"
                f"创建结果: {search_result.message}",
                "商品创建信息",
                allure.attachment_type.TEXT
            )

    @allure.title("录入不限次卡并保存提交")
    def test_unlimited_card_success(self, check_and_cleanup_product):
        """
                测试场景：新增不限次卡 - 标准流程
                验证点:
                    1. 新增流程执行成功
                    2. 商品信息正确
                """

        # 准备测试数据

        product_info = check_and_cleanup_product

        items = ['促销']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.create_unlimited_card(item, product_info)
            self.flow.search_product_name(product_info['商品名称2'])
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.保存并上架()
            self.flow.search_product_name(product_info['商品名称2'])
            self.flow.edit_product_page.下架()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.次卡删除()
            time.sleep(2)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"商品名称: {product_info['商品名称2'] + item}\n"
                f"商品编号: {product_info['商品编号2']}\n"
                f"创建结果: {search_result.message}",
                "商品创建信息",
                allure.attachment_type.TEXT
            )

    @allure.title("录入分组任选卡并保存提交")
    def test_group_card_success(self, check_and_cleanup_product):
        """
                测试场景：新增分组任选卡 - 标准流程
                验证点:
                    1. 新增流程执行成功
                    2. 商品信息正确
                """

        # 准备测试数据

        product_info = check_and_cleanup_product

        items = ['促销']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.create_group_card(item, product_info)
            product_name = product_info['商品名称2'] + item
            self.flow.search_product_name(product_name)
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.保存并上架()
            self.flow.search_product_name(product_name)
            self.flow.edit_product_page.下架()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.次卡删除()
            time.sleep(2)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询失败: {search_result.message}"

            allure.attach(
                f"商品名称: {product_name}\n"
                f"商品编号: {product_info['商品编号2']}\n"
                f"创建结果: {search_result.message}",
                "商品创建信息",
                allure.attachment_type.TEXT
            )

    @allure.title("录入储值卡并保存提交")
    def test_prepaid_card_success(self, check_and_cleanup_product):
        """
                测试场景：新增储值卡 - 标准流程
                验证点:
                    1. 新增流程执行成功
                    2. 商品信息正确
                """

        # 准备测试数据

        product_info = check_and_cleanup_product

        items = ['储值卡']
        for item in items:
            search_result = self.flow.change_product_prod_type(item)
            search_result = self.flow.create_prepaid_card(product_info)
            self.flow.search_product_name(product_info['商品名称3'])
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.保存并上架()
            self.flow.search_product_name(product_info['商品名称3'])
            self.flow.edit_product_page.下架()
            self.flow.edit_product_page.点击编辑按钮()
            self.flow.edit_product_page.次卡删除()
            time.sleep(2)