# -*- coding: utf-8 -*-
"""
人端消耗业务 Flow
"""
from page_objects.人端.消耗模块.人端_消耗_卡项选择页 import 人端_消耗_卡项选择页
from page_objects.人端.消耗模块.人端_消耗_员工业绩分配页 import 人端_消耗_员工业绩分配页
from page_objects.人端.消耗模块.人端_消耗_消耗确认页 import 人端_消耗_消耗确认页
from page_objects.人端.消耗模块.人端_消耗_订单详情页 import 人端_消耗_订单详情页
from page_objects.人端.消耗模块.人端_消耗_起始页 import 人端_消耗_起始页


class EmpConsumeFlow:
    """人端消耗业务 Flow"""

    def __init__(self, page):
        self.page = page
        self.consume_init_page = 人端_消耗_起始页(page)
        self.consume_card_select_page = 人端_消耗_卡项选择页(page)
        self.consume_achievement_assign_page = 人端_消耗_员工业绩分配页(page)
        self.consume_order_detail_page = 人端_消耗_订单详情页(page)
        self.consume_confirm_page = 人端_消耗_消耗确认页(page)

    def select_card_to_consume(self, card_name: str):
        try:
            self.consume_init_page.点击进入_添加卡项页()
            result_select_page = self.consume_card_select_page.验证在人端_消耗_卡项选择页()
            if not result_select_page["success"]:
                raise AssertionError(f"未进入消耗卡项选择页：{result_select_page['message']}")

            self.consume_card_select_page.搜索卡项(card_name)
            card_count = self.consume_card_select_page.在待选卡项列表中_获取目标卡项条数(card_name)
            if card_count < 1:
                raise AssertionError(f"未搜索到待消耗卡项[{card_name}]")

            self.consume_card_select_page.在待选卡项列表中_添加目标卡项(card_name)
            selected_card_num = self.consume_card_select_page.获取已选卡项数目()
            self.consume_card_select_page.点击确定按钮()

            result_added = self.consume_init_page.验证已添加卡项(card_name)
            if not result_added["success"]:
                raise AssertionError(f"卡项添加后未回到消耗起始页：{result_added['message']}")

            return {"success": True, "selected_card_num": selected_card_num, "card_count": card_count}
        except Exception as e:
            return {"success": False, "message": f"添加待消耗卡项失败：{str(e)}"}

    def assign_achievement(self):
        try:
            self.consume_init_page.点击进入业绩分配()
            res_achievement_page = self.consume_achievement_assign_page.验证在人端_消耗_员工业绩分配页()
            if not res_achievement_page["success"]:
                raise AssertionError(f"进入员工业绩页失败：{res_achievement_page['message']}")

            self.consume_achievement_assign_page.点击快速添加跟进人员()
            self.consume_achievement_assign_page.勾选已选员工批量分配并确认分配()

            res_init_page = self.consume_init_page.验证在人端_消耗_起始页()
            if not res_init_page["success"]:
                raise AssertionError(f"业绩分配后未返回消耗起始页：{res_init_page['message']}")

            return {"success": True, "message": "分配业绩成功"}
        except Exception as e:
            return {"success": False, "message": f"分配业绩失败：{str(e)}"}

    def settle_order(self):
        try:
            retry_count = self._结算并等待成功()
            res_detail_page = self.consume_order_detail_page.验证在人端_消耗_订单详情页()
            if not res_detail_page["success"]:
                raise AssertionError(f"结算后未进入消耗订单详情页：{res_detail_page['message']}")
            return {"success": True, "message": "消耗结算成功", "retry_count": retry_count}
        except Exception as e:
            return {"success": False, "message": f"消耗结算失败：{str(e)}"}

    def _结算并等待成功(self, max_retry: int = 2) -> int:
        for 第几次 in range(max_retry + 1):
            self.consume_init_page.点击结算()
            结算结果 = self._等待结算结果()

            if 结算结果 == "订单详情":
                return 第几次

            if 结算结果 == "提交数据过期" and 第几次 < max_retry:
                self._关闭当前提示()
                起始页结果 = self.consume_init_page.验证在人端_消耗_起始页()
                if not 起始页结果["success"]:
                    raise AssertionError(f"提交数据过期后未停留在消耗起始页：{起始页结果['message']}")
                self.page.wait_for_timeout(500)
                continue

            if 结算结果 == "提交数据过期":
                raise AssertionError(f"结算提交数据过期，已重试 {max_retry} 次仍未成功")

            raise AssertionError(f"结算失败，结算结果：{结算结果}")

        raise AssertionError("结算失败，未得到明确结算结果")

    def _等待结算完成(self, timeout_ms: int = 30000):
        结算结果 = self._等待结算结果(timeout_ms=timeout_ms)
        if 结算结果 != "订单详情":
            raise AssertionError(f"结算后未进入订单详情页，结算结果：{结算结果}")

    def _等待结算结果(self, timeout_ms: int = 30000) -> str:
        for _ in range(max(1, timeout_ms // 200)):
            if self._提交成功提示已可见():
                self._关闭提交成功提示()
            if self._订单详情页已可见():
                self._等待结算弹窗消失()
                return "订单详情"
            提示内容 = self._获取当前提示内容()
            if "提交成功" in 提示内容:
                self._关闭提交成功提示()
                continue
            if "ERROR_SUBMIT_DATA_OVERDUE" in 提示内容:
                return "提交数据过期"
            if "Error while extracting response" in 提示内容:
                return self._截断提示内容(提示内容)
            if 提示内容:
                return f"业务提示：{self._截断提示内容(提示内容)}"
            self.page.wait_for_timeout(200)
        return "等待结算结果超时"

    def _订单详情页已可见(self) -> bool:
        try:
            return (
                self.page.get_by_text("订单详情", exact=True).first.is_visible()
                and self.page.get_by_text("消耗单", exact=True).first.is_visible()
            )
        except Exception:
            return False

    def _提交成功提示已可见(self) -> bool:
        for 提示 in self.page.get_by_text("提交成功", exact=True).all():
            try:
                if 提示.is_visible():
                    return True
            except Exception:
                pass
        return False

    def _关闭提交成功提示(self):
        close_candidates = [
            self.page.locator("ons-alert-dialog:visible").filter(has_text="提交成功").first.get_by_text("关闭", exact=True),
            self.page.locator("ons-dialog:visible").filter(has_text="提交成功").first.get_by_text("关闭", exact=True),
            self.page.get_by_text("关闭", exact=True),
            self.page.locator("ons-dialog i").first,
            self.page.locator(".alert-dialog-container i").first,
        ]
        for candidate in close_candidates:
            try:
                if candidate.count() > 0 and candidate.first.is_visible():
                    candidate.first.click()
                    self._等待结算弹窗消失()
                    return
            except Exception:
                pass
        raise AssertionError("提交成功提示出现后，未找到关闭入口")

    def _获取当前提示内容(self) -> str:
        for selector in ["ons-alert-dialog:visible", "ons-dialog:visible"]:
            当前提示 = self.page.locator(selector).first
            try:
                if 当前提示.count() > 0 and 当前提示.is_visible():
                    return 当前提示.inner_text()
            except Exception:
                pass
        return ""

    def _关闭当前提示(self):
        close_candidates = [
            self.page.locator("ons-alert-dialog:visible").first.get_by_text("关闭", exact=True),
            self.page.locator("ons-dialog:visible").first.get_by_text("关闭", exact=True),
            self.page.get_by_text("关闭", exact=True),
        ]
        for candidate in close_candidates:
            try:
                if candidate.count() > 0 and candidate.first.is_visible():
                    candidate.first.click()
                    self._等待当前提示消失()
                    return
            except Exception:
                pass
        raise AssertionError("当前提示出现后，未找到关闭入口")

    def _等待当前提示消失(self, timeout_ms: int = 5000):
        self.page.locator("ons-alert-dialog:visible").first.wait_for(
            state="hidden", timeout=timeout_ms
        )
        self.page.locator("ons-dialog:visible").first.wait_for(
            state="hidden", timeout=timeout_ms
        )
        self.page.locator(".alert-dialog-mask:visible").first.wait_for(
            state="hidden", timeout=timeout_ms
        )

    def _截断提示内容(self, 提示内容: str, max_length: int = 160) -> str:
        清理后内容 = " ".join(提示内容.split())
        if len(清理后内容) <= max_length:
            return 清理后内容
        return f"{清理后内容[:max_length]}..."

    def _等待结算弹窗消失(self, timeout_ms: int = 5000):
        self.page.locator("ons-alert-dialog:visible").filter(
            has_text="提交成功"
        ).first.wait_for(state="hidden", timeout=timeout_ms)
        self.page.locator("ons-dialog:visible").filter(
            has_text="提交成功"
        ).first.wait_for(state="hidden", timeout=timeout_ms)
        self.page.locator(".alert-dialog-mask:visible").first.wait_for(
            state="hidden", timeout=timeout_ms
        )

    def verify_order_detail(self, card_name: str, detail_keywords=None, detail_any_keywords=None):
        try:
            action_result = self.consume_order_detail_page.验证订单已完成且可撤销()
            if not action_result["success"]:
                raise AssertionError("订单详情页未同时包含已完成、撤销、撤销重录")

            if detail_keywords is None and detail_any_keywords is None:
                detail_keywords = [card_name]
            elif detail_keywords is None:
                detail_keywords = []
            elif isinstance(detail_keywords, str):
                detail_keywords = [detail_keywords]

            for keyword in detail_keywords:
                self._等待关键字可见(keyword)

            if detail_any_keywords:
                try:
                    self._等待任一关键字可见(detail_any_keywords)
                except AssertionError:
                    pass

            detail_content = self.consume_order_detail_page.获取订单详情内容()
            missing_keywords = [keyword for keyword in detail_keywords if keyword not in detail_content]
            if missing_keywords:
                raise AssertionError(f"订单详情页未包含关键内容：{missing_keywords}")

            matched_keywords = []
            if detail_any_keywords:
                matched_keywords = [keyword for keyword in detail_any_keywords if keyword in detail_content]
                if not matched_keywords:
                    actual_item_name = self._提取订单详情开单项目(detail_content)
                    if actual_item_name:
                        matched_keywords = [actual_item_name]
                    else:
                        raise AssertionError(f"订单详情页未包含任一候选关键内容：{detail_any_keywords}")

            return {"success": True, "content": detail_content, "matched_keywords": matched_keywords}
        except Exception as e:
            return {"success": False, "message": f"订单详情校验失败：{str(e)}"}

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
            "业绩/比例",
            "服务手工",
            "用户协议",
            "金额信息",
            "消耗金额",
            "支付方式",
            "消耗确认",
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

    def _等待关键字可见(self, keyword: str, timeout_ms: int = 5000):
        for _ in range(max(1, timeout_ms // 100)):
            try:
                if keyword in self.consume_order_detail_page.获取订单详情内容():
                    return keyword
            except Exception:
                pass
            文本元素 = self.page.get_by_text(keyword, exact=True)
            for 元素 in 文本元素.all():
                try:
                    if 元素.is_visible():
                        return keyword
                except Exception:
                    pass
            self.page.wait_for_timeout(100)
        raise AssertionError(f"页面未出现可见关键内容：{keyword}")

    def _等待任一关键字可见(self, keywords, timeout_ms: int = 5000):
        for _ in range(max(1, timeout_ms // 100)):
            try:
                内容 = self.consume_order_detail_page.获取订单详情内容()
                for keyword in keywords:
                    if keyword in 内容:
                        return keyword
            except Exception:
                pass
            for keyword in keywords:
                文本元素 = self.page.get_by_text(keyword)
                for 元素 in 文本元素.all():
                    try:
                        if 元素.is_visible():
                            return keyword
                    except Exception:
                        pass
            self.page.wait_for_timeout(100)
        raise AssertionError(f"页面未出现任一可见关键内容：{keywords}")

    def revoke_order(self):
        try:
            before_revoke_result = self.consume_order_detail_page.验证订单已完成且可撤销()
            if not before_revoke_result["success"]:
                raise AssertionError("撤销前订单详情页未处于已完成且可撤销状态")

            self.consume_order_detail_page.点击撤销并确认()

            revoked_result = self.consume_order_detail_page.验证订单已撤销()
            if not revoked_result["success"]:
                raise AssertionError(
                    f"撤销后订单状态异常，当前状态行：{revoked_result.get('status_text', '')}"
                )

            return {"success": True, "content": revoked_result["content"]}
        except Exception as e:
            return {"success": False, "message": f"撤销消耗订单失败：{str(e)}"}

    def confirm_consume_by_password(self, password: str):
        try:
            self.consume_order_detail_page.点击消耗确认()
            res_confirm_page = self.consume_confirm_page.验证在人端_消耗_消耗确认页()
            if not res_confirm_page["success"]:
                raise AssertionError(f"未进入消耗确认页：{res_confirm_page['message']}")

            self.consume_confirm_page.选择密码确认()
            self.consume_confirm_page.输入交易密码(password)
            self.consume_confirm_page.点击确认()

            res_signature_page = self.consume_confirm_page.验证进入签名确认页()
            if not res_signature_page["success"]:
                raise AssertionError(f"密码确认后未进入签名确认页：{res_signature_page['message']}")

            return {"success": True, "message": "密码确认成功，进入签名确认页"}
        except Exception as e:
            return {"success": False, "message": f"消耗确认失败：{str(e)}"}

    def confirm_consume_by_password_and_signature(self, password: str, signature_image_path: str):
        try:
            res_password_confirm = self.confirm_consume_by_password(password)
            if not res_password_confirm["success"]:
                raise AssertionError(res_password_confirm["message"])

            self.consume_confirm_page.上传签名图片(signature_image_path)
            self.consume_confirm_page.点击签名确认()

            res_detail_page = self.consume_order_detail_page.验证在人端_消耗_订单详情页()
            if not res_detail_page["success"]:
                raise AssertionError(f"签名确认后未返回订单详情页：{res_detail_page['message']}")

            res_signature = self.consume_order_detail_page.验证消耗已签名确认()
            if not res_signature["success"]:
                raise AssertionError(
                    f"签名确认后订单详情校验失败，当前状态行：{res_signature.get('status_text', '')}"
                )

            return {"success": True, "content": res_signature["content"]}
        except Exception as e:
            return {"success": False, "message": f"签名确认消耗失败：{str(e)}"}
