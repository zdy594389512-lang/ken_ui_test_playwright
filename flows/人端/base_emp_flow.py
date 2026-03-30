# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: base_emp_flow.py
@time: 2026-03-12
"""
from typing import Dict, Any, Optional

from config import logger
from page_objects.人端.登录模块.人端登录页 import 人端登录页
from page_objects.人端.主菜单.人端_主页 import 人端主页


class BaseEmpFlow:
    """人端基础Flow"""

    def __init__(self, page):
        self.page = page
        self.login_page = 人端登录页(page)
        self.home_page = 人端主页(page)

    def _获取登录错误提示(self) -> Optional[str]:
        """获取登录页面的错误提示信息"""
        try:
            self.page.wait_for_timeout(500)
            # 先检查对话框是否存在（不等待，立即返回）
            dialog = self.page.locator(".alert-dialog-container")
            # 如果元素不存在，直接返回None
            if dialog.count() == 0:
                return None

            # 存在对话框，继续获取内容
            dialog_content = dialog.locator(".alert-dialog-content")

            logger.info(f"登录错误提示: {dialog_content.inner_text().strip()}")
            if dialog_content.count() > 0 and dialog_content.is_visible():
                return dialog_content.inner_text().strip()
        except Exception as e:
            logger.error("获取登录错误提示失败:", e)
        return None

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """
        登录人端
        :param username: 用户名
        :param password: 密码
        :return: {"success": bool, "message": str, "error_type": str}
        """
        try:
            # 调用Page对象的登录方法
            self.login_page.登录人端(username, password)

            # 检查是否有错误提示
            error_message = self._获取登录错误提示()
            logger.info(f"登录错误提示: {error_message}")
            if error_message:
                return {
                    "success": False,
                    "message": error_message,
                    "error_type": "login_error"
                }

            return {
                "success": True,
                "message": "登录页操作完成",
                "error_type": None
            }

        except Exception as e:
            # raise AssertionError(f"登录失败-操作异常: {e}") from e
            return {
                "success": False,
                "message": f"登录过程异常: {str(e)}",
                "error_type": "exception"
            }

    def enter_module(self, module_name: str) -> Dict[str, Any]:
        """
        进入指定模块
        :param module_name: 模块名称（首页/客户宝/运营宝/我的）
        :return: {"success": bool, "message": str}
        """
        try:
            # 根据模块名称点击对应菜单
            menu_map = {
                "首页": getattr(self.home_page, "点击首页", None),
                "客户宝": getattr(self.home_page, "点击客户宝", None),
                "运营宝": getattr(self.home_page, "点击运营宝", None),
                "我的": getattr(self.home_page, "点击我的", None),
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
                "message": f"成功进入 {module_name} 模块"
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"进入 {module_name} 模块失败: {str(e)}"
            }
