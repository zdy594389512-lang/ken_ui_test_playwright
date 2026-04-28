# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约_项目选择页.py
@time: 2026-04-17 14:05
"""
import re
from typing import Dict, List

from config import logger
from driver.base_page import BasePage


class 人端_预约_项目选择页(BasePage):
    """人端_预约_项目选择页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 页面标题和Tab
        self.项目选择页_标题 = page.get_by_text("选择项目", exact=True)
        self.项目列表_tab = page.get_by_text("项目列表", exact=True)
        self.已购项目_tab = page.get_by_text("已购项目", exact=True)

        # 搜索框
        self.搜索框 = page.get_by_placeholder("产品名称")

        # 项目列表
        self.项目列表 = page.locator("div.jz-card.jz-line-height-normal")

        # 底部区域
        self.已选数量 = page.locator("text=已选").locator("..").locator("span").nth(1)
        # 使用更精确的定位方式，选择当前页面内的 ons-button 类型的确定按钮
        self.确定按钮 = page.locator("#select-apt-product ons-button").filter(has_text="确定")

    def 验证在人端_预约_项目选择页(self) -> Dict:
        """验证当前在人端_预约_项目选择页"""
        try:
            self.项目选择页_标题.wait_for(state="visible")
            self.项目列表_tab.wait_for(state="visible")
            logger.info("成功进入了:人端_预约_项目选择页")
            return {'success': True, 'message': "进入了项目选择页"}
        except Exception as e:
            return {'success': False, 'message': str(e)}

    def 搜索项目(self, 项目名称: str):
        """搜索项目"""
        self.搜索框.fill(项目名称)
        self.page.wait_for_timeout(500)
        self.等待页面稳定()

    def 获取项目列表数量(self) -> int:
        """获取项目列表数量"""
        return self.项目列表.count()

    def 选择项目(self, 项目名称: str) -> bool:
        """选择指定项目
        :param 项目名称: 项目名称
        :return: 是否选择成功
        """
        try:
            # 查找项目文本元素
            项目文本 = self.page.get_by_text(项目名称)
            count = 项目文本.count()
            if count == 0:
                logger.warning(f"未找到项目: {项目名称}")
                return False
            
            # 尝试点击项目元素（使用 JavaScript）
            logger.info(f"尝试使用 JavaScript 选择项目: {项目名称}")
            result = self.page.evaluate(f"""
                (name) => {{
                    // 查找包含项目名称的元素
                    const elements = document.querySelectorAll('*');
                    for (let el of elements) {{
                        if (el.textContent && el.textContent.includes(name) && el.children.length === 0) {{
                            // 找到文本节点，向上找到可点击的父元素
                            let parent = el.parentElement;
                            while (parent) {{
                                // 查找父元素中的选择图标或复选框
                                const icon = parent.querySelector('.mz-icon, .checkbox, input[type="checkbox"]');
                                if (icon) {{
                                    icon.click();
                                    return true;
                                }}
                                // 如果父元素本身可点击
                                if (parent.onclick || parent.getAttribute('ng-click')) {{
                                    parent.click();
                                    return true;
                                }}
                                parent = parent.parentElement;
                            }}
                            break;
                        }}
                    }}
                    return false;
                }}
            """, 项目名称)
            
            if result:
                self.page.wait_for_timeout(500)
                logger.info(f"成功选择项目: {项目名称}")
                return True
            else:
                logger.warning(f"JavaScript 选择项目失败: {项目名称}")
                return False
                
        except Exception as e:
            logger.error(f"选择项目失败: {e}")
            return False

    def 获取已选项目数量(self) -> int:
        """获取已选项目数量"""
        try:
            已选文本 = self.已选数量.inner_text()
            import re
            match = re.search(r'\((\d+)\)', 已选文本)
            if match:
                return int(match.group(1))
            return 0
        except:
            return 0

    def 点击确定(self):
        """点击确定按钮"""
        try:
            # 先检查是否有弹窗遮罩，如果有则处理
            alert_dialog = self.page.locator("ons-alert-dialog")
            if alert_dialog.count() > 0 and alert_dialog.is_visible():
                logger.info("检测到弹窗，尝试关闭")
                # 点击弹窗的确定按钮或关闭按钮
                try:
                    self.page.locator("ons-alert-dialog button").filter(has_text=re.compile(r"确定|OK|是")).click()
                    self.page.wait_for_timeout(500)
                except:
                    pass
            
            # 尝试点击确定按钮
            self.确定按钮.click()
            self.等待页面稳定()
        except Exception as e:
            logger.warning(f"常规点击确定失败: {e}，尝试使用 JavaScript")
            # 使用 JavaScript 点击
            self.page.evaluate("""
                () => {
                    const btn = document.querySelector('#select-apt-product ons-button');
                    if (btn) {
                        btn.click();
                        return true;
                    }
                    return false;
                }
            """)
            self.page.wait_for_timeout(500)

    def 点击返回(self):
        """点击返回按钮"""
        self.page.locator("img[alt='ios-back-button-icon']").click()
        self.等待页面稳定()
