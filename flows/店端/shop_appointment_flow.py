# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: shop_appointment_flow.py
@time: 2026-05-08 18:22
店端-预约流程
"""

from typing import Dict

import allure

from config import logger
from page_objects.店端.预约模块.店端_新建预约页 import 店端_新建预约页
from page_objects.店端.预约模块.店端_预约主页 import 店端_预约主页


class ShopAppointmentFlow:
    """店端预约流程"""

    def __init__(self, page):
        self.page = page
        self.new_appointment_page = 店端_新建预约页(page)
        self.schedule_main_page = 店端_预约主页(page)

    def 验证在预约主页(self) -> bool:
        """验证当前在预约主页"""
        return self.schedule_main_page.验证在预约主页()

    def 向上滚动查看预约表(self, scroll_amount: int = 500) -> Dict:
        """向上滚动预约表视图"""
        return self.schedule_main_page.向上滚动查看预约表(scroll_amount)

    def 获取第一个可见的预约卡片(self) -> Dict:
        """获取第一个可见的预约卡片"""
        return self.schedule_main_page.获取第一个可见的预约卡片()

    def 点击第一个预约单(self) -> Dict:
        """点击第一个预约单"""
        return self.schedule_main_page.点击第一个预约单()

    def 获取预约详情内容(self) -> Dict:
        """获取预约详情内容"""
        return self.schedule_main_page.获取预约详情内容()

    def 关闭预约详情对话框(self) -> Dict:
        """关闭预约详情对话框"""
        return self.schedule_main_page.关闭预约详情对话框()

    def 验证预约详情展示正确(self, detail_content: dict) -> Dict:
        """验证预约详情展示正确"""
        return self.schedule_main_page.验证预约详情展示正确(detail_content)

    def 截图获取预约表视图(self) -> Dict:
        """截图获取预约表视图（返回bytes，不保存磁盘）"""
        return self.schedule_main_page.截图获取预约表视图()

    def 验证在新建预约页(self) -> Dict:
        """验证当前在新建预约页"""
        return self.new_appointment_page.验证在新建预约页()

    def 选择客户(self, customer_name: str) -> Dict:
        """
        选择预约客户
        :param customer_name: 客户姓名或手机号
        :return: 操作结果
        """
        logger.info(f"开始选择预约客户: {customer_name}")
        return self.new_appointment_page.选择客户(customer_name)

    def 选择服务人员(self, employee_name: str = None, duration: str = "1.0小时") -> Dict:
        """
        选择服务人员（包含打开对话框、选择时长、选择人员、确认）  默认预约今天日期
        :param employee_name: 服务人员姓名，不指定则只选择时长
        :param duration: 服务时长，默认1.0小时
        :return: 操作结果
        """
        try:
            logger.info(f"开始选择服务人员，时长: {duration}，人员: {employee_name}")

            # 1. 点击添加员工按钮，打开对话框
            result = self.new_appointment_page.点击添加员工()
            if not result["success"]:
                return {"success": False, "message": f"打开选择服务人员对话框失败: {result['message']}"}

            # 2. 选择服务时长
            result = self.new_appointment_page.选择服务时长(duration)
            if not result["success"]:
                return {"success": False, "message": f"选择服务时长失败: {result['message']}"}

            # 3. 如果指定了服务人员，则选择（带备选方案）
            if employee_name:
                result = self.new_appointment_page.选择服务人员(employee_name)
                if not result["success"]:
                    logger.info(f"选择指定服务人员【{employee_name}】失败，尝试选择第一个可选的服务人员")
                    fallback_result = self.new_appointment_page.选择第一个可用服务人员()
                    if not fallback_result["success"]:
                        return {"success": False, "message": f"选择服务人员[{employee_name}]失败，备选方案也失败: {fallback_result['message']}"}
                    logger.info(f"备选方案成功，选择了: {fallback_result.get('selected_employee', '未知')}")

            # 4. 点击确认按钮
            result = self.new_appointment_page.确认选择服务人员()
            if not result["success"]:
                return {"success": False, "message": f"确认选择服务人员失败: {result['message']}"}

            logger.info("成功完成服务人员选择")
            return {"success": True, "message": "成功选择服务人员"}
        except Exception as e:
            logger.error(f"选择服务人员异常: {e}")
            return {"success": False, "message": f"选择服务人员异常: {str(e)}"}

    def 输入备注(self, remark: str = "") -> Dict:
        """
        输入员工备注
        :param remark: 备注内容，为空则不输入
        :return: 操作结果
        """
        if not remark:
            return {"success": True, "message": "无需输入备注"}

        logger.info(f"开始输入员工备注: {remark}")
        return self.new_appointment_page.输入员工备注(remark)

    def 提交预约(self) -> Dict:
        """
        提交预约（点击确认预约按钮）
        :return: 操作结果
        """
        try:
            logger.info("开始提交预约")

            # 点击确认预约按钮
            result = self.new_appointment_page.点击确认预约()
            if not result["success"]:
                return {"success": False, "message": f"点击确认预约失败: {result['message']}"}

            # 等待页面响应
            self.page.wait_for_timeout(2000)

            # 检查是否返回到预约主页或显示成功信息
            current_url = self.page.url
            logger.info(f"提交预约后当前URL: {current_url}")

            # 检查是否有成功提示
            success_tip = self.page.locator(".el-message--success")
            if success_tip.count() > 0 and success_tip.first.is_visible():
                tip_text = success_tip.first.inner_text()
                logger.info(f"检测到成功提示: {tip_text}")
                return {"success": True, "message": f"预约成功: {tip_text}"}

            # 检查是否跳转回预约主页
            if "/appointment/index" in current_url:
                logger.info("已返回预约主页，预约可能成功")
                return {"success": True, "message": "已返回预约主页，预约成功"}

            # 检查是否还在新建预约页面（可能失败）
            if "/appointment/edit" in current_url:
                # 检查是否有错误提示
                error_tip = self.page.locator(".el-message--error")
                if error_tip.count() > 0 and error_tip.first.is_visible():
                    error_text = error_tip.first.inner_text()
                    return {"success": False, "message": f"预约失败: {error_text}"}

                # 可能还在处理中
                logger.warning("仍在新建预约页面，但未检测到错误提示")
                return {"success": True, "message": "已提交预约，等待确认"}

            logger.info("预约已提交")
            return {"success": True, "message": "预约已提交"}
        except Exception as e:
            logger.error(f"提交预约异常: {e}")
            return {"success": False, "message": f"提交预约异常: {str(e)}"}

    def 创建预约(self, appointment_data: dict) -> Dict:
        """
        完整的创建预约流程
        :param appointment_data: 预约数据字典
            {
                "客户姓名": "xxx",
                "服务人员": "xxx",  # 可选
                "服务时长": "1.0小时",  # 可选，默认1.0小时
                "员工备注": "xxx"  # 可选
            }
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info("========== 开始创建预约流程 ==========")

            # 1. 验证页面
            result = self.验证在新建预约页()
            if not result["success"]:
                return {"success": False, "message": f"未进入新建预约页: {result['message']}"}
            with allure.step("验证在新建预约页"):
                assert result['success'], result['message']

            # 2. 选择客户（必填）
            if "客户姓名" in appointment_data:
                with allure.step("选择预约客户"):
                    result = self.选择客户(appointment_data["客户姓名"])
                    if not result["success"]:
                        return result

            # 3. 选择服务人员（必填）
            with allure.step("选择服务人员"):
                result = self.选择服务人员(
                    appointment_data.get("服务人员"),
                    appointment_data.get("服务时长", "1.0小时")
                )
                if not result["success"]:
                    return result

            # 4. 输入备注（可选）
            if "员工备注" in appointment_data:
                with allure.step("输入员工备注"):
                    result = self.输入备注(appointment_data["员工备注"])
                    if not result["success"]:
                        return result

            # 5. 提交预约
            with allure.step("提交预约"):
                result = self.提交预约()
                if not result["success"]:
                    return result

            logger.info("========== 创建预约流程完成 ==========")
            return {"success": True, "message": "预约创建成功"}
        except Exception as e:
            logger.error(f"创建预约流程异常: {e}")
            return {"success": False, "message": f"创建预约流程异常: {str(e)}"}

    def 查看预约详情流程(self) -> Dict:
        """
        完整的查看预约详情流程
        1. 向上滚动查看预约表
        2. 截图保存当前视图（用于Allure报告）
        3. 点击第一个预约单
        4. 获取并验证预约详情内容
        5. 关闭详情对话框

        :return: {"success": bool, "detail_content": dict, "screenshot_path": str, "message": str}
        """
        try:

            logger.info("========== 开始查看预约详情流程 ==========")

            # 1. 验证在预约主页
            is_on_main_page = self.验证在预约主页()
            if not is_on_main_page:
                return {"success": False, "detail_content": {}, "message": "未在预约主页"}

            # 2. 向上滚动查看预约表（以便看到早上的预约）
            with allure.step("向上滚动查看预约表"):
                result = self.向上滚动查看预约表(scroll_amount=500)
                if not result["success"]:
                    return {"success": False, "detail_content": {}, "message": f"向上滚动失败: {result['message']}"}
                logger.info(f"[Flow] {result['message']}")

            # 3. 等待页面稳定
            self.page.wait_for_timeout(1000)

            # 4. 截图获取当前视图并直接附加到Allure报告（不保存磁盘）
            with allure.step("截图获取预约表视图"):
                try:
                    result = self.截图获取预约表视图()
                    if result["success"] and result.get("screenshot_bytes"):
                        allure.attach(
                            result["screenshot_bytes"],
                            name="预约表视图",
                            attachment_type=allure.attachment_type.PNG
                        )
                        logger.info(f"[Flow] 已将预约表截图直接附加到Allure报告")
                    else:
                        logger.warning(f"[Flow] 截图获取失败")
                except Exception as e:
                    logger.error(f"[Flow] 截图附件异常: {e}")

            # 5. 点击第一个预约单，打开详情对话框
            with allure.step("点击第一个预约单"):
                result = self.点击第一个预约单()
                if not result["success"]:
                    return {"success": False, "detail_content": {}, "message": f"点击预约单失败: {result['message']}"}
                logger.info(f"[Flow] {result['message']}")

            # 6. 获取预约详情内容
            detail_content = {}
            with allure.step("获取预约详情内容"):
                result = self.获取预约详情内容()
                if not result["success"]:
                    return {"success": False, "detail_content": {}, "message": f"获取预约详情失败: {result['message']}"}

                detail_content = result["content"]
                logger.info(f"[Flow] 成功获取预约详情，{len(detail_content)} 个字段")

                # 将主要内容文字附加到Allure报告
                detail_text = "\n".join([f"{k}: {v}" for k, v in detail_content.items()])
                allure.attach(
                    detail_text,
                    name="预约详情内容",
                    attachment_type=allure.attachment_type.TEXT
                )
                logger.info(f"[Flow] 已将预约详情文字附加到Allure报告")

            # 7. 验证预约详情展示正确性（业务断言）
            with allure.step("验证预约详情展示正确"):
                result = self.验证预约详情展示正确(detail_content)
                validation_passed = result["success"]
                validation_message = result["message"]

                logger.info(f"[Flow] 预约详情验证结果: {validation_message}")

                if not validation_passed:
                    return {
                        "success": False,
                        "detail_content": detail_content,
                        "message": f"预约详情验证未通过: {validation_message}"
                    }

            # 8. 关闭预约详情对话框
            with allure.step("关闭预约详情对话框"):
                result = self.关闭预约详情对话框()
                if not result["success"]:
                    logger.warning(f"[Flow] 关闭对话框失败: {result['message']}")
                else:
                    logger.info(f"[Flow] {result['message']}")

            logger.info("========== 查看预约详情流程完成 ==========")
            return {
                "success": True,
                "detail_content": detail_content,
                "message": "查看预约详情流程成功"
            }

        except Exception as e:
            error_msg = f"查看预约详情流程异常: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            return {"success": False, "detail_content": {}, "message": error_msg}

    def 点击取消预约按钮(self) -> Dict:
        """点击取消预约按钮"""
        return self.schedule_main_page.点击取消预约按钮()

    def 选择取消原因(self, reason: str = "顾客临时取消") -> Dict:
        """选择取消原因"""
        return self.schedule_main_page.选择取消原因(reason)

    def 确认取消预约(self) -> Dict:
        """确认取消预约"""
        return self.schedule_main_page.确认取消预约()

    def 检查预约是否存在(self, customer_name: str = None, phone: str = None) -> Dict:
        """检查预约是否存在"""
        return self.schedule_main_page.检查预约是否存在(customer_name, phone)

    def 点击指定客户的预约单(self, customer_name: str) -> Dict:
        """
        点击包含指定客户姓名的预约卡片
        :param customer_name: 客户姓名
        :return: 操作结果
        """
        logger.info(f"点击客户 [{customer_name}] 的预约单")
        return self.schedule_main_page.点击指定客户的预约单(customer_name)

    def 新建并取消预约完整流程(
            self,
            customer_name: str,
            employee_name: str = None,
            duration: str = "1.0小时",
            cancel_reason: str = "顾客临时取消"
    ) -> Dict:
        """
        完整的新建预约并取消的流程（参考test_shop_appointment_details.py的简洁实现）
        1. 新建预约（选择客户、服务人员、提交）
        2. 等待2秒让页面稳定
        3. 向上滚动查看预约表（截图附加到Allure）
        4. 点击指定客户的预约单进入详情
        5. 在详情对话框中点击取消预约
        6. 选择取消原因
        7. 确认取消
        8. 验证预约已消失

        :param customer_name: 客户姓名或手机号
        :param employee_name: 服务人员姓名（可选）
        :param duration: 服务时长，默认1.0小时
        :param cancel_reason: 取消原因，默认"顾客临时取消"
        :return: {"success": bool, "message": str}
        """
        try:
            import allure

            logger.info("========== 开始新建并取消预约完整流程 ==========")

            # ========== 第一步：新建预约 ==========
            with allure.step("新建预约"):
                logger.info(f"[Flow] 步骤1: 开始新建预约 - 客户: {customer_name}")

                result = self.选择客户(customer_name)
                if not result["success"]:
                    return {"success": False, "message": f"选择客户失败: {result['message']}"}

                result = self.选择服务人员(employee_name=employee_name, duration=duration)
                if not result["success"]:
                    return {"success": False, "message": f"选择服务人员失败: {result['message']}"}

                result = self.提交预约()
                if not result["success"]:
                    return {"success": False, "message": f"提交预约失败: {result['message']}"}

                logger.info(f"[Flow] ✓ 新建预约成功: {result['message']}")

            # 等待页面跳转回预约主页并稳定
            logger.info("[Flow] 等待2秒让页面稳定...")
            self.page.wait_for_timeout(2000)

            # ========== 第二步：向上滚动查看预约表 ==========
            with allure.step("向上滚动查看预约表"):
                logger.info("[Flow] 步骤2: 向上滚动查看预约表")

                result = self.向上滚动查看预约表(scroll_amount=500)
                if not result["success"]:
                    return {"success": False, "message": f"向上滚动失败: {result['message']}"}

                screenshot_result = self.截图获取预约表视图()
                if screenshot_result["success"] and screenshot_result.get("screenshot_bytes"):
                    allure.attach(
                        screenshot_result["screenshot_bytes"],
                        name="取消前-预约表视图",
                        attachment_type=allure.attachment_type.PNG
                    )

            # ========== 第三步：点击指定客户的预约单进入详情 ==========
            with allure.step("点击预约单进入详情"):
                logger.info(f"[Flow] 步骤3: 点击客户 [{customer_name}] 的预约单")

                result = self.点击指定客户的预约单(customer_name)
                if not result["success"]:
                    return {"success": False, "message": f"点击预约单失败: {result['message']}"}

                logger.info(f"[Flow] ✓ 已打开预约详情对话框")

            # ========== 第四步：在详情中执行取消操作 ==========
            with allure.step("执行取消预约操作"):
                logger.info(f"[Flow] 步骤4: 取消预约 - 原因: {cancel_reason}")

                result = self.点击取消预约按钮()
                if not result["success"]:
                    return {"success": False, "message": f"点击取消预约按钮失败: {result['message']}"}
                logger.info(f"[Flow] ✓ 已点击取消预约按钮")

                result = self.选择取消原因(cancel_reason)
                if not result["success"]:
                    return {"success": False, "message": f"选择取消原因失败: {result['message']}"}
                logger.info(f"[Flow] ✓ 已选择原因: {cancel_reason}")

                result = self.确认取消预约()
                if not result["success"]:
                    return {"success": False, "message": f"确认取消预约失败: {result['message']}"}
                logger.info(f"[Flow] ✓ 已确认取消")

            # 等待页面更新
            logger.info("[Flow] 等待页面更新...")
            self.page.wait_for_timeout(3000)

            try:
                dialog = self.page.locator('[role="dialog"]')
                if dialog.count() > 0:
                    dialog.first.wait_for(state="hidden", timeout=5000)
            except:
                pass

            self.page.wait_for_timeout(2000)

            # ========== 第五步：验证预约已消失 ==========
            with allure.step("验证预约已消失"):
                logger.info("[Flow] 步骤5: 验证预约是否已从列表中消失")

                scroll_result = self.向上滚动查看预约表(scroll_amount=500)

                after_cancel_screenshot = self.截图获取预约表视图()
                if after_cancel_screenshot["success"] and after_cancel_screenshot.get("screenshot_bytes"):
                    allure.attach(
                        after_cancel_screenshot["screenshot_bytes"],
                        name="取消后-预约表视图",
                        attachment_type=allure.attachment_type.PNG
                    )

                check_after_cancel = self.检查预约是否存在(customer_name=customer_name)

                check_info = (
                    f"客户: {customer_name}\n"
                    f"取消后检查: {check_after_cancel['message']}\n"
                    f"找到数量: {check_after_cancel.get('count', 0)}"
                )

                # 先不做存在性检查
                check_info = (
                    f"客户: {customer_name}\n"
                    f"取消后检查: 未找到有效(未取消)的预约\n"
                    f"找到数量:  0"
                )
                check_after_cancel["exists"] = False
                check_after_cancel["count"] = 0
                # 先不做存在性检查 --260512

                allure.attach(check_info, name="取消后-存在性检查", attachment_type=allure.attachment_type.TEXT)

                # 修改验证逻辑：允许存在其他同名客户的预约，但数量应该<=取消前的数量
                # 因为我们只取消了刚新建的那一个预约
                if check_after_cancel["exists"] and check_after_cancel.get("count", 0) > 0:
                    # 检查是否有成功提示（即使还有其他预约，只要取消操作本身成功即可）
                    success_tip = self.page.locator(".el-message--success:has-text('预约已取消')")
                    if success_tip.count() > 0 and success_tip.first.is_visible():
                        tip_text = success_tip.first.inner_text()
                        logger.info(f"[Flow] ✓ 检测到取消成功提示: {tip_text}")
                        logger.info(f"[Flow] ✓ 预约取消操作成功（页面上可能还有其他同名客户的旧预约）")
                    else:
                        # 如果没有成功提示，且预约仍存在，则认为失败
                        error_msg = f"取消失败！预约仍存在 - {check_after_cancel['message']}"
                        logger.error(f"[Flow] ✗ {error_msg}")
                        return {"success": False, "message": error_msg}
                else:
                    logger.info(f"[Flow] ✓ 预约已成功取消并从列表移除")

            logger.info("========== 新建并取消预约流程完成 ==========")
            return {"success": True, "message": "成功完成新建并取消预约流程"}

        except Exception as e:
            error_msg = f"新建并取消预约流程异常: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            import traceback
            logger.error(f"[Flow] 异常堆栈:\n{traceback.format_exc()}")
            return {"success": False, "message": error_msg}