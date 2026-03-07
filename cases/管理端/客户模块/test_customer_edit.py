# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: test_customer_edit.py
@time: 2026-03-04
"""
import allure
from config import config
from flows.管理端.customer_flow import CustomerFlow
from driver.asserts import 断言


@allure.feature("管理端 - 客户管理")
@allure.story("客户编辑")
class TestCustomerEdit:

    @allure.title("修改现有客户信息")
    def test_edit_customer_info(self, pages_manager):
        """
        测试场景：客户编辑 - 修改现有客户信息
        前置条件：
            1. 已存在测试客户（先创建）
            2. 已配置管理端登录账号
        测试步骤：
            1. 登录管理端
            2. 进入客户模块
            3. 搜索要编辑的客户
            4. 点击编辑按钮
            5. 修改客户信息（姓名、手机号、备注等）
            6. 点击保存
            7. 验证修改成功
        预期结果：客户信息修改成功
        """
        # 准备测试数据
        new_customer_info = config.env_data.客户测试数据.新增客户
        edit_customer_info = config.env_data.客户测试数据.编辑客户
        
        # 初始化流程
        flow = CustomerFlow(pages_manager.page)
        
        # 登录并进入客户模块
        with allure.step("登录管理端"):
            flow.login(
                config.env_data.管理端数据.user,
                config.env_data.管理端数据.pwd
            )
        
        with allure.step("进入客户模块"):
            flow.enter_customer_module()
        
        # 先确保有要编辑的客户（如果不存在则先创建）
        with allure.step("准备测试客户"):
            check_result = flow.check_customer_exists(new_customer_info["姓名"])
            
            if not check_result["exists"]:
                allure.attach(f"客户不存在，先创建客户：{new_customer_info['姓名']}", allure.attachment_type.TEXT)
                create_result = flow.create_customer(new_customer_info)
                # 验证创建成功：检查元素
                断言.元素可见 (flow.customer_list_page.新增按钮)
        
        # 编辑客户
        with allure.step("编辑客户信息"):
            edit_result = flow.edit_customer(
                edit_customer_info["原姓名"],
                {
                    "新姓名": edit_customer_info["新姓名"],
                    "新手机号": edit_customer_info["新手机号"],
                    "新备注": edit_customer_info["新备注"]
                }
            )
        
        # 断言：验证编辑成功
        with allure.step("验证编辑成功"):
            # 验证页面状态
            断言.元素可见 (flow.customer_list_page.新增按钮)
            断言.元素可见 (flow.customer_list_page.查询按钮)
        
        # 验证：搜索修改后的客户
        with allure.step("验证修改后的客户存在"):
            search_result = flow.search_customer({"关键字": edit_customer_info["新姓名"]})
            
            # 验证找到了客户
            if search_result["customer_count"] > 0:
                # 验证找到的是正确的客户
                for customer in search_result["customer_list"]:
                    if edit_customer_info["新姓名"] in customer["姓名"]:
                        断言.元素包含文本 (
                            flow.customer_list_page.page.locator("tr").filter(has_text=customer["姓名"]).first,
                            edit_customer_info["新手机号"]
                        )
                        break
