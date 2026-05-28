# -*- coding: utf-8 -*-
"""
人端收银业务 Flow
"""
from page_objects.人端.收银模块.人端_收银_商品选择页 import 人端_收银_商品选择页
from page_objects.人端.收银模块.人端_收银_员工业绩分配页 import 人端_收银_员工业绩分配页
from page_objects.人端.收银模块.人端_收银_结算页 import 人端_收银_结算页
from page_objects.人端.收银模块.人端_收银_订单详情页 import 人端_收银_订单详情页
from page_objects.人端.收银模块.人端_收银_起始页 import 人端_收银_起始页
from page_objects.人端.消耗模块.人端_消耗_消耗确认页 import 人端_消耗_消耗确认页


class EmpCashierFlow:
    """人端收银业务 Flow"""

    def __init__(self, page):
        self.page = page
        self.cashier_init_page = 人端_收银_起始页(page)
        self.cashier_product_select_page = 人端_收银_商品选择页(page)
        self.cashier_settlement_page = 人端_收银_结算页(page)
        self.cashier_achievement_assign_page = 人端_收银_员工业绩分配页(page)
        self.cashier_order_detail_page = 人端_收银_订单详情页(page)
        self.consume_confirm_page = 人端_消耗_消耗确认页(page)

    def select_product_to_cashier(self, product_name: str):
        try:
            self.cashier_init_page.点击进入_添加商品页()
            result_select_page = self.cashier_product_select_page.验证在人端_收银_商品选择页()
            if not result_select_page["success"]:
                raise AssertionError(f"未进入收银商品选择页：{result_select_page['message']}")

            self.cashier_product_select_page.搜索商品(product_name)
            product_count = self.cashier_product_select_page.在待选商品列表中_获取目标商品条数(product_name)
            if product_count < 1:
                raise AssertionError(f"未搜索到待收银商品[{product_name}]")

            product_type = self.cashier_product_select_page.在待选商品列表中_获取目标商品的类型(product_name)
            price = self.cashier_product_select_page.在待选商品列表中_获取目标商品的价格(product_name)
            self.cashier_product_select_page.在待选商品列表中_添加目标商品(product_name)
            selected_product_num = self.cashier_product_select_page.获取已选商品的数目()
            self.cashier_product_select_page.点击确定按钮()

            result_added = self.cashier_init_page.验证已添加商品(product_name)
            if not result_added["success"]:
                raise AssertionError(f"商品添加后未回到收银起始页：{result_added['message']}")

            return {
                "success": True,
                "product_type": product_type,
                "price": price,
                "selected_product_num": selected_product_num,
                "content": result_added["content"],
            }
        except Exception as e:
            return {"success": False, "message": f"添加待收银商品失败：{str(e)}"}

    def select_card_to_cashier(self, card_name: str, expected_item_names=None):
        try:
            self.cashier_init_page.点击进入_添加商品页()
            result_select_page = self.cashier_product_select_page.验证在人端_收银_商品选择页()
            if not result_select_page["success"]:
                raise AssertionError(f"未进入收银内容选择页：{result_select_page['message']}")

            self.cashier_product_select_page.切换到卡项页签()
            self.cashier_product_select_page.搜索卡项(card_name)
            card_count = self.cashier_product_select_page.在待选卡项列表中_获取目标卡项条数(card_name)
            if card_count < 1:
                raise AssertionError(f"未搜索到待收银卡项[{card_name}]")

            self.cashier_product_select_page.在待选卡项列表中_添加目标卡项(card_name)
            selected_card_num = self.cashier_product_select_page.获取已选数量()
            self.cashier_product_select_page.点击确定按钮()

            result_added = self.cashier_init_page.验证已添加卡项(card_name, expected_item_names)
            if not result_added["success"]:
                raise AssertionError(f"卡项添加后未回到收银起始页：{result_added['message']}")

            return {
                "success": True,
                "selected_card_num": selected_card_num,
                "card_count": card_count,
                "content": result_added["content"],
                "matched_keywords": result_added.get("matched_keywords", []),
            }
        except Exception as e:
            return {"success": False, "message": f"添加待收银卡项失败：{str(e)}"}

    def submit_from_cashier_init_page(self):
        try:
            result_on_init_page = self.cashier_init_page.验证在人端_收银_起始页()
            if not result_on_init_page["success"]:
                raise AssertionError(f"未进入收银起始页：{result_on_init_page['message']}")

            total_price = self.cashier_init_page.获取已加入订单的商品总金额()
            self.cashier_init_page.提交收银订单()
            result_settlement_page = self.cashier_settlement_page.验证在人端_收银_结算页()
            if not result_settlement_page["success"]:
                raise AssertionError(f"提交后未进入收银结算页：{result_settlement_page['message']}")

            return {"success": True, "message": "提交收银订单成功", "total_price": total_price}
        except Exception as e:
            return {"success": False, "message": f"提交收银订单失败：{str(e)}"}

    def pay_order(self, pay_type: str = "微信"):
        try:
            result_settlement_page = self.cashier_settlement_page.验证在人端_收银_结算页()
            if not result_settlement_page["success"]:
                raise AssertionError(f"未进入收银结算页：{result_settlement_page['message']}")

            self.cashier_settlement_page.整单支付(pay_type)
            content = self.cashier_settlement_page.获取页面正文()
            if f"{pay_type}支付" not in content:
                raise AssertionError(f"整单支付后页面未展示支付方式[{pay_type}支付]")

            return {"success": True, "message": "收银整单支付成功", "content": content}
        except Exception as e:
            return {"success": False, "message": f"收银整单支付失败：{str(e)}"}

    def verify_therapy_card_payment(self):
        try:
            result_settlement_page = self.cashier_settlement_page.验证在人端_收银_结算页()
            if not result_settlement_page["success"]:
                raise AssertionError(f"未进入收银结算页：{result_settlement_page['message']}")

            result_payment = self.cashier_settlement_page.验证疗程卡支付已生效()
            if not result_payment["success"]:
                raise AssertionError(result_payment["message"])

            return {
                "success": True,
                "message": "疗程卡支付已生效",
                "content": result_payment["content"],
            }
        except Exception as e:
            return {"success": False, "message": f"疗程卡支付校验失败：{str(e)}"}

    def assign_achievement(self):
        try:
            result_settlement_page = self.cashier_settlement_page.验证在人端_收银_结算页()
            if not result_settlement_page["success"]:
                raise AssertionError(f"未进入收银结算页：{result_settlement_page['message']}")

            self.cashier_settlement_page.点击进入业绩分配()
            result_achievement_page = self.cashier_achievement_assign_page.验证在人端_收银_员工业绩分配页()
            if not result_achievement_page["success"]:
                raise AssertionError(f"进入员工业绩页失败：{result_achievement_page['message']}")

            self.cashier_achievement_assign_page.点击快速添加跟进人员()
            self.cashier_achievement_assign_page.勾选已选员工批量分配并确认分配()

            result_settlement_page = self.cashier_settlement_page.验证在人端_收银_结算页()
            if not result_settlement_page["success"]:
                raise AssertionError(f"业绩分配后未返回收银结算页：{result_settlement_page['message']}")

            return {
                "success": True,
                "message": "分配业绩成功",
                "content": self.cashier_settlement_page.获取页面正文(),
            }
        except Exception as e:
            return {"success": False, "message": f"分配业绩失败：{str(e)}"}

    def confirm_cashier(self):
        try:
            result_settlement_page = self.cashier_settlement_page.验证在人端_收银_结算页()
            if not result_settlement_page["success"]:
                raise AssertionError(f"未进入收银结算页：{result_settlement_page['message']}")

            self.cashier_settlement_page.确认收银并提交()
            result_detail_page = self.cashier_order_detail_page.验证在人端_收银_订单详情页()
            if not result_detail_page["success"]:
                raise AssertionError(f"确认收银后未进入订单详情页：{result_detail_page['message']}")

            return {"success": True, "message": "确认收银成功"}
        except Exception as e:
            return {"success": False, "message": f"确认收银失败：{str(e)}"}

    def verify_order_detail(
        self,
        customer_name: str,
        product_name: str,
        total_price: str = "",
        payment_keyword: str = "微信支付",
        item_type_keyword: str = "基础护理",
        detail_keywords=None,
        detail_any_keywords=None,
        require_item_name: bool = True,
    ):
        try:
            action_result = self.cashier_order_detail_page.验证订单已完成且可撤销()
            if not action_result["success"]:
                raise AssertionError("订单详情页未同时包含已完成、收银单、撤销、撤销重录")

            detail_content = self.cashier_order_detail_page.获取订单详情内容()
            expected_keywords = [
                customer_name,
                "收银",
                payment_keyword,
            ]
            if require_item_name and product_name:
                expected_keywords.append(product_name)
            if item_type_keyword:
                expected_keywords.append(item_type_keyword)
            if total_price and total_price not in ["0", "0.00", "￥0.00", "¥0"]:
                expected_keywords.append(total_price)

            if detail_keywords is None:
                detail_keywords = []
            elif isinstance(detail_keywords, str):
                detail_keywords = [detail_keywords]
            expected_keywords.extend(detail_keywords)

            missing_keywords = [keyword for keyword in expected_keywords if keyword not in detail_content]
            if missing_keywords:
                raise AssertionError(f"收银订单详情页未包含关键内容：{missing_keywords}")

            matched_keywords = []
            if detail_any_keywords:
                matched_keywords = [keyword for keyword in detail_any_keywords if keyword in detail_content]
                if not matched_keywords:
                    actual_item_name = self._提取订单详情开单项目(detail_content)
                    if actual_item_name:
                        matched_keywords = [actual_item_name]
                    else:
                        raise AssertionError(f"收银订单详情页未包含任一候选关键内容：{detail_any_keywords}")

            return {"success": True, "content": detail_content, "matched_keywords": matched_keywords}
        except Exception as e:
            return {"success": False, "message": f"收银订单详情校验失败：{str(e)}"}

    def _提取订单详情开单项目(self, detail_content: str) -> str:
        lines = [line.strip() for line in detail_content.splitlines() if line.strip()]
        if "开单内容" not in lines:
            return ""

        ignored_lines = {
            "收起",
            "展开",
            "订单信息",
            "客流信息",
            "员工/门店",
            "业绩/消耗/比例",
            "服务手工",
            "用户协议",
            "支付信息",
            "支付方式",
            "消耗确认",
            "配料出库",
            "领用出库",
        }
        start_index = lines.index("开单内容") + 1
        for line in lines[start_index:]:
            if line in ignored_lines:
                continue
            if line.startswith("¥") or line.startswith("数量 x"):
                continue
            if "/" in line and "%" in line:
                continue
            return line
        return ""

    def confirm_consume_by_password_and_signature(self, password: str, signature_image_path: str):
        try:
            self.cashier_order_detail_page.点击消耗确认()
            res_confirm_page = self.consume_confirm_page.验证在人端_消耗_消耗确认页()
            if not res_confirm_page["success"]:
                raise AssertionError(f"未进入消耗确认页：{res_confirm_page['message']}")

            self.consume_confirm_page.选择密码确认()
            self.consume_confirm_page.输入交易密码(password)
            self.consume_confirm_page.点击确认()

            res_signature_page = self.consume_confirm_page.验证进入签名确认页()
            if not res_signature_page["success"]:
                raise AssertionError(f"密码确认后未进入签名确认页：{res_signature_page['message']}")

            self.consume_confirm_page.上传签名图片(signature_image_path)
            self.consume_confirm_page.点击签名确认()

            res_detail_page = self.cashier_order_detail_page.验证在人端_收银_订单详情页()
            if not res_detail_page["success"]:
                raise AssertionError(f"签名确认后未返回收银订单详情页：{res_detail_page['message']}")

            res_signature = self.cashier_order_detail_page.验证消耗已签名确认()
            if not res_signature["success"]:
                raise AssertionError(
                    f"签名确认后收银订单详情校验失败，当前状态行：{res_signature.get('status_text', '')}"
                )

            return {"success": True, "content": res_signature["content"]}
        except Exception as e:
            return {"success": False, "message": f"收银单消耗确认失败：{str(e)}"}
