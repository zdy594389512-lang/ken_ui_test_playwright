import time
from typing import Dict, Any
from config import config, logger

import allure

from dto_and_enum.管理端.product_dto import CreateProductResult, SearchProductResult
from page_objects.管理端.主菜单.管理端主页 import 管理端主页
from page_objects.管理端.商品模块.商品列表页 import 商品列表页
from page_objects.管理端.商品模块.商品编辑页 import 商品编辑页
from page_objects.管理端.登录模块.管理端登录页 import 管理端登录页


class ProductFlow:
    """商品管理业务流程封装"""

    def __init__(self, page):
        self.page = page
        self.login_page = 管理端登录页(page)
        self.home_page = 管理端主页(page)
        self.product_list_page = 商品列表页(page)
        self.edit_product_page = 商品编辑页(page)

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """
        登录管理端
        :return: dict, 包含 success 和 message 字段
        """
        try:
            self.login_page.登录管理端(username, password)
            is_on_home = self.home_page.验证在主页()
            return {
                "success": is_on_home,
                "message": "登录成功" if is_on_home else "登录后未在主页"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"登录失败: {str(e)}"
            }

    def enter_product_module(self) -> Dict[str, Any]:
        """
        进入商品模块
        :return: dict, 包含 success 和 message 字段
        """
        try:
            self.home_page.点击商品菜单()
            is_on_list = self.product_list_page.验证在商品列表页()
            return {
                "success": is_on_list,
                "message": "进入商品模块成功" if is_on_list else "未在商品列表页"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"进入商品模块失败: {str(e)}"
            }

    def change_product_prod_type(self, prod_type) -> Dict[str, Any]:
        """
        进入商品模块
        :return: dict, 包含 success 和 message 字段
        """
        try:
            self.page.get_by_role("tab", name=prod_type).click()
            is_on_list = self.product_list_page.验证在商品列表页()
            return {
                "success": is_on_list,
                "message": "商品类型切换成功" if is_on_list else "未在商品列表页"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"进入商品模块失败: {str(e)}"
            }

    def search_product(self, search_conditions: Dict[str, Any]) -> SearchProductResult:
        """
        查询商品流程
        :param search_conditions: dict, 包含查询条件
        :return: SearchCustomerResult
        """
        try:
            # 选择配料状态
            if "配料状态" in search_conditions:
                items = ['有配料', '无配料']
                for status in items:
                    self.product_list_page.选择配料状态(status)

            # 选择产品品牌
            if "产品品牌" in search_conditions:
                self.product_list_page.选择产品品牌(search_conditions["产品品牌"])

            # 获取查询结果
            product_list = self.product_list_page.获取商品列表数据()
            product_count = len(product_list)

            return SearchProductResult(
                success=True,
                message="查询成功",
                product_list=product_list,
                product_count=product_count,
                search_conditions=search_conditions

            )
        except Exception as e:
            return SearchProductResult(
                success=False,
                message=f"查询失败：{str(e)}",
                product_list=[],
                product_count=0,
                search_conditions=search_conditions,

            )

    def search_product_name(self, search_product_name) -> SearchProductResult:
        try:

            self.product_list_page.输入商品名称_价格(search_product_name)
            # 获取查询结果
            product_list = self.product_list_page.获取商品列表数据()
            product_count = len(product_list)

            return SearchProductResult(
                success=True,
                message="查询成功",
                product_list=product_list,
                product_count=product_count,
                search_conditions=search_product_name

            )
        except Exception as e:
            return SearchProductResult(
                success=False,
                message=f"查询失败：{str(e)}",
                product_list=[],
                product_count=0,
                search_conditions=search_product_name,

            )

    def search_product_none(self, search_conditions) -> SearchProductResult:
        """
        查询商品流程
        :param search_conditions: dict, 包含查询条件
        :return: SearchCustomerResult
        """
        try:
            # 选择配料状态
            if "配料状态" in search_conditions:
                items = config.test_data_manage.商品测试数据.商品查询条件["配料状态"]
                for status in items:
                    self.product_list_page.选择配料状态(status)

            # 选择产品品牌
            if "产品品牌" in search_conditions:
                brands = config.test_data_manage.商品测试数据.商品查询条件["产品品牌"]
                for brand in brands:
                    self.product_list_page.选择产品品牌(brand)

            # 输入商品名称/价格
            if "商品名称/价格" in search_conditions:
                prices = config.test_data_manage.商品测试数据.商品查询条件["商品名称/价格"]
                for price in prices:
                    self.product_list_page.输入商品名称_价格(price)

            # 选择上架状态
            if "上架状态" in search_conditions:
                items = config.test_data_manage.商品测试数据.商品查询条件["上架状态"]
                for status in items:
                    self.product_list_page.选择上架状态(status)

            # 选择是否允许改价
            if "是否允许改价" in search_conditions:
                items = config.test_data_manage.商品测试数据.商品查询条件["是否允许改价"]
                for status in items:
                    self.product_list_page.选择是否允许改价(status)

            # 选择小程序展示
            if "小程序展示" in search_conditions:
                items = config.test_data_manage.商品测试数据.商品查询条件["小程序展示"]
                for status in items:
                    self.product_list_page.选择小程序展示(status)

            # 选择可售门店
            if "可售门店" in search_conditions:
                items = config.test_data_manage.商品测试数据.商品查询条件["可售门店"]
                for status in items:
                    self.product_list_page.选择可售门店(status)

            # 选择可耗门店
            if "可耗门店" in search_conditions:
                items = config.test_data_manage.商品测试数据.商品查询条件["可耗门店"]
                for status in items:
                    self.product_list_page.选择可耗门店(status)

            # 获取查询结果
            product_list = self.product_list_page.获取商品列表数据()
            product_count = len(product_list)

            return SearchProductResult(
                success=True,
                message="查询成功",
                product_list=product_list,
                product_count=product_count,
                search_conditions=search_conditions

            )
        except Exception as e:
            return SearchProductResult(
                success=False,
                message=f"查询失败：{str(e)}",
                product_list=[],
                product_count=0,
                search_conditions=search_conditions,

            )

    def create_product(self, item, product_info: Dict[str, Any]) -> CreateProductResult:
        """
        新增产品完整流程
        :param product_info: dict, 包含产品扩展表
        :return: CreateCustomerResult
        """
        try:
            # 点击新增按钮
            self.product_list_page.点击新增按钮()

            # 填写基本信息
            self.edit_product_page.填写商品基本信息(
                product_info,
                item
            )

            # 添加价格标签
            self.edit_product_page.添加价格标签()

            # 添加可售门店
            self.edit_product_page.添加可售门店()

            # 添加可耗门店
            self.edit_product_page.添加可耗门店()
            # 添加配料
            if item == "基础护理":
                self.edit_product_page.添加配料()
            # 消耗部位
            if item == "基础护理":
                self.edit_product_page.添加消耗部位()

            # 保存
            self.page.get_by_role("button", name="保存", exact=True).click()

            self.edit_product_page.等待页面稳定()

            return CreateProductResult(
                success=True,
                message="商品新增成功",
                product_name="",
                product_code=""
            )
        except Exception as e:
            raise AssertionError(f"商品新增失败-操作异常: {e}") from e
            return CreateProductResult(
                success=False,
                message=f"客户新增失败：{str(e)}",
                # product_name=product_info.get("商品名称", "")
            )

    def delete_product(self, product_name: str) -> Dict[str, Any]:

        try:
            with allure.step(f"搜索商品: {product_name}"):
                # 搜索商品
                search_result = self.search_product_name(product_name)
                if not search_result.success:
                    return {
                        "success": False,
                        "message": f"搜索商品失败: {search_result.message}"
                    }

                # 检查是否有匹配的product_name
                if search_result.product_count == 0:
                    return {
                        "success": False,
                        "message": f"未找到关键字 '{product_name}' 的商品"
                    }

                # 获取第一条记录的客户信息
                target_product = search_result.product_list[0]
                product_name = target_product.get("商品名称", "")
                product_code = target_product.get("商品编号", "")

                allure.attach(
                    f"商品名称: {product_name}\n"
                    f"商品编号: {product_code}",
                    "待删除商品信息"
                )

            with allure.step("点击删除按钮"):
                # 点击第一条记录的删除按钮
                self.edit_product_page.点击删除按钮(0)

            with allure.step("确认删除"):
                # 确认删除对话框
                self.edit_product_page.确认删除对话框()

            with allure.step("验证删除成功"):
                # 再次搜索验证是否已删除
                search_result = self.search_product(product_name)
                if search_result.product_count > 0:
                    return {
                        "success": False,
                        "message": f"删除后仍能搜索到商品，删除可能失败"
                    }

                return {
                    "success": True,
                    "message": f"商品 '{product_name}' 删除成功",
                    "deleted_customer": {
                        "商品名称": product_name,
                        "商品编号": product_code
                    }
                }

        except Exception as e:
            return {
                "success": False,
                "message": f"删除客户失败: {str(e)}"
            }

    def create_times_card(self, item, product_info: Dict[str, Any]) -> CreateProductResult:
        """
        新增次卡完整流程
        :param product_info: dict, 包含商品信息
        :return: CreateProductResult
        """
        try:
            # 选择次卡类型
            self.product_list_page.选择次卡类型()

            # 填写基本信息
            self.edit_product_page.填写商品基本信息(
                product_info,
                item
            )

            # 添加卡项
            self.edit_product_page.搜索并添加卡项()

            # 添加卡项消耗金额
            self.edit_product_page.添加卡项消耗金额()

            # 保存
            self.page.get_by_role("button", name="保存", exact=True).click()

            self.edit_product_page.等待页面稳定()

            return CreateProductResult(
                success=True,
                message="商品新增成功",
                product_name="",
                product_code=""
            )
        except Exception as e:
            raise AssertionError(f"商品新增失败-操作异常: {e}") from e

    def create_combination_card(self, item: str, product_info: Dict[str, Any], card_keywords: list[str] = None,
                                total_count: int = None) -> CreateProductResult:
        """
        新增组合卡完整流程
        :param product_info: dict, 包含商品信息
        :return: CreateProductResult
        """
        try:
            # 选择组合卡类型
            self.product_list_page.选择组合卡类型()

            # 填写基本信息
            self.edit_product_page.填写商品基本信息(
                product_info,
                item
            )

            # 添加卡项
            if card_keywords is None:
                card_keywords = config.test_data_manage.商品测试数据.组合卡配置项.卡项名称

            if total_count is None:
                total_count = config.test_data_manage.商品测试数据.组合卡配置项.总次数

            add_card_result = self.edit_product_page.搜索并添加多个卡项_组合卡(
                keywords=card_keywords,
                total_count=total_count
            )

            if not add_card_result:
                logger.warning(f"添加组合卡项失败，卡项：{card_keywords}")
                return CreateProductResult(
                    success=False,
                    message=f"添加组合卡项失败：{card_keywords}",
                    product_name="",
                    product_code=""
                )

            # 自动计算平均消耗单价
            self.page.get_by_role("button", name="自动计算平均消耗单价").click()
            self.edit_product_page.等待页面稳定()

            # self.edit_product_page.搜索并添加多个卡项_组合卡()
            # 添加卡项消耗金额
            # self.edit_product_page.添加卡项消耗金额()

            # 保存
            self.page.get_by_role("button", name="保存", exact=True).click()

            self.edit_product_page.等待页面稳定()

            return CreateProductResult(
                success=True,
                message="商品新增成功",
                product_name="",
                product_code=""
            )
        except Exception as e:
            raise AssertionError(f"商品新增失败-操作异常: {e}") from e

    def create_optional_card(self, item: str, product_info: Dict[str, Any], card_keywords: list[str] = None,
                             total_count: int = None) -> CreateProductResult:
        """
        新增任选次卡完整流程
        :param product_info: dict, 包含商品信息
        :return: CreateProductResult
        """
        try:
            # 选择任选次卡类型
            self.product_list_page.选择任选次卡类型()

            # 填写基本信息
            self.edit_product_page.填写商品基本信息(
                product_info,
                item
            )

            # 获取任选次卡配置
            optional_card_config = config.test_data_manage.商品测试数据.任选次卡配置项

            # 添加卡项
            if card_keywords is None:
                card_keywords = optional_card_config.卡项名称

            if total_count is None:
                total_count = optional_card_config.总次数

            add_card_result = self.edit_product_page.搜索并添加多个卡项_组合卡(
                keywords=card_keywords,
                total_count=total_count
            )

            if not add_card_result:
                logger.warning(f"添加任选次卡项失败，卡项：{card_keywords}")
                return CreateProductResult(
                    success=False,
                    message=f"添加任选次卡项失败：{card_keywords}",
                    product_name="",
                    product_code=""
                )

            # 编辑卡项内容
            edit_card_result = self.edit_product_page.编辑卡项内容(optional_card_config)
            if not edit_card_result:
                logger.warning("编辑卡项内容失败")
                return CreateProductResult(
                    success=False,
                    message="编辑卡项内容失败",
                    product_name="",
                    product_code=""
                )

            # 赠送卡项
            gift_card_name = optional_card_config.赠送卡项
            gift_card_result = self.edit_product_page.赠送卡项(gift_card_name)
            if not gift_card_result:
                logger.warning(f"赠送卡项失败，卡项：{gift_card_name}")
                return CreateProductResult(
                    success=False,
                    message=f"赠送卡项失败：{gift_card_name}",
                    product_name="",
                    product_code=""
                )

            # 自动计算平均消耗单价
            self.page.get_by_role("button", name="自动计算平均消耗单价").click()
            self.edit_product_page.等待页面稳定()
            time.sleep(1)

            # 保存
            self.page.get_by_role("button", name="保存", exact=True).click()

            self.edit_product_page.等待页面稳定()

            return CreateProductResult(
                success=True,
                message="商品新增成功",
                product_name="",
                product_code=""
            )
        except Exception as e:
            raise AssertionError(f"商品新增失败-操作异常: {e}") from e

    def create_bundle_card(self, item: str, product_info: Dict[str, Any], card_keywords: list[str] = None,
                           total_count: int = None) -> CreateProductResult:
        """
        新增任选套卡完整流程
        :param product_info: dict, 包含商品信息
        :return: CreateProductResult
        """
        try:
            # 选择任选套卡类型
            self.product_list_page.选择任选套卡类型()

            # 填写基本信息
            self.edit_product_page.填写商品基本信息(
                product_info,
                item
            )

            # 获取任选套卡配置
            bundle_card_config = config.test_data_manage.商品测试数据.任选套卡配置项

            # 添加卡项
            if card_keywords is None:
                card_keywords = bundle_card_config.卡项名称

            if total_count is None:
                total_count = bundle_card_config.总次数

            add_card_result = self.edit_product_page.搜索并添加多个卡项_组合卡(
                keywords=card_keywords,
                total_count=total_count
            )
            if not add_card_result:
                logger.warning(f"添加任选套卡项失败，卡项：{card_keywords}")
                return CreateProductResult(
                    success=False,
                    message=f"添加任选套卡项失败：{card_keywords}",
                    product_name="",
                    product_code=""
                )

            # 编辑卡项内容
            edit_card_result = self.edit_product_page.编辑卡项内容(bundle_card_config)
            if not edit_card_result:
                logger.warning("编辑卡项内容失败")
                return CreateProductResult(
                    success=False,
                    message="编辑卡项内容失败",
                    product_name="",
                    product_code=""
                )

            # 赠送优惠券
            if hasattr(bundle_card_config, '赠送优惠券') and bundle_card_config.赠送优惠券:
                for coupon in bundle_card_config.赠送优惠券:
                    gift_coupon_result = self.edit_product_page.赠送优惠券(coupon)
                    if not gift_coupon_result:
                        logger.warning(f"赠送优惠券失败，优惠券：{coupon}")
                        return CreateProductResult(
                            success=False,
                            message=f"赠送优惠券失败：{coupon}",
                            product_name="",
                            product_code=""
                        )

            # 保存
            self.page.get_by_role("button", name="保存", exact=True).click()

            self.edit_product_page.等待页面稳定()

            return CreateProductResult(
                success=True,
                message="商品新增成功",
                product_name="",
                product_code=""
            )
        except Exception as e:
            raise AssertionError(f"商品新增失败-操作异常: {e}") from e

    def create_unlimited_card(self, item: str, product_info: Dict[str, Any],
                              card_keywords: list[str] = None) -> CreateProductResult:
        """
        新增不限次卡完整流程
        :param product_info: dict, 包含商品信息
        :return: CreateProductResult
        """
        try:
            # 选择不限次卡类型
            self.product_list_page.选择不限次卡类型()

            # 填写基本信息
            self.edit_product_page.填写商品基本信息(
                product_info,
                item
            )

            # 获取不限次卡配置
            unlimited_card_config = config.test_data_manage.商品测试数据.不限次卡配置项

            # 添加卡项
            if card_keywords is None:
                card_keywords = unlimited_card_config.卡项名称

            # 不限次卡不需要总次数
            add_card_result = self.edit_product_page.搜索并添加多个卡项_不限次卡(
                keywords=card_keywords,
                is_prepaid_card=False
            )
            if not add_card_result:
                logger.warning(f"添加不限次卡项失败，卡项：{card_keywords}")
                return CreateProductResult(
                    success=False,
                    message=f"添加不限次卡项失败：{card_keywords}",
                    product_name="",
                    product_code=""
                )

            # 编辑不限次卡项内容
            edit_card_result = self.edit_product_page.编辑不限次卡项内容(unlimited_card_config)
            if not edit_card_result:
                logger.warning("编辑不限次卡项内容失败")
                return CreateProductResult(
                    success=False,
                    message="编辑不限次卡项内容失败",
                    product_name="",
                    product_code=""
                )

            # 赠送优惠券
            if hasattr(unlimited_card_config, '赠送优惠券') and unlimited_card_config.赠送优惠券:
                for coupon in unlimited_card_config.赠送优惠券:
                    gift_coupon_result = self.edit_product_page.赠送优惠券(coupon)
                    if not gift_coupon_result:
                        logger.warning(f"赠送优惠券失败，优惠券：{coupon}")
                        return CreateProductResult(
                            success=False,
                            message=f"赠送优惠券失败：{coupon}",
                            product_name="",
                            product_code=""
                        )

            # 保存
            self.page.get_by_role("button", name="保存", exact=True).click()

            self.edit_product_page.等待页面稳定()

            return CreateProductResult(
                success=True,
                message="商品新增成功",
                product_name="",
                product_code=""
            )
        except Exception as e:
            raise AssertionError(f"商品新增失败-操作异常: {e}") from e

    def create_group_card(self, item: str, product_info: Dict[str, Any], card_keywords: list[str] = None,
                          total_count: int = None) -> CreateProductResult:
        """
        新增分组任选卡完整流程
        :param product_info: dict, 包含商品信息
        :return: CreateProductResult
        """
        try:
            # 选择分组任选卡类型
            self.product_list_page.选择分组任选卡类型()

            # 填写基本信息
            self.edit_product_page.填写商品基本信息(
                product_info,
                item
            )

            # 获取分组任选卡配置
            group_card_config = config.test_data_manage.商品测试数据.分组任选卡配置项

            # 添加分组
            group_count = group_card_config.分组A总次数
            group_price = group_card_config.分组A价格
            add_group_result = self.edit_product_page.添加分组(group_count, group_price)
            if not add_group_result:
                logger.warning(f"添加分组失败，数量：{group_count}，价格：{group_price}")
                return CreateProductResult(
                    success=False,
                    message=f"添加分组失败：数量={group_count}, 价格={group_price}",
                    product_name="",
                    product_code=""
                )

            # 添加卡项
            if card_keywords is None:
                card_keywords = group_card_config.卡项名称

            if total_count is None:
                total_count = group_card_config.总次数

            add_card_result = self.edit_product_page.搜索并添加多个卡项_组合卡(
                keywords=card_keywords,
                total_count=total_count
            )
            if not add_card_result:
                logger.warning(f"添加分组任选卡项失败，卡项：{card_keywords}")
                return CreateProductResult(
                    success=False,
                    message=f"添加分组任选卡项失败：{card_keywords}",
                    product_name="",
                    product_code=""
                )

            # 编辑卡项内容
            edit_card_result = self.edit_product_page.编辑卡项内容(group_card_config)
            if not edit_card_result:
                logger.warning("编辑卡项内容失败")
                return CreateProductResult(
                    success=False,
                    message="编辑卡项内容失败",
                    product_name="",
                    product_code=""
                )

            # 自动计算平均消耗单价
            self.page.get_by_role("button", name="计算消耗平均价").click()
            self.edit_product_page.等待页面稳定()
            time.sleep(0.5)

            # 赠送优惠券
            if hasattr(group_card_config, '赠送优惠券') and group_card_config.赠送优惠券:
                for coupon in group_card_config.赠送优惠券:
                    gift_coupon_result = self.edit_product_page.赠送优惠券(coupon)
                    if not gift_coupon_result:
                        logger.warning(f"赠送优惠券失败，优惠券：{coupon}")
                        return CreateProductResult(
                            success=False,
                            message=f"赠送优惠券失败：{coupon}",
                            product_name="",
                            product_code=""
                        )

            # 保存
            self.page.get_by_role("button", name="保存", exact=True).click()

            self.edit_product_page.等待页面稳定()

            return CreateProductResult(
                success=True,
                message="商品新增成功",
                product_name="",
                product_code=""
            )
        except Exception as e:
            raise AssertionError(f"商品新增失败-操作异常: {e}") from e

    def create_prepaid_card(self, product_info: Dict[str, Any], card_keywords: list[str] = None) -> CreateProductResult:
        """
        新增储值卡完整流程
        :param product_info: dict, 包含商品信息
        :return: CreateProductResult
        """

        try:
            # 点击新增按钮
            self.product_list_page.点击新增按钮()

            # 填写基本信息
            self.edit_product_page.填写储值卡信息(
                product_info
            )

            # 获取储值卡配置
            prepaid_card_config = config.test_data_manage.商品测试数据.储值卡配置项

            # 添加卡项

            if card_keywords is None:
                card_keywords = prepaid_card_config.卡项名称

            add_card_result = self.edit_product_page.搜索并添加多个卡项_不限次卡(
                keywords=card_keywords,
                is_prepaid_card=True
            )
            if not add_card_result:
                logger.warning(f"添加储值卡项失败，卡项：{card_keywords}")
                return CreateProductResult(
                    success=False,
                    message=f"添加储值卡项失败：{card_keywords}",
                    product_name="",
                    product_code=""
                )
            # 编辑卡项内容
            edit_card_result = self.edit_product_page.储值卡消费权益编辑(prepaid_card_config)
            if not edit_card_result:
                logger.warning("编辑卡项内容失败")
                return CreateProductResult(
                    success=False,
                    message="编辑卡项内容失败",
                    product_name="",
                    product_code=""
                )

            # 赠送设置
            self.page.get_by_role("textbox", name="*可选赠送数量").click()
            self.page.get_by_role("textbox", name="*可选赠送数量").fill(str(prepaid_card_config.赠送数量))

            # 保存
            self.page.get_by_role("button", name="保存", exact=True).click()

            self.edit_product_page.等待页面稳定()

            return CreateProductResult(
                success=True,
                message="商品新增成功",
                product_name="",
                product_code=""
            )

        except Exception as e:
            raise AssertionError(f"商品新增失败-操作异常: {e}") from e