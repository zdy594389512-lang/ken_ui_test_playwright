# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: base_manage_flow.py
@time: 2026-03-07 10:30
"""

from typing import Dict, Any, Optional

from page_objects.管理端.主菜单.管理端主页 import 管理端主页
from page_objects.管理端.登录模块.管理端登录页 import 管理端登录页


class BaseManageFlow:
    """管理端基础流程 - 登录、导航等通用功能"""

    def __init__(self, page):
        self.page = page
        self.login_page = 管理端登录页(page)
        self.home_page = 管理端主页(page)

    def _获取登录错误提示(self) -> Optional[str]:
        """获取登录页面的错误提示信息"""
        try:
            message = self.page.locator(".el-message .el-message__content")
            if message.count() > 0 and message.is_visible():
                return message.inner_text().strip()
            alert = self.page.locator("[role='alert']")
            if alert.count() > 0:
                return alert.inner_text().strip()
        except Exception:
            pass
        return None

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """
        登录管理端
        :return: dict, 包含 success、message、error_type 字段
        """
        try:
            self.login_page.登录管理端(username, password)
            self.page.wait_for_timeout(500)

            error_message = self._获取登录错误提示()
            if error_message:
                return {
                    "success": False,
                    "message": error_message,
                    "error_type": "login_error"
                }

            is_on_home = self.home_page.验证在主页()
            if is_on_home:
                return {
                    "success": True,
                    "message": "登录成功",
                    "error_type": None
                }
            else:
                return {
                    "success": False,
                    "message": "登录后未进入主页",
                    "error_type": "navigation_error"
                }
        except Exception as e:
            return {
                "success": False,
                "message": f"登录过程异常: {str(e)}",
                "error_type": "exception"
            }

    def enter_module(self, module_name: str) -> Dict[str, Any]:
        """
        进入指定模块
        :param module_name: 模块名称，如 "客户"、"预约"、"商品"等
        :return: dict
        """
        try:
            # 根据模块名称点击对应菜单
            menu_map = {
                "客户": getattr(self.home_page, "点击客户菜单", None),
                "总览": getattr(self.home_page, "点击总览菜单", None),
                "预约": getattr(self.home_page, "点击预约菜单", None),
                "商品": getattr(self.home_page, "点击商品菜单", None),
                "查单": getattr(self.home_page, "点击查单菜单", None),
                "营销": getattr(self.home_page, "点击营销菜单", None),
                "库存": getattr(self.home_page, "点击库存菜单", None),
                "财务": getattr(self.home_page, "点击财务菜单", None),
                "审批": getattr(self.home_page, "点击审批菜单", None),
                "观星台": getattr(self.home_page, "点击观星台菜单", None),
                "设置": getattr(self.home_page, "点击设置菜单", None),
            }

            click_menu = menu_map.get(module_name)
            if not click_menu:
                return {
                    "success": False,
                    "message": f"未知的模块: {module_name}"
                }

            click_menu()

            return {
                "success": True,
                "message": f"进入[{module_name}]模块ing"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"进入{module_name}模块失败: {str(e)}"
            }
