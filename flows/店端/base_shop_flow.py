# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: base_shop_flow.py
@time: 2026-03-07 16:20
"""

from typing import Dict, Any, Optional

from config import logger
from page_objects.店端.主菜单.店端_主页 import 店端主页
from page_objects.店端.登录模块.店端登录页 import 店端登录页


class BaseShopFlow:
    """店端基础流程 - 登录、导航等通用功能"""

    def __init__(self, page):
        self.page = page
        self.login_page = 店端登录页(page)
        self.home_page = 店端主页(page)

    def _获取登录错误提示(self) -> Optional[str]:
        """获取登录页面的错误提示信息"""
        try:
            # 尝试获取el-message错误提示
            message = self.page.locator(".el-message .el-message__content")
            if message.count() > 0 and message.is_visible():
                return message.inner_text().strip()

            # 尝试获取alert错误提示
            alert = self.page.locator("[role='alert']")
            if alert.count() > 0 and alert.is_visible():
                return alert.inner_text().strip()

            # 尝试获取表单验证错误提示
            form_error = self.page.locator(".el-form-item__error")
            if form_error.count() > 0 and form_error.is_visible():
                return form_error.inner_text().strip()

            # 尝试获取页面中的错误文本
            error_text = self.page.locator("text=密码或验证码不能为空, text=密码错误, text=账号不存在, text=账号不能为空")
            if error_text.count() > 0:
                return error_text.inner_text().strip()

        except Exception:
            pass
        return None

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """
        登录店端
        :param username: 用户名
        :param password: 密码
        :return: dict, 包含 success、message、error_type 字段
        """
        try:
            # 执行登录操作
            self.login_page.登录店端(username, password)
            self.page.wait_for_timeout(500)

            # 检查是否有错误提示
            error_message = self._获取登录错误提示()
            if error_message:
                # 判断错误类型
                error_type = "unknown"
                if "密码或验证码不能为空" in error_message:
                    error_type = "empty_password"
                elif "密码错误" in error_message:
                    error_type = "wrong_password"
                elif "账号不存在" in error_message or "账号不能为空" in error_message:
                    error_type = "account_error"

                return {
                    "success": False,
                    "message": error_message,
                    "error_type": error_type
                }

            # 验证是否登录成功（检查主页元素）
            try:
                # 等待主页元素出现
                self.page.wait_for_selector("text=总览, text=营业概况", timeout=3000)
                return {
                    "success": True,
                    "message": "登录成功",
                    "error_type": None
                }
            except Exception:
                # 检查是否仍在登录页
                if "/login" in self.page.url:
                    return {
                        "success": False,
                        "message": "登录后仍在登录页面，可能登录失败",
                        "error_type": "login_failed"
                    }
                else:
                    return {
                        "success": True,
                        "message": "登录成功",
                        "error_type": None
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
        :param module_name: 模块名称，如 "总览"、"客户"、"预约"、"开单"、"查单"、"库存"、"财务"、"展厅"、"观星台"、"帮助"等
        :return: dict
        """
        logger.info(f"尝试进入模块: {module_name}")
        try:
            # 根据模块名称点击对应菜单
            menu_map = {
                "总览": getattr(self.home_page, "点击总览菜单", None),
                "客户": getattr(self.home_page, "点击客户菜单", None),
                "预约": getattr(self.home_page, "点击预约菜单", None),
                "开单": getattr(self.home_page, "点击开单菜单", None),
                "查单": getattr(self.home_page, "点击查单菜单", None),
                "库存": getattr(self.home_page, "点击库存菜单", None),
                "财务": getattr(self.home_page, "点击财务菜单", None),
                "展厅": getattr(self.home_page, "点击展厅菜单", None),
                "观星台": getattr(self.home_page, "点击观星台菜单", None),
                "帮助": getattr(self.home_page, "点击帮助菜单", None),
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
                "message": f"点击并准备进入[{module_name}]模块"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"进入{module_name}模块失败: {str(e)}"
            }

    def 验证在主页(self) -> bool:
        """验证当前是否在店端主页"""
        try:
            # 检查URL
            if "/home" in self.page.url:
                return True
            # 检查主页元素
            return self.home_page.总览菜单.is_visible()
        except Exception:
            return False
