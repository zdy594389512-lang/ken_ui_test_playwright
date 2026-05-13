# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: manage_appointment_flow.py
@time: 2026-05-13 14:34
"""

from typing import Dict, List, Any
import allure

from config import logger
from flows.管理端.base_manage_flow import BaseManageFlow
from page_objects.管理端.预约模块.管理端_预约列表页 import 管理端_预约列表页


class ManageAppointmentFlow(BaseManageFlow):
    """管理端预约流程"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.appointment_page = 管理端_预约列表页(page)

    def 进入预约模块(self) -> Dict[str, Any]:
        """进入预约模块"""
        try:
            logger.info("[Flow] 进入预约模块")

            # 使用base flow的进入模块方法
            result = self.enter_module("预约")

            if not result["success"]:
                return result

            # 验证在预约列表页
            if not self.appointment_page.验证在预约列表页():
                return {"success": False, "message": "进入预约模块后未在预约列表页"}

            logger.info("[Flow] ✓ 成功进入预约模块")
            return {"success": True, "message": "成功进入预约模块"}

        except Exception as e:
            error_msg = f"进入预约模块失败: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            return {"success": False, "message": error_msg}

    def 按客户姓名查询(self, name: str) -> Dict[str, Any]:
        """按客户姓名查询预约"""
        try:
            logger.info(f"[Flow] 按客户姓名查询: {name}")

            # 重置查询条件
            self.appointment_page.点击重置()

            # 输入客户姓名
            result = self.appointment_page.输入客户姓名(name)
            if not result["success"]:
                return result

            # 点击查询
            result = self.appointment_page.点击查询()
            if not result["success"]:
                return result

            # 获取查询结果
            list_result = self.appointment_page.获取预约列表数据()

            # 直接使用已获取的数据生成Allure附件
            content = self._生成列表报告内容(list_result)
            allure.attach(content, name=f"按客户姓名查询结果-{name}", attachment_type=allure.attachment_type.TEXT)

            logger.info(f"[Flow] ✓ 按客户姓名查询完成，获取到 {list_result.get('total_count', 0)} 条记录")
            return {
                "success": True,
                "message": f"查询完成，获取到 {list_result.get('total_count', 0)} 条记录",
                "data": list_result.get("data", []),
                "total_count": list_result.get("total_count", 0)
            }

        except Exception as e:
            error_msg = f"按客户姓名查询失败: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            return {"success": False, "message": error_msg}

    def 按门店查询(self, store_name: str) -> Dict[str, Any]:
        """按门店查询预约"""
        try:
            logger.info(f"[Flow] 按门店查询: {store_name}")

            # 重置查询条件
            self.appointment_page.点击重置()

            # 选择门店
            result = self.appointment_page.选择门店(store_name)
            if not result["success"]:
                return result

            # 点击查询
            result = self.appointment_page.点击查询()
            if not result["success"]:
                return result

            # 获取查询结果
            list_result = self.appointment_page.获取预约列表数据()

            # 直接使用已获取的数据生成Allure附件
            content = self._生成列表报告内容(list_result)
            allure.attach(content, name=f"按门店查询结果-{store_name}", attachment_type=allure.attachment_type.TEXT)

            logger.info(f"[Flow] ✓ 按门店查询完成，获取到 {list_result.get('total_count', 0)} 条记录")
            return {
                "success": True,
                "message": f"查询完成，获取到 {list_result.get('total_count', 0)} 条记录",
                "data": list_result.get("data", []),
                "total_count": list_result.get("total_count", 0)
            }

        except Exception as e:
            error_msg = f"按门店查询失败: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            return {"success": False, "message": error_msg}

    def 按预约状态查询(self, status: str) -> Dict[str, Any]:
        """按预约状态查询"""
        try:
            logger.info(f"[Flow] 按预约状态查询: {status}")

            # 重置查询条件
            self.appointment_page.点击重置()

            # 选择状态
            result = self.appointment_page.选择预约状态(status)
            if not result["success"]:
                return result

            # 点击查询
            result = self.appointment_page.点击查询()
            if not result["success"]:
                return result

            # 获取查询结果
            list_result = self.appointment_page.获取预约列表数据()

            # 直接使用已获取的数据生成Allure附件
            content = self._生成列表报告内容(list_result)
            allure.attach(content, name=f"按状态查询结果-{status}", attachment_type=allure.attachment_type.TEXT)

            logger.info(f"[Flow] ✓ 按预约状态查询完成，获取到 {list_result.get('total_count', 0)} 条记录")
            return {
                "success": True,
                "message": f"查询完成，获取到 {list_result.get('total_count', 0)} 条记录",
                "data": list_result.get("data", []),
                "total_count": list_result.get("total_count", 0)
            }

        except Exception as e:
            error_msg = f"按预约状态查询失败: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            return {"success": False, "message": error_msg}

    def 组合查询(self, query_params: Dict[str, str]) -> Dict[str, Any]:
        """
        组合查询预约
        :param query_params: 查询参数字典，可包含：客户姓名、门店、预约状态
        """
        try:
            logger.info(f"[Flow] 组合查询: {query_params}")

            # 重置查询条件
            self.appointment_page.点击重置()

            # 设置查询条件
            if query_params.get("客户姓名"):
                self.appointment_page.输入客户姓名(query_params["客户姓名"])

            if query_params.get("门店"):
                self.appointment_page.选择门店(query_params["门店"])

            if query_params.get("预约状态"):
                self.appointment_page.选择预约状态(query_params["预约状态"])

            # 点击查询
            result = self.appointment_page.点击查询()
            if not result["success"]:
                return result

            # 获取查询结果
            list_result = self.appointment_page.获取预约列表数据()

            # 直接使用已获取的数据生成Allure附件
            content = self._生成列表报告内容(list_result)
            allure.attach(content, name=f"组合查询结果", attachment_type=allure.attachment_type.TEXT)

            logger.info(f"[Flow] ✓ 组合查询完成，获取到 {list_result.get('total_count', 0)} 条记录")
            return {
                "success": True,
                "message": f"查询完成，获取到 {list_result.get('total_count', 0)} 条记录",
                "data": list_result.get("data", []),
                "total_count": list_result.get("total_count", 0)
            }

        except Exception as e:
            error_msg = f"组合查询失败: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            return {"success": False, "message": error_msg}

    def 查询全部预约(self) -> Dict[str, Any]:
        """查询全部预约（不带任何条件）"""
        try:
            logger.info("[Flow] 查询全部预约")

            # 重置查询条件
            self.appointment_page.点击重置()

            # 点击查询
            result = self.appointment_page.点击查询()
            if not result["success"]:
                return result

            # 获取查询结果
            list_result = self.appointment_page.获取预约列表数据()

            # 直接使用已获取的数据生成Allure附件，避免重复查询
            content = self._生成列表报告内容(list_result)
            allure.attach(content, name="全部预约列表", attachment_type=allure.attachment_type.TEXT)

            logger.info(f"[Flow] ✓ 查询全部预约完成，获取到 {list_result.get('total_count', 0)} 条记录")
            return {
                "success": True,
                "message": f"查询完成，获取到 {list_result.get('total_count', 0)} 条记录",
                "data": list_result.get("data", []),
                "total_count": list_result.get("total_count", 0)
            }

        except Exception as e:
            error_msg = f"查询全部预约失败: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            return {"success": False, "message": error_msg}

    def _生成列表报告内容(self, list_result: Dict) -> str:
        """根据列表结果生成Allure报告内容"""
        try:
            if not list_result.get("success"):
                return f"获取列表数据失败: {list_result.get('message', '')}"

            data = list_result.get("data", [])
            total_count = list_result.get("total_count", 0)

            content = f"预约列表数据 (共{total_count}条):\n"
            content += "=" * 80 + "\n"

            for i, item in enumerate(data[:20], 1):  # 最多显示20条
                content += f"\n{i}. 客户: {item.get('客户', '')}\n"
                content += f"   会员级别: {item.get('会员级别', '')} | 预约日期: {item.get('预约日期', '')}\n"
                content += f"   门店: {item.get('门店名称', '')} | 时间: {item.get('开始时间', '')}-{item.get('结束时间', '')}\n"
                content += f"   服务人员: {item.get('预约服务人员', '')} | 项目: {item.get('项目', '')}\n"
                content += f"   状态: {item.get('预约状态', '')} | 来源: {item.get('预约来源', '')}\n"
                content += "-" * 80 + "\n"

            if total_count > 20:
                content += f"\n... 还有 {total_count - 20} 条记录 ...\n"

            return content
        except Exception as e:
            return f"生成报告内容失败: {str(e)}"

    def 查看预约详情(self, row_index: int = 0) -> Dict[str, Any]:
        """
        查看预约详情
        :param row_index: 行索引，从0开始
        """
        try:
            logger.info(f"[Flow] 查看第 {row_index + 1} 条预约详情")

            # 点击预约详情
            result = self.appointment_page.点击预约详情(row_index)
            if not result["success"]:
                return result

            # 获取详情内容
            detail_result = self.appointment_page.获取预约详情内容()
            if not detail_result["success"]:
                return detail_result

            # 截图详情
            screenshot = self.appointment_page.截图预约详情()
            if screenshot:
                allure.attach(screenshot, name="预约详情截图", attachment_type=allure.attachment_type.PNG)

            # 附加详情文本到Allure报告
            detail_data = detail_result.get("data", {})
            detail_text = detail_data.get("完整内容", "")
            if detail_text:
                allure.attach(detail_text, name="预约详情内容", attachment_type=allure.attachment_type.TEXT)

            # 验证详情内容
            if not detail_text or "预约" not in detail_text:
                return {"success": False, "message": "预约详情内容显示异常"}

            logger.info("[Flow] ✓ 查看预约详情成功")
            return {
                "success": True,
                "message": "查看预约详情成功",
                "data": detail_data
            }

        except Exception as e:
            error_msg = f"查看预约详情失败: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            return {"success": False, "message": error_msg}

    def 关闭预约详情(self) -> Dict[str, Any]:
        """关闭预约详情对话框"""
        try:
            logger.info("[Flow] 关闭预约详情")
            result = self.appointment_page.关闭预约详情()
            return result
        except Exception as e:
            error_msg = f"关闭预约详情失败: {str(e)}"
            logger.error(f"[Flow] {error_msg}")
            return {"success": False, "message": error_msg}
