# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约管理_预约详情页.py
@time: 2026-05-06 17:25
"""

from typing import Dict
from config import logger
from driver.base_page import BasePage


class 人端_预约管理_预约详情页(BasePage):
    """人端预约管理预约详情页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        # 标题与tab
        self.预约管理_预约详情页标题 = page.locator(".toolbar__title").filter(has_text="预约详情")

        self.预约日期 = page.get_by_text("预约日期").locator("../div").nth(1)
        self.服务人员 = page.get_by_text("服务人员", exact=True).locator("../../div").nth(1)
        self.预约项目 = page.get_by_text("预约项目", exact=True).locator("../../div").nth(1)

        self.客户到店 = page.locator("ons-button").get_by_text("客户到店")
        self.保存修改 = page.locator("ons-button").get_by_text("保存修改")

        self.取消预约 = page.get_by_text("取消预约", exact=True)

        # 预约状态切换按钮（右上角的下拉框，不能用text定位）
        # 使用CSS选择器定位el-select组件（位于客户信息区域右侧）
        self.预约状态下拉框 = page.locator(".customer-info .el-select")
        self.预约状态下拉输入框 = page.locator(".customer-info .el-select .el-input__inner")

        # 预约取消原因区域
        self.取消原因区域_标题 = page.get_by_text("选择取消原因", exact=True)
        self.取消原因_临时取消 = page.locator("ons-list-item").filter(has_text = "顾客临时取消")

        self.确认取消预约 = self.取消原因区域_标题.locator("../..").get_by_text("确认取消")

    def 验证在预约详情页(self) -> bool:
        """验证当前在预约详情页"""
        self.等待页面稳定()
        try:
            self.预约管理_预约详情页标题.wait_for(state="visible")
            self.时间表_tab.wait_for(state="visible")
            self.预约表_tab.wait_for(state="visible")
            self.房间表_tab.wait_for(state="visible")

            # 验证默认选中时间表tab
            class_attr = self.时间表_tab.get_attribute("class")
            if class_attr is None or "checked" not in class_attr.split():
                return False
            self.page.wait_for_timeout(500)
            return True
        except:
            return False

    def 获取预约详情(self):
        try:
            date = self.预约日期.inner_text().strip()
            service_person = self.服务人员.inner_text().strip()
            project = self.预约项目.inner_text().strip()
            return {"success": True, "message": f"预约日期： {date} 服务人员： {service_person} 预约项目： {project}"}
        except Exception as e:
            logger.error(f"获取预约详情失败：{e}")
            return {"success": False, "message": f"获取预约详情失败：{e}"}


    def 点击客户到店(self):
        self.客户到店.click()
        self.等待页面稳定()

    def 点击保存修改(self):
        self.保存修改.click()
        self.等待页面稳定()

    def 点击取消预约(self):
        self.取消预约.click()
        self.等待页面稳定()

    def 选择预约取消原因(self, reason_text: str= '顾客临时取消'):
        """选择预约取消原因"""
        # 先写死它，后续再考虑map获取
        if reason_text == '顾客临时取消':
            reason_item = self.取消原因_临时取消
        else:
            reason_item = self.取消原因_临时取消
        reason_item.click()
        self.page.wait_for_timeout(200)
        # 检查该原因被选中了
        cancel_reason_class = reason_item.get_attribute("class")
        if cancel_reason_class is not None and "main-color" in cancel_reason_class.split():
            return True
        else:
            return False

    def 点击确认取消预约(self):
        self.确认取消预约.click()
        self.等待页面稳定()

    def 获取当前预约状态(self) -> Dict:
        """
        获取当前预约状态
        :return: {"success": bool, "status": str, "message": str}
        """
        try:
            logger.info("开始获取当前预约状态")

            # 等待页面稳定
            self.等待页面稳定()
            self.page.wait_for_timeout(1000)

            # 尝试多种定位策略（按优先级排序）
            status_selectors = [
                # 策略1：客户信息区域内的select组件
                ".customer-info .el-select",
                # 策略2：任何包含"到店"、"离店"、"未到店"文字的select
                "select:visible",
                # 策略3：el-select组件（可能在其他位置）
                ".el-select:visible",
                # 策略4：包含特定class的下拉框
                "[class*='select']:visible",
                # 策略5：通过role定位combobox
                "role=combobox[name]:visible"
            ]

            select_element = None
            for selector in status_selectors:
                try:
                    element = self.page.locator(selector)
                    if element.count() > 0 and element.first.is_visible():
                        select_element = element.first
                        logger.info(f"找到状态下拉框，使用选择器: {selector}")
                        break
                except Exception as e:
                    logger.debug(f"选择器 [{selector}] 不适用: {e}")
                    continue

            if not select_element:
                logger.error("未找到状态下拉框元素")
                # 打印页面部分HTML用于调试
                try:
                    page_html = self.page.content()[:2000]
                    logger.debug(f"页面HTML片段: {page_html}")
                except:
                    pass
                return {"success": False, "status": "", "message": "未找到状态下拉框元素"}

            # 获取下拉框的当前值
            current_status = ""

            # 方法1：从input元素获取值
            try:
                input_el = select_element.locator(".el-input__inner, input")
                if input_el.count() > 0:
                    current_status = input_el.first.input_value()
                    if current_status:
                        logger.info(f"从input获取状态成功: {current_status}")
            except Exception as e:
                logger.debug(f"从input获取状态失败: {e}")

            # 方法2：如果方法1失败，尝试从文本内容获取
            if not current_status:
                try:
                    current_status = select_element.inner_text().strip()
                    if current_status:
                        logger.info(f"从文本内容获取状态: {current_status}")
                except Exception as e:
                    logger.debug(f"从文本内容获取状态失败: {e}")

            # 方法3：如果都失败，尝试获取value属性
            if not current_status:
                try:
                    current_status = select_element.get_attribute("value") or ""
                    if current_status:
                        logger.info(f"从value属性获取状态: {current_status}")
                except Exception as e:
                    logger.debug(f"从value属性获取状态失败: {e}")

            if not current_status:
                return {"success": False, "status": "", "message": "无法获取状态值"}

            logger.info(f"当前预约状态: {current_status}")
            return {
                "success": True,
                "status": current_status,
                "message": f"当前状态: {current_status}"
            }
        except Exception as e:
            logger.error(f"获取预约状态失败: {e}")
            return {"success": False, "status": "", "message": f"获取预约状态失败: {e}"}

    def 切换预约状态(self, target_status: str) -> Dict:
        """
        切换预约状态（到店、离店、未到店）
        注意：点击状态按钮后会弹出Dialog，需要在Dialog中选择
        :param target_status: 目标状态（"到店"、"离店"、"未到店"）
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"开始切换预约状态，目标状态: {target_status}")

            # 等待页面稳定
            self.等待页面稳定()
            self.page.wait_for_timeout(500)

            # 使用与获取状态相同的多策略定位状态按钮
            status_selectors = [
                ".customer-info .el-select",
                ".el-select:visible",
                "[class*='select']:visible"
            ]

            select_element = None
            for selector in status_selectors:
                try:
                    element = self.page.locator(selector)
                    if element.count() > 0 and element.first.is_visible():
                        select_element = element.first
                        logger.info(f"找到状态按钮进行切换，选择器: {selector}")
                        break
                except:
                    continue

            if not select_element:
                return {"success": False, "message": "未找到状态按钮"}

            # 点击状态按钮（会弹出Dialog）
            select_element.click()
            self.page.wait_for_timeout(800)

            # 等待状态选择Dialog出现
            # Dialog标题通常是"请选择预约状态"
            dialog_selectors = [
                "role=dialog[name='请选择预约状态']",
                ".el-dialog:visible",
                "[class*='dialog']:visible",
                "role=dialog:visible"
            ]

            dialog = None
            for dlg_selector in dialog_selectors:
                try:
                    dlg = self.page.locator(dlg_selector)
                    if dlg.count() > 0 and dlg.first.is_visible():
                        dialog = dlg.first
                        logger.info(f"找到状态选择Dialog，使用选择器: {dlg_selector}")
                        break
                except:
                    continue

            if not dialog:
                logger.warning("未找到状态选择Dialog")
                # 调试：截图保存
                try:
                    self.page.screenshot(path=f"debug_no_dialog_{target_status}.png")
                    logger.info(f"已保存截图: debug_no_dialog_{target_status}.png")
                except:
                    pass
                return {"success": False, "message": "未找到状态选择Dialog"}

            # 在Dialog中查找目标状态选项
            # 支持多种匹配方式：精确匹配或包含匹配
            option_patterns = [target_status]
            if target_status == "到店":
                option_patterns.extend(["已到店"])
            elif target_status == "离店":
                option_patterns.extend(["已离店"])
            elif target_status == "未到店":
                option_patterns.extend(["未到店"])

            status_option = None
            for pattern in option_patterns:
                try:
                    # 尝试在Dialog中查找包含目标文字的元素
                    option = dialog.get_by_text(pattern, exact=False)
                    if option.count() > 0 and option.first.is_visible():
                        status_option = option.first
                        option_text = option.first.inner_text().strip()
                        logger.info(f"在Dialog中找到状态选项: {option_text} (匹配模式: {pattern})")
                        break
                except Exception as e:
                    logger.debug(f"匹配模式 [{pattern}] 失败: {e}")
                    continue

            if not status_option:
                logger.warning(f"在Dialog中未找到状态选项: {target_status}")
                # 打印Dialog中的所有可见文本用于调试
                try:
                    dialog_text = dialog.inner_text()
                    logger.info(f"Dialog内容:\n{dialog_text}")
                except:
                    pass
                # 关闭Dialog
                try:
                    close_btn = dialog.locator(".el-dialog__close, [class*='close']")
                    if close_btn.count() > 0:
                        close_btn.first.click()
                except:
                    self.page.keyboard.press("Escape")
                return {"success": False, "message": f"在Dialog中未找到状态选项: {target_status}"}

            # 点击目标选项
            status_option.click()
            self.page.wait_for_timeout(500)

            logger.info(f"已选择目标状态: {target_status}")
            return {"success": True, "message": f"已切换到: {target_status}"}

        except Exception as e:
            logger.error(f"切换预约状态失败: {e}")
            return {"success": False, "message": f"切换预约状态失败: {e}"}

    def 等待页面加载完成(self, timeout: int = 10000) -> bool:
        """
        等待页面加载动画完成
        :param timeout: 超时时间（毫秒）
        :return: 是否加载完成
        """
        try:
            logger.info("等待页面加载完成")

            # 方法1：等待loading动画消失（如果有的话）
            loading = self.page.locator(".loading, .el-loading-mask, [class*='loading']")
            if loading.count() > 0 and loading.first.is_visible():
                loading.first.wait_for(state="hidden", timeout=timeout)
                logger.info("Loading动画已消失")

            # 方法2：等待页面稳定（网络空闲）
            self.page.wait_for_load_state("networkidle", timeout=timeout)

            # 方法3：额外等待确保渲染完成
            self.page.wait_for_timeout(1000)

            # 验证关键元素可见
            self.预约管理_预约详情页标题.wait_for(state="visible", timeout=3000)

            logger.info("页面加载完成")
            return True

        except Exception as e:
            logger.warning(f"等待页面加载时出现异常: {e}")
            # 即使有异常，也尝试继续
            self.page.wait_for_timeout(2000)
            return False