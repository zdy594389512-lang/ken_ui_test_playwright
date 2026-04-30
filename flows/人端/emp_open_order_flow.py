# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: emp_open_order_flow.py
@time: 2026-04-15 10:52
"""
from page_objects.人端.开卡模块.人端_开卡_员工业绩分配页 import 人端_开卡_员工业绩分配页
from page_objects.人端.开卡模块.人端_开卡_商品添加页 import 人端_开卡_商品添加页
from page_objects.人端.开卡模块.人端_开卡_结算页 import 人端_开卡_结算页
from page_objects.人端.开卡模块.人端_开卡_订单详情页 import 人端_开卡_订单详情页
from page_objects.人端.开卡模块.人端_开卡_起始页 import 人端_开卡_起始页


class EmpOpenOrderFlow:

    def __init__(self, page):
        self.page = page
        self.open_order_init_page = 人端_开卡_起始页(page)
        self.open_order_add_product_page = 人端_开卡_商品添加页(page)

        self.open_order_settlement_page = 人端_开卡_结算页(page)
        self.open_order_achievement_assign_page = 人端_开卡_员工业绩分配页(page)
        self.open_order_detail_page = 人端_开卡_订单详情页(page)

    def select_product_to_order(self, product_name: str):

        # 商品添加
        self.open_order_init_page.点击进入_添加商品页()
        result_add_product = self.open_order_add_product_page.验证在人端_开卡_商品添加页()
        if not result_add_product["success"]:
            raise AssertionError(f"未进入人端_开卡_商品添加页[{result_add_product['message']}]")

        # 搜索商品
        self.open_order_add_product_page.搜索产品(product_name)

        product_to_select_num = self.open_order_add_product_page.在搜索结果中_获取待选产品的条数()
        if product_to_select_num < 1:
            raise AssertionError(f"未搜索到商品[{product_name}]，测试失败,搜索结果数：[{product_to_select_num}]")

        try:
            # 获取产品类型
            product_type = self.open_order_add_product_page.在待选产品列表中_获取目标产品的类型(product_name)

            # 获取产品价格
            price = self.open_order_add_product_page.在待选产品列表中_获取目标产品的价格(product_name)

            # 选择并点击商品
            self.open_order_add_product_page.在待选产品列表中_添加目标产品(product_name)

            # 已添加的商品数量
            selected_product_num = self.open_order_add_product_page.获取已选产品的数目()

            # 如果不是促销卡-任选套卡，则：点击确定 -> 返回 开卡-起始页
            self.open_order_add_product_page.点击确定按钮()

            return {"product_type": product_type, "price": price, "selected_product_num": selected_product_num,
                    "success": True}

        except Exception as e:
            return {"message": f"添加商品[{product_name}]失败，测试失败，错误信息：{str(e)}", "success": False}

    def submit_from_order_init_page(self):
        try:
            # 验证已回到开卡-起始页
            result_on_open_order_init_page = self.open_order_init_page.验证在人端_开卡_起始页()
            if not result_on_open_order_init_page["success"]:
                raise AssertionError(f"未进入人端_开卡_起始页[{result_on_open_order_init_page['message']}]")

            total_price = self.open_order_init_page.获取已加入订单的商品总金额()

            # 提交开卡订单
            self.open_order_init_page.提交开卡订单()
            return {"success": True, "message": "提交开卡订单成功", "total_price": total_price}

        except Exception as e:
            return {"success": False, "message": str(e)}

    def assign_achievement(self):
        try:
            # 验证在开单结算页
            res_settlement_page = self.open_order_settlement_page.验证在人端_开卡_结算页()
            if not res_settlement_page['success']:
                raise AssertionError(f"进入开卡结算页失败：{res_settlement_page['message']}")

            # 点击进入分配业绩
            self.open_order_settlement_page.点击进入业绩分配()

            # 验证在开单-员工业绩分配页
            res_achievement_assign_page = self.open_order_achievement_assign_page.验证在人端_开卡_员工业绩分配页()
            if not res_achievement_assign_page['success']:
                raise AssertionError(f"进入人端_开卡_员工业绩分配页失败：{res_achievement_assign_page['message']}")

            # 业绩分配
            self.open_order_achievement_assign_page.点击快速添加跟进人员()
            self.open_order_achievement_assign_page.勾选已选员工批量分配并确认分配()

            # 验证返回了开单结算页
            res_settlement_page = self.open_order_settlement_page.验证在人端_开卡_结算页()
            if not res_settlement_page['success']:
                raise AssertionError(f"进入开卡结算页失败：{res_settlement_page['message']}")

            return {"success": True, "message": "分配业绩成功"}
        except Exception as e:
            return {"success": False, "message": f"分配业绩失败：{str(e)}"}

    def pay_order(self):
        """
        支付订单
        """
        try:
            # 验证在开单结算页
            res_settlement_page = self.open_order_settlement_page.验证在人端_开卡_结算页()
            if not res_settlement_page['success']:
                raise AssertionError(f"进入开卡结算页失败：{res_settlement_page['message']}")

            # 点击支付方式按钮
            self.open_order_settlement_page.点击进入支付方式选择()

            # 选择支付方式
            self.open_order_settlement_page.选择支付方式并点击填充金额("微信")

            return {"success": True, "message": "支付订单成功"}
        except Exception as e:
            return {"success": False, "message": f"支付失败：{str(e)}"}

    def confirm_order(self):
        """
        确认开卡并提交
        """
        try:
            # 验证在开单结算页
            res_settlement_page = self.open_order_settlement_page.验证在人端_开卡_结算页()
            if not res_settlement_page['success']:
                raise AssertionError(f"进入开卡结算页失败：{res_settlement_page['message']}")

            # 点击确认开卡按钮
            self.open_order_settlement_page.确认开卡并提交()
            self.open_order_settlement_page.等待页面稳定()
            return {"success": True, "message": "确认开卡并提交成功"}
        except Exception as e:
            return {"success": False, "message": f"确认开卡并提交失败：{str(e)}"}
