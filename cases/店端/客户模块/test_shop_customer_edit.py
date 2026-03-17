# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: test_shop_customer_edit.py
@time: 2026-03-11
"""
import copy

import allure
import pytest

from config import config, logger
from driver.asserts import 断言


@allure.feature("店端 - 客户管理")
@allure.story("客户编辑")
class TestShopCustomerEdit:

    @pytest.fixture(autouse=True)
    def setup_flow(self, customer_flow_fixture):
        """使用customer_flow_fixture，自动完成登录和进入客户模块"""
        self.flow = customer_flow_fixture

    @pytest.fixture
    def ensure_customer_exists_for_edit(self):
        """
        前置：确保待编辑客户存在，并进入客户详情页
        店端编辑流程：必须在客户详情页点击编辑按钮
        """
        # 从测试数据读取编辑客户信息
        edit_data = config.test_data_shop.客户测试数据.编辑客户
        original_name = edit_data["原姓名"]
        original_phone = edit_data["原电话"]

        # 使用原手机号作为搜索关键字
        search_keyword = original_phone

        with allure.step(f"前置检查：确认待编辑客户是否存在（关键字: {search_keyword}）"):
            # 搜索客户
            search_result = self.flow.search_customer({"关键字": search_keyword})

            # 如果有待编辑的客户
            if search_result.success and search_result.customer_count > 0:
                # 检查是否有匹配的客户
                existing_customer = None
                for customer in search_result.customer_list:
                    logger.info(f"搜索到客户: {customer.get('姓名')} - {customer.get('电话', '')}")
                    # 列页的客户电话是打**的：139****9001，故不验证 customer.get("电话") == original_phone
                    if customer.get("姓名") == original_name:
                        existing_customer = customer
                        break

                if existing_customer:
                    logger.info(f"找到了待编辑客户: {existing_customer.get('姓名')} - {existing_customer.get('电话')} ,准备进入详情页")
                    allure.attach(
                        f"客户姓名: {existing_customer.get('姓名')}\n"
                        f"手机号: {existing_customer.get('电话', '')}",
                        "使用已有客户进行编辑测试"
                    )

                    # 找到了，进入客户详情页
                    with allure.step(f"点击进入客户详情页: {original_name}"):
                        # 点击客户姓名进入详情页
                        customer_link = self.flow.page.locator("tr").filter(has_text=original_name).locator("td").first
                        customer_link.click()
                        self.flow.customer_detail_page.等待页面稳定()
                        self.flow.page.wait_for_load_state("networkidle")
                        self.flow.page.wait_for_timeout(1000)

                        # 验证在详情页
                        assert self.flow.customer_detail_page.验证在客户详情页(), (
                            f"未进入客户详情页，当前URL: {self.flow.page.url}"
                        )
                        logger.info(f"成功进入客户详情页: {original_name}")

            # 客户不存在，需要基于新增客户模板创建
            else:
                with allure.step(f"待编辑客户不存在，基于新增客户模板创建新客户: {original_name} - {original_phone}"):
                    logger.info(f"未找到客户 '{original_name} - {original_phone}'，准备基于模板创建")

                    # 复制新增客户数据作为模板
                    new_customer_template = config.test_data_shop.客户测试数据.新增客户
                    create_data = copy.deepcopy(dict(new_customer_template))

                    # 修改为编辑测试专用的客户信息
                    create_data["姓名"] = original_name
                    if original_phone:
                        create_data["手机号"] = original_phone

                    create_result = self.flow.create_customer(create_data)
                    assert create_result.success, f"创建待编辑客户失败: {create_result.message}"

                    logger.info(f"成功创建待编辑客户: {original_name}")
                    allure.attach(
                        f"客户姓名: {original_name}\n"
                        f"基于模板: 新增客户",
                        "新建客户用于编辑测试"
                    )

                    with allure.step("客户创建后，验证在详情页"):
                        # 断言: 页面状态 - 跳转到客户详情页
                        assert self.flow.customer_detail_page.验证在客户详情页(), (
                            f"保存后未跳转到客户详情页，当前URL: {self.flow.page.url}"
                        )

                        # 断言: 验证客户详情信息
                        actual_name = self.flow.customer_detail_page.获取客户姓名()
                        assert actual_name == create_data["姓名"], (
                            f"客户姓名不匹配: 期望 '{create_data['姓名']}', 实际 '{actual_name}'"
                        )
                        logger.info(f"成功创建客户并进入详情页: {original_name}")

        yield edit_data

        # 后置：恢复客户信息（将编辑后的数据改回原样）
        with allure.step(f"后置清理：恢复客户信息"):
            try:
                # 获取编辑后的信息
                new_name = edit_data["新姓名"]
                original_name = edit_data["原姓名"]

                # 从客户详情页，跳转到 客户列表页，以准备搜索
                self.flow.shop_main_page.点击客户菜单()
                self.flow.customer_list_page.验证在客户列表页()

                # 搜索编辑后的客户
                search_result = self.flow.search_customer({"关键字": new_name})
                if search_result.success and search_result.customer_count > 0:
                    # 找到编辑后的客户
                    for customer in search_result.customer_list:
                        if customer.get("姓名") == new_name:
                            logger.info(f"后置清理：恢复客户 '{new_name}' 为原来的: '{original_name}'")

                            # 点击进入详情页
                            customer_link = self.flow.page.locator("tr").filter(has_text=new_name).locator("td").first
                            customer_link.click()
                            self.flow.customer_detail_page.等待页面稳定()
                            self.flow.page.wait_for_timeout(1000)

                            # 在详情页编辑恢复
                            self.flow.edit_customer_from_detail({
                                "新姓名": original_name,
                                "新备注": edit_data["新备注"]
                            })
                            break
            except Exception as e:
                logger.info(f"后置清理：恢复客户信息时出错（可能客户已被删除或不存在）: {str(e)}")

    @allure.title("修改现有客户信息")
    def test_edit_customer_info(self, ensure_customer_exists_for_edit):
        """
        测试场景：客户编辑 - 修改现有客户信息
        店端流程：详情页 → 点击编辑 → 修改信息 → 保存 → 返回详情页
        验证点：
            1. 编辑流程执行成功
            2. 编辑后客户信息显示正确
            3. 保存后返回客户详情页
        """
        # 准备测试数据
        edit_data = ensure_customer_exists_for_edit
        logger.info(f"编辑客户-测试数据: {edit_data}")

        original_name = edit_data["原姓名"]
        original_phone = edit_data["原电话"]
        new_name = edit_data["新姓名"]
        new_phone = edit_data.get("新电话", original_phone)
        new_remark = edit_data["新备注"]

        with allure.step(f"编辑客户【姓名: '{original_name}' - 手机号: '{original_phone}'】的信息"):
            # 已经在详情页，直接调用编辑方法
            edit_result = self.flow.edit_customer_from_detail({
                "新姓名": new_name,
                "新手机号": new_phone,
                "新备注": new_remark
            })

        with allure.step("验证编辑结果"):
            # 断言1: 编辑流程执行成功
            assert edit_result.success, f"客户编辑失败: {edit_result.message}"

            # 断言2: 页面状态 - 回到客户详情页
            assert self.flow.customer_detail_page.验证在客户详情页(), (
                f"保存后未返回客户详情页，当前URL: {self.flow.page.url}"
            )

            # 断言3: 验证客户姓名已更新
            actual_name = self.flow.customer_detail_page.获取客户姓名()
            assert actual_name == new_name, (
                f"客户姓名未更新: 期望 '{new_name}', 实际 '{actual_name}'"
            )

            allure.attach(
                f"原客户姓名: {original_name}\n"
                f"新客户姓名: {new_name}\n"
                f"新手机号: {new_phone}\n"
                f"编辑结果: {edit_result.message}",
                "客户编辑信息",
                allure.attachment_type.TEXT
            )
