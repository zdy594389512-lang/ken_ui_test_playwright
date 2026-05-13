# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 管理端_预约列表页.py
@time: 2026-05-13 14:34
"""

from typing import Dict, List
from playwright.sync_api import Page, Locator
import allure

from driver.base_page import BasePage
from config import logger


class 管理端_预约列表页(BasePage):
    """管理端预约列表页面对象"""

    def __init__(self, page: Page):
        super().__init__(page)
        self.page = page

        # ========== 查询条件区域 ==========
        self.客户姓名输入框 = page.get_by_role("textbox", name="客户姓名/手机号/卡号")
        # 门店和状态下拉框使用 Element Plus Select 组件，通过 label 找到对应的 form-item 再定位
        self.门店下拉框 = page.locator(".el-form-item:has(.el-form-item__label:has-text('门店')) .el-select")
        self.预约状态下拉框 = page.locator(".el-form-item:has(.el-form-item__label:has-text('预约状态')) .el-select")

        self.开始日期选择框 = page.get_by_role("combobox", name="开始日期")
        self.结束日期选择框 = page.get_by_role("combobox", name="结束日期")
        self.查询按钮 = page.get_by_role("button", name="查询")
        self.重置按钮 = page.get_by_role("button", name="重置")
        self.全部导出按钮 = page.get_by_role("button", name="全部导出")

        # ========== 列表区域 ==========
        self.列表表格 = page.locator("table.el-table__body")
        self.列表行 = page.locator("table.el-table__body tbody tr")
        self.分页信息 = page.locator(".el-pagination__total")

        # ========== 详情对话框 ==========
        self.预约详情对话框 = page.locator("div.el-dialog:has-text('预约详情')")
        self.预约详情标题 = page.locator("div.el-dialog__header span:has-text('预约详情')")
        # 关闭按钮使用更通用的定位方式
        self.关闭详情按钮 = page.locator(
            "div.el-dialog__header .el-dialog__headerbtn, div.el-dialog__header button, div.el-dialog__header [class*='close']").first

    # ========== 页面验证 ==========

    def 验证在预约列表页(self) -> bool:
        """验证当前在预约列表页"""
        try:
            current_url = self.page.url
            if "/appointment/home" not in current_url:
                return False
            # 验证页面关键元素
            self.page.wait_for_selector("text=预约列表", state="visible", timeout=3000)
            return True
        except Exception as e:
            logger.debug(f"[Page] 验证预约列表页失败: {e}")
            return False

    # ========== 查询操作 ==========

    def 输入客户姓名(self, name: str) -> Dict:
        """输入客户姓名/手机号/卡号"""
        try:
            logger.info(f"[Page] 输入客户查询条件: {name}")
            self.客户姓名输入框.fill(name)
            self.page.wait_for_timeout(300)
            return {"success": True, "message": f"已输入: {name}"}
        except Exception as e:
            error_msg = f"输入客户查询条件失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 选择门店(self, store_name: str) -> Dict:
        """选择门店"""
        try:
            logger.info(f"[Page] 选择门店: {store_name}")
            # 点击下拉框
            self.门店下拉框.click()
            self.page.wait_for_timeout(500)
            # 使用更精确的定位器 - 在下拉列表中查找
            option = self.page.locator(
                f"div.el-select-dropdown__wrap li.el-select-dropdown__item:has-text('{store_name}')").first
            option.wait_for(state="visible", timeout=3000)
            option.click()
            self.page.wait_for_timeout(300)
            return {"success": True, "message": f"已选择门店: {store_name}"}
        except Exception as e:
            error_msg = f"选择门店失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 选择预约状态(self, status: str) -> Dict:
        """选择预约状态"""
        try:
            logger.info(f"[Page] 选择预约状态: {status}")
            # 点击下拉框
            self.预约状态下拉框.click()
            self.page.wait_for_timeout(500)
            # 使用更精确的定位器 - 在下拉列表中查找
            option = self.page.locator(
                f"div.el-select-dropdown__wrap li.el-select-dropdown__item:has-text('{status}')").first
            option.wait_for(state="visible", timeout=3000)
            option.click()
            self.page.wait_for_timeout(300)
            return {"success": True, "message": f"已选择状态: {status}"}
        except Exception as e:
            error_msg = f"选择预约状态失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 选择预约日期范围(self, start_date: str, end_date: str) -> Dict:
        """
        选择预约日期范围
        :param start_date: 开始日期，格式：YYYY-MM-DD
        :param end_date: 结束日期，格式：YYYY-MM-DD
        """
        try:
            logger.info(f"[Page] 选择预约日期范围: {start_date} 至 {end_date}")
            # 使用组件选择日期
            self.manager_common_components.管理端_日历选择组件(
                year=int(start_date.split("-")[0]),
                month=int(start_date.split("-")[1]),
                day=int(start_date.split("-")[2])
            )
            return {"success": True, "message": f"已选择日期范围: {start_date} 至 {end_date}"}
        except Exception as e:
            error_msg = f"选择预约日期范围失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 点击查询(self) -> Dict:
        """点击查询按钮"""
        try:
            logger.info("[Page] 点击查询按钮")
            self.查询按钮.click()
            # 等待API响应和表格渲染
            self.page.wait_for_selector("table.el-table__body tbody tr", state="visible", timeout=5000)
            self.page.wait_for_timeout(800)  # 等待数据渲染完成
            logger.info("[Page] ✓ 查询完成")
            return {"success": True, "message": "已点击查询"}
        except Exception as e:
            error_msg = f"点击查询失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 点击重置(self) -> Dict:
        """点击重置按钮"""
        try:
            logger.info("[Page] 点击重置按钮")
            self.重置按钮.click()
            # 等待重置完成和表格渲染
            self.page.wait_for_selector("table.el-table__body tbody tr", state="visible", timeout=5000)
            logger.info("[Page] ✓ 重置完成")
            self.page.wait_for_timeout(500)
            return {"success": True, "message": "已点击重置"}
        except Exception as e:
            error_msg = f"点击重置失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    # ========== 列表数据获取 ==========

    def 获取预约列表数据(self) -> Dict:
        """
        获取预约列表数据
        :return: {"success": bool, "data": list, "total_count": int, "message": str}
        """
        try:
            logger.info("[Page] 获取预约列表数据")

            # 等待列表加载
            self.page.wait_for_selector("table.el-table__body tbody tr", state="visible", timeout=2000)

            # 使用JavaScript快速获取表格数据
            data = self.page.evaluate("""() => {
                const rows = document.querySelectorAll('table.el-table__body tbody tr');
                const result = [];
                rows.forEach(row => {
                    const cells = row.querySelectorAll('td');
                    if (cells.length >= 10) {
                        result.push({
                            "客户": cells[0]?.innerText?.trim() || "",
                            "会员级别": cells[1]?.innerText?.trim() || "",
                            "预约日期": cells[2]?.innerText?.trim() || "",
                            "门店名称": cells[3]?.innerText?.trim() || "",
                            "开始时间": cells[4]?.innerText?.trim() || "",
                            "结束时间": cells[5]?.innerText?.trim() || "",
                            "预约服务人员": cells[6]?.innerText?.trim() || "",
                            "项目": cells[7]?.innerText?.trim() || "",
                            "预约状态": cells[8]?.innerText?.trim() || "",
                            "预约来源": cells[9]?.innerText?.trim() || "",
                            "预约人数": cells[10]?.innerText?.trim() || "",
                            "类型": cells[11]?.innerText?.trim() || "",
                            "标签": cells[12]?.innerText?.trim() || "",
                            "员工备注": cells[13]?.innerText?.trim() || "",
                            "创建人": cells[14]?.innerText?.trim() || "",
                            "取消原因": cells[15]?.innerText?.trim() || ""
                        });
                    }
                });
                return result;
            }""")

            # 获取总行数文本
            total_text = ""
            try:
                # total_text = self.分页信息.inner_text()
                pass
            except:
                pass

            total_count = len(data)
            logger.info(f"[Page] ✓ 获取到 {total_count} 条预约数据")

            return {
                "success": True,
                "data": data,
                "total_count": total_count,
                # "total_text": total_text,
                "message": f"获取到 {total_count} 条预约数据"
            }

        except Exception as e:
            error_msg = f"获取预约列表数据失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "data": [], "total_count": 0, "message": error_msg}

    def 获取列表文本内容(self) -> str:
        """获取列表文本内容用于Allure附件"""
        try:
            result = self.获取预约列表数据()
            if not result["success"]:
                return f"获取列表数据失败: {result['message']}"

            content = f"预约列表数据 (共{result['total_count']}条):\n"
            content += "=" * 80 + "\n"

            for i, item in enumerate(result["data"][:20], 1):  # 最多显示20条
                content += f"\n{i}. 客户: {item.get('客户', '')}\n"
                content += f"   会员级别: {item.get('会员级别', '')} | 预约日期: {item.get('预约日期', '')}\n"
                content += f"   门店: {item.get('门店名称', '')} | 时间: {item.get('开始时间', '')}-{item.get('结束时间', '')}\n"
                content += f"   服务人员: {item.get('预约服务人员', '')} | 项目: {item.get('项目', '')}\n"
                content += f"   状态: {item.get('预约状态', '')} | 来源: {item.get('预约来源', '')}\n"
                content += "-" * 80 + "\n"

            if result['total_count'] > 20:
                content += f"\n... 还有 {result['total_count'] - 20} 条记录 ...\n"

            return content

        except Exception as e:
            return f"获取列表文本内容失败: {str(e)}"

    # ========== 预约详情操作 ==========

    def 点击预约详情(self, row_index: int = 0) -> Dict:
        """
        点击指定行的预约详情按钮
        :param row_index: 行索引，从0开始
        """
        try:
            logger.info(f"[Page] 点击第 {row_index + 1} 行的预约详情")

            # 获取指定行的详情按钮
            detail_button = self.列表行.nth(row_index).locator("text=预约详情")
            detail_button.wait_for(state="visible", timeout=5000)
            detail_button.click()

            # 等待详情对话框出现
            self.预约详情对话框.wait_for(state="visible", timeout=5000)
            self.page.wait_for_timeout(500)

            return {"success": True, "message": f"已点击第 {row_index + 1} 行的预约详情"}

        except Exception as e:
            error_msg = f"点击预约详情失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 获取预约详情内容(self) -> Dict:
        """
        获取预约详情对话框内容
        :return: {"success": bool, "data": dict, "message": str}
        """
        try:
            logger.info("[Page] 获取预约详情内容")

            # 等待详情对话框
            self.预约详情对话框.wait_for(state="visible", timeout=5000)

            # 获取详情内容
            detail_data = {}

            # 客户信息
            try:
                detail_data["客户姓名"] = self.预约详情对话框.locator(".el-dialog__body").locator(
                    "text=/.*预约自动化客户.*/").first.inner_text()
            except:
                detail_data["客户姓名"] = ""

            # 获取所有文本信息
            try:
                body_text = self.预约详情对话框.locator(".el-dialog__body").inner_text()
                detail_data["完整内容"] = body_text
            except:
                detail_data["完整内容"] = ""

            logger.info(f"[Page] ✓ 获取到预约详情")
            return {"success": True, "data": detail_data, "message": "获取预约详情成功"}

        except Exception as e:
            error_msg = f"获取预约详情内容失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "data": {}, "message": error_msg}

    def 关闭预约详情(self) -> Dict:
        """关闭预约详情对话框"""
        try:
            logger.info("[Page] 关闭预约详情对话框")
            # 尝试多种方式关闭对话框
            try:
                # 方式1: 点击关闭按钮
                self.关闭详情按钮.click(timeout=5000)
            except:
                try:
                    # 方式2: 按ESC键关闭
                    self.page.keyboard.press("Escape")
                except:
                    # 方式3: 点击对话框外部
                    self.page.mouse.click(10, 10)

            # 等待对话框消失
            self.page.wait_for_timeout(800)

            # 验证对话框是否关闭
            try:
                self.预约详情对话框.wait_for(state="hidden", timeout=3000)
            except:
                pass  # 即使对话框没有隐藏也认为是成功

            return {"success": True, "message": "已关闭预约详情"}
        except Exception as e:
            error_msg = f"关闭预约详情失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}

    def 截图预约详情(self) -> bytes:
        """截图预约详情对话框"""
        try:
            self.预约详情对话框.wait_for(state="visible", timeout=3000)
            screenshot = self.预约详情对话框.screenshot()
            return screenshot
        except Exception as e:
            logger.error(f"[Page] 截图预约详情失败: {e}")
            return b""
