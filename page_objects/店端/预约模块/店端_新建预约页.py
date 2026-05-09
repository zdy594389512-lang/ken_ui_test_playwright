# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 店端_新建预约页.py
@time: 2026-05-08 18:24
"""

from typing import Dict

from playwright.sync_api import Locator, expect

from config import logger
from driver.base_page import BasePage


class 店端_新建预约页(BasePage):
    """店端新建预约页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 页面标题
        self.页面标题 = page.get_by_text("新建预约", exact=True)

        # 返回按钮
        self.返回按钮 = page.get_by_text("返回", exact=True)

        # 预约客户
        self.预约客户输入框 = page.get_by_role("combobox", name="* 预约客户")

        # 到店日期
        self.到店日期输入框 = page.get_by_role("combobox", name="* 到店日期")

        # 添加员工按钮
        self.添加员工按钮 = page.get_by_text("+ 添加员工", exact=True)

        # 人数显示
        self.人数显示 = page.locator("text=人数").locator("..").locator("div:nth-child(2)")

        # 房间输入框
        self.房间输入框 = page.get_by_role("textbox", name="房间")

        # 添加项目按钮
        self.添加项目按钮 = page.get_by_text("+ 添加项目", exact=True)

        # 员工备注
        self.员工备注输入框 = page.get_by_role("textbox", name="员工备注")

        # 取消按钮
        self.取消按钮 = page.get_by_role("button", name="取消")

        # 确认预约按钮
        self.确认预约按钮 = page.get_by_role("button", name="确认预约")

    def 验证在新建预约页(self) -> Dict:
        """验证当前在新建预约页"""
        try:
            self.页面标题.wait_for(state="visible", timeout=5000)
            title_text = self.页面标题.inner_text()
            assert title_text == "新建预约", f"页面标题不是'新建预约'，而是'{title_text}'"
            logger.info("成功进入: 店端_新建预约页")
            return {"success": True, "message": "进入了新建预约页"}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def 选择客户(self, customer_name: str) -> Dict:
        """
        选择预约客户
        :param customer_name: 客户姓名或手机号
        :return: 操作结果
        """
        try:
            logger.info(f"开始选择客户: {customer_name}")

            # 点击客户输入框
            self.预约客户输入框.click()
            self.page.wait_for_timeout(500)

            # 输入客户名称搜索
            self.预约客户输入框.fill(customer_name)
            self.page.wait_for_timeout(2000)

            # 等待并点击下拉列表中的客户选项（tooltip或listbox item）
            # 方法1：尝试通过role定位option
            customer_option = self.page.get_by_role("option", name=customer_name)
            if customer_option.count() > 0 and customer_option.first.is_visible():
                customer_option.first.click()
                logger.info("通过option角色定位到客户选项")
            else:
                # 方法2：定位包含客户名称的下拉列表项
                dropdown_item = self.page.locator(".el-select-dropdown__item").filter(has_text=customer_name)
                if dropdown_item.count() > 0 and dropdown_item.first.is_visible():
                    dropdown_item.first.click()
                    logger.info("通过dropdown item定位到客户选项")
                else:
                    # 方法3：定位可见的包含客户名称的tooltip/弹出层元素
                    visible_option = self.page.locator("[class*='popper']:visible, [class*='dropdown']:visible, [class*='tooltip']:visible").filter(has_text=customer_name).first
                    if visible_option.count() > 0 and visible_option.is_visible():
                        visible_option.click()
                        logger.info("通过visible popper定位到客户选项")
                    else:
                        raise Exception(f"未找到客户选项: {customer_name}")

            self.page.wait_for_timeout(1000)

            # 验证客户已选中
            # 选择后，输入框可能从combobox变为disabled的textbox
            try:
                # 方法1：检查原combobox是否变为disabled
                expect(self.预约客户输入框).to_be_disabled(timeout=2000)
            except:
                # 方法2：检查是否存在disabled的textbox包含客户名称
                customer_textbox = self.page.get_by_role("textbox", name="* 预约客户")
                expect(customer_textbox).to_be_disabled(timeout=2000)
                expect(customer_textbox).to_have_value(customer_name, timeout=1000)

            logger.info(f"成功选择客户: {customer_name}")
            return {"success": True, "message": f"已选择客户: {customer_name}"}
        except Exception as e:
            logger.error(f"选择客户失败: {e}")
            return {"success": False, "message": f"选择客户失败: {e}"}

    def 获取到店日期(self) -> str:
        """获取当前到店日期"""
        try:
            date_value = self.到店日期输入框.input_value()
            logger.info(f"当前到店日期: {date_value}")
            return date_value
        except Exception as e:
            logger.error(f"获取到店日期失败: {e}")
            return ""

    def 点击添加员工(self) -> Dict:
        """点击添加员工按钮，打开选择服务人员对话框"""
        try:
            self.添加员工按钮.click()
            self.page.wait_for_timeout(500)

            # 验证对话框出现
            dialog = self.page.locator("role=dialog[name='选择服务人员']")
            dialog.wait_for(state="visible", timeout=5000)
            logger.info("已打开选择服务人员对话框")
            return {"success": True, "message": "已打开选择服务人员对话框"}
        except Exception as e:
            logger.error(f"打开选择服务人员对话框失败: {e}")
            return {"success": False, "message": f"打开选择服务人员对话框失败: {e}"}

    def 选择服务时长(self, duration: str = "1.0小时") -> Dict:
        """
        在选择服务人员对话框中选择服务时长
        :param duration: 服务时长，如 '1.0小时', '1.5小时', '2.0小时'
        :return: 操作结果
        """
        try:
            logger.info(f"开始选择服务时长: {duration}")

            # 点击服务时长选项
            duration_option = self.page.get_by_text(duration, exact=True)
            duration_option.wait_for(state="visible", timeout=3000)
            duration_option.click()
            self.page.wait_for_timeout(500)

            logger.info(f"成功选择服务时长: {duration}")
            return {"success": True, "message": f"已选择服务时长: {duration}"}
        except Exception as e:
            logger.error(f"选择服务时长失败: {e}")
            return {"success": False, "message": f"选择服务时长失败: {e}"}

    def 选择服务人员(self, employee_name: str) -> Dict:
        """
        在选择服务人员对话框中选择服务人员
        :param employee_name: 服务人员姓名
        :return: 操作结果
        """
        try:
            logger.info(f"开始选择服务人员: {employee_name}")

            # 在对话框中查找服务人员（排除对话框标题等）
            dialog = self.page.locator("role=dialog[name='选择服务人员']")
            employee_row = dialog.locator(f"text={employee_name}").first

            # 等待元素可见并点击
            employee_row.wait_for(state="visible", timeout=3000)
            employee_row.scroll_into_view_if_needed()
            self.page.wait_for_timeout(300)
            employee_row.click()
            self.page.wait_for_timeout(500)

            logger.info(f"成功选择服务人员: {employee_name}")
            return {"success": True, "message": f"已选择服务人员: {employee_name}"}
        except Exception as e:
            logger.error(f"选择服务人员失败: {e}")
            return {"success": False, "message": f"选择服务人员失败: {e}"}

    def 选择第一个可用服务人员(self) -> Dict:
        """
        选择第一个可用的服务人员（备选方案）
        :return: 操作结果，包含选中的服务人员姓名
        """
        try:
            logger.info("开始选择第一个可用服务人员")

            # 在对话框中查找服务人员列表区域
            dialog = self.page.locator("role=dialog[name='选择服务人员']")

            # 方法1：尝试通过已知的班次文字定位服务人员行
            # 服务人员列表中每行都有"通班"文字
            employee_rows = dialog.locator("text=通班")
            if employee_rows.count() > 0:
                first_row = employee_rows.first
                first_row.scroll_into_view_if_needed()
                self.page.wait_for_timeout(300)
                first_row.click()
                self.page.wait_for_timeout(500)

                logger.info(f"成功选择第一个可用服务人员")
                return {
                    "success": True,
                    "message": "已选择第一个可用服务人员",
                    "selected_employee": "已选择"
                }

            # 方法2：如果找不到"通班"，尝试查找checkbox并点击其父级容器
            checkboxes = dialog.locator(".el-checkbox")
            if checkboxes.count() > 0:
                first_checkbox = checkboxes.first
                first_checkbox.scroll_into_view_if_needed()
                self.page.wait_for_timeout(300)
                first_checkbox.click()
                self.page.wait_for_timeout(500)

                logger.info(f"成功选择第一个可用服务人员（通过checkbox）")
                return {
                    "success": True,
                    "message": "已选择服务人员",
                    "selected_employee": "未知"
                }

            logger.warning("没有找到任何可选的服务人员")
            return {"success": False, "message": "没有可用的服务人员"}

        except Exception as e:
            logger.error(f"选择第一个可用服务人员失败: {e}")
            return {"success": False, "message": f"选择第一个可用服务人员失败: {e}"}

    def 确认选择服务人员(self) -> Dict:
        """在选择服务人员对话框中点击确认按钮"""
        try:
            confirm_button = self.page.locator("role=dialog").get_by_role("button", name="确认")
            confirm_button.wait_for(state="visible", timeout=3000)
            confirm_button.click()

            # 等待对话框完全关闭（包括overlay）
            try:
                dialog = self.page.locator("role=dialog[name='选择服务人员']")
                dialog.wait_for(state="hidden", timeout=5000)
            except:
                # 如果对话框仍然可见，尝试再次点击
                if dialog.is_visible():
                    logger.warning("对话框仍然可见，尝试再次点击确认")
                    confirm_button.click()
                    dialog.wait_for(state="hidden", timeout=5000)

            # 额外等待确保overlay消失
            self.page.wait_for_timeout(1000)

            logger.info("已确认选择服务人员")
            return {"success": True, "message": "已确认选择服务人员"}
        except Exception as e:
            logger.error(f"确认选择服务人员失败: {e}")
            return {"success": False, "message": f"确认选择服务人员失败: {e}"}

    def 点击添加项目(self) -> Dict:
        """点击添加项目按钮，打开选择预约项目对话框"""
        try:
            self.添加项目按钮.click()
            self.page.wait_for_timeout(500)
            logger.info("已点击添加项目按钮")
            return {"success": True, "message": "已点击添加项目按钮"}
        except Exception as e:
            logger.error(f"点击添加项目按钮失败: {e}")
            return {"success": False, "message": f"点击添加项目按钮失败: {e}"}

    def 输入员工备注(self, remark: str) -> Dict:
        """
        输入员工备注
        :param remark: 备注内容
        :return: 操作结果
        """
        try:
            self.员工备注输入框.click()
            self.page.wait_for_timeout(300)
            self.员工备注输入框.fill(remark)
            self.page.wait_for_timeout(300)
            logger.info(f"已输入员工备注: {remark}")
            return {"success": True, "message": "已输入员工备注"}
        except Exception as e:
            logger.error(f"输入员工备注失败: {e}")
            return {"success": False, "message": f"输入员工备注失败: {e}"}

    def 点击确认预约(self) -> Dict:
        """点击确认预约按钮提交预约"""
        try:
            # 确保按钮可点击
            self.确认预约按钮.wait_for(state="visible", timeout=5000)
            expect(self.确认预约按钮).to_be_enabled(timeout=3000)

            self.确认预约按钮.click()
            self.page.wait_for_timeout(1000)
            logger.info("已点击确认预约按钮")
            return {"success": True, "message": "已点击确认预约按钮"}
        except Exception as e:
            logger.error(f"点击确认预约按钮失败: {e}")
            return {"success": False, "message": f"点击确认预约按钮失败: {e}"}

    def 点击取消(self) -> Dict:
        """点击取消按钮"""
        try:
            self.取消按钮.click()
            self.page.wait_for_timeout(500)
            logger.info("已点击取消按钮")
            return {"success": True, "message": "已点击取消按钮"}
        except Exception as e:
            logger.error(f"点击取消按钮失败: {e}")
            return {"success": False, "message": f"点击取消按钮失败: {e}"}

    def 点击返回(self) -> Dict:
        """点击返回按钮"""
        try:
            self.返回按钮.click()
            self.page.wait_for_timeout(500)
            logger.info("已点击返回按钮")
            return {"success": True, "message": "已点击返回按钮"}
        except Exception as e:
            logger.error(f"点击返回按钮失败: {e}")
            return {"success": False, "message": f"点击返回按钮失败: {e}"}
