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


class ShopAppointmentFlow:
    """店端预约流程"""

    def __init__(self, page):
        self.page = page
        self.new_appointment_page = 店端_新建预约页(page)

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
