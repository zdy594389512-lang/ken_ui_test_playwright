# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约管理_起始页.py
@time: 2026-05-06 14:56
"""
from typing import Dict

from config import logger
from driver.base_page import BasePage


class 人端_预约管理_起始页(BasePage):
    """人端预约管理起始页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        # 标题与tab
        self.预约管理起始页标题 = page.locator(".toolbar__title").filter(has_text="预约管理")
        self.时间表_tab = page.get_by_text("时间表")
        self.预约表_tab = page.get_by_text("预约表")
        self.房间表_tab = page.get_by_text("房间表")

        # 时间表区域
        self.时间表区域 = page.locator(".table_right")

        # 取消预约弹窗区域
        self.取消预约弹窗区域_内容 = page.get_by_text("取消成功",exact=True)
        self.取消预约弹窗区域_关闭按钮 = self.取消预约弹窗区域_内容.locator("..").get_by_text("关闭",exact=True)

    def 验证在预约管理起始页(self) -> bool:
        """验证当前在预约管理起始页"""
        self.等待页面稳定()
        try:
            self.预约管理起始页标题.wait_for(state="visible")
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

    def 选择已选项目的第一个预约单(self, product_name: str):
        """选择已选项目的第一个预约单"""
        try:
            appointment_item = self.时间表区域.get_by_text(product_name).nth(0).locator("..")
            appointment_item.wait_for(state="visible")

            # 预约单概览文字
            appointment_text = appointment_item.inner_text().strip()

            # 获取预约单的到店状态class 判断 预约状态
            appointment_status_class = appointment_item.get_attribute('class')
            status_map = {'jz-blue-bg': '已确认', 'jz-primary-bg': '已到店', 'jz-warning-bg': '已离店'}

            appointment_status = ""
            for k, v in status_map.items():
                if appointment_status_class is not None and k in appointment_status_class.split():
                    appointment_status = v
                    logger.info(f"选择的预约单状态: {v}")
                    break

            # 点击进入预约单详情页
            appointment_item.click()
            self.等待页面稳定()

            return {"message": f"已选择预约单: {appointment_text}，状态: {appointment_status}", "success": True}

        except Exception as e:
            return {"message": str(e), "success": False}

    def 点击关闭取消预约弹窗(self):
        """点击关闭取消预约弹窗"""
        self.取消预约弹窗区域_关闭按钮.click()
        self.等待页面稳定()

    def 切换到Tab(self, tab_name: str) -> Dict:
        """
        切换到指定的Tab
        :param tab_name: Tab名称（"时间表"、"预约表"、"房间表"）
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"[Page] 开始切换到 [{tab_name}] Tab")

            # 根据tab名称定位元素
            tab_element = None
            if tab_name == "时间表":
                tab_element = self.时间表_tab
            elif tab_name == "预约表":
                tab_element = self.预约表_tab
            elif tab_name == "房间表":
                tab_element = self.房间表_tab
            else:
                return {"success": False, "message": f"不支持的Tab名称: {tab_name}"}

            # 等待Tab可见并可点击
            tab_element.wait_for(state="visible", timeout=5000)

            # 点击Tab
            tab_element.click()
            logger.info(f"[Page] 已点击 [{tab_name}] Tab")

            # 等待页面加载完成
            self._等待Tab加载完成()

            # 验证Tab已激活
            is_active = self._验证Tab已激活(tab_name)
            if not is_active:
                logger.warning(f"[Page] Tab [{tab_name}] 可能未完全激活")

            logger.info(f"[Page] 成功切换到 [{tab_name}] Tab")
            return {"success": True, "message": f"成功切换到 {tab_name}"}

        except Exception as e:
            logger.error(f"[Page] 切换到 [{tab_name}] Tab 失败: {e}")
            return {"success": False, "message": f"切换Tab失败: {str(e)}"}

    def _等待Tab加载完成(self, timeout: int = 10000) -> bool:
        """
        等待Tab页面加载完成
        :param timeout: 超时时间（毫秒）
        :return: 是否加载完成
        """
        try:
            logger.info("[Page] 等待Tab页面加载完成")

            # 方法1：等待loading动画消失
            loading_selectors = [
                ".loading",
                ".el-loading-mask",
                "[class*='loading']",
                ".ons-loading"
            ]

            for selector in loading_selectors:
                try:
                    loading = self.page.locator(selector)
                    if loading.count() > 0 and loading.first.is_visible():
                        logger.info(f"[Page] 发现loading动画 ({selector})，等待消失...")
                        loading.first.wait_for(state="hidden", timeout=timeout // 2)
                        logger.info("[Page] Loading动画已消失")
                except Exception as e:
                    continue

            # 方法2：等待网络空闲
            try:
                self.page.wait_for_load_state("networkidle", timeout=timeout)
            except Exception as e:
                logger.debug(f"[Page] 网络空闲等待超时: {e}")

            # 方法3：额外等待确保渲染完成
            self.page.wait_for_timeout(800)

            # 方法4：验证关键元素可见
            try:
                self.预约管理起始页标题.wait_for(state="visible", timeout=3000)
            except Exception as e:
                logger.warning(f"[Page] 页面标题不可见: {e}")

            logger.info("[Page] Tab页面加载完成")
            return True

        except Exception as e:
            logger.warning(f"[Page] 等待Tab加载时出现异常: {e}")
            self.page.wait_for_timeout(2000)
            return False

    def _验证Tab已激活(self, tab_name: str) -> bool:
        """
        验证指定Tab是否已被激活（选中）
        :param tab_name: Tab名称
        :return: 是否激活
        """
        try:
            tab_element = None
            if tab_name == "时间表":
                tab_element = self.时间表_tab
            elif tab_name == "预约表":
                tab_element = self.预约表_tab
            elif tab_name == "房间表":
                tab_element = self.房间表_tab

            if not tab_element:
                return False

            # 检查class属性是否包含'checked'
            class_attr = tab_element.get_attribute("class") or ""
            if "checked" in class_attr.split():
                return True

            # 备选方案：检查是否有active类或其他激活标识
            active_indicators = ["active", "selected", "ons-tabbar__button--active"]
            for indicator in active_indicators:
                if indicator in class_attr.split():
                    return True

            return False

        except Exception as e:
            logger.warning(f"[Page] 验证Tab激活状态失败: {e}")
            return False

    def 获取当前激活的Tab(self) -> str:
        """
        获取当前激活的Tab名称
        :return: Tab名称（"时间表"、"预约表"、"房间表"或"未知"）
        """
        tabs_to_check = [
            ("时间表", self.时间表_tab),
            ("预约表", self.预约表_tab),
            ("房间表", self.房间表_tab)
        ]

        for tab_name, tab_element in tabs_to_check:
            if self._验证Tab已激活(tab_name):
                return tab_name

        return "未知"

    def 获取Tab内容摘要(self, tab_name: str) -> Dict:
        """
        获取指定Tab的内容摘要（用于Allure附件）
        :param tab_name: Tab名称
        :return: {"success": bool, "content": str, "message": str}
        """
        try:
            logger.info(f"[Page] 获取 [{tab_name}] Tab 内容摘要")

            content_parts = []

            # 1. 获取当前激活状态
            current_tab = self.获取当前激活的Tab()
            content_parts.append(f"当前激活Tab: {current_tab}")

            # 2. 根据不同Tab获取特定内容
            if tab_name == "时间表":
                time_table_content = self._获取时间表内容()
                content_parts.append(time_table_content)

            elif tab_name == "预约表":
                appointment_list_content = self._获取预约表内容()
                content_parts.append(appointment_list_content)

            elif tab_name == "房间表":
                room_table_content = self._获取房间表内容()
                content_parts.append(room_table_content)

            full_content = "\n".join(content_parts)

            logger.info(f"[Page] 成功获取 [{tab_name}] Tab 内容，长度: {len(full_content)} 字符")
            return {
                "success": True,
                "content": full_content,
                "message": f"成功获取 {tab_name} 内容"
            }

        except Exception as e:
            error_msg = f"获取 {tab_name} 内容失败: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "content": "", "message": error_msg}

    def _获取时间表内容(self) -> str:
        """获取时间表Tab的内容"""
        parts = []

        try:
            # 查找日期选择器
            date_selector = self.page.locator(".date-selector, [class*='date']:visible")
            if date_selector.count() > 0:
                date_text = date_selector.first.inner_text().strip()[:200]
                parts.append(f"日期选择器:\n{date_text}")

            # 查找服务人员列表
            staff_headers = self.page.locator(".staff-header, [class*='staff']:visible")
            if staff_headers.count() > 0:
                staff_names = []
                for i in range(min(staff_headers.count(), 10)):
                    try:
                        name = staff_headers.nth(i).inner_text().strip()
                        if name:
                            staff_names.append(name)
                    except:
                        pass
                if staff_names:
                    parts.append(f"服务人员({len(staff_names)}人): {', '.join(staff_names)}")

            # 查找预约卡片
            appointment_cards = self.page.locator(".appointment-card, [class*='jz-'][class*='bg']:visible")
            card_count = appointment_cards.count()
            parts.append(f"预约卡片数量: {card_count}")

            # 统计不同状态的卡片
            status_counts = {}
            if card_count > 0 and card_count <= 50:
                for i in range(card_count):
                    try:
                        card_class = appointment_cards.nth(i).get_attribute("class") or ""
                        if "jz-blue-bg" in card_class:
                            status_counts["已确认"] = status_counts.get("已确认", 0) + 1
                        elif "jz-primary-bg" in card_class:
                            status_counts["已到店"] = status_counts.get("已到店", 0) + 1
                        elif "jz-warning-bg" in card_class:
                            status_counts["已离店"] = status_counts.get("已离店", 0) + 1
                    except:
                        pass

                if status_counts:
                    status_summary = ", ".join([f"{k}:{v}" for k, v in status_counts.items()])
                    parts.append(f"状态统计: {status_summary}")

        except Exception as e:
            parts.append(f"获取时间表内容异常: {str(e)}")

        return "\n".join(parts) if parts else "时间表内容为空或无法读取"

    def _获取预约表内容(self) -> str:
        """获取预约表Tab的内容"""
        parts = []

        try:
            # 查找筛选器（全部预约、我的预约等）
            filter_tabs = self.page.locator(".filter-tabs, [class*='filter']:visible")
            if filter_tabs.count() > 0:
                filter_text = filter_tabs.first.inner_text().strip()[:200]
                parts.append(f"筛选选项:\n{filter_text}")

            # 查找预约列表项
            list_items = self.page.locator(".appointment-item, .list-item, ons-list-item:visible")
            item_count = list_items.count()

            if item_count > 0:
                parts.append(f"预约列表数量: {item_count}")

                # 获取前3个预约的简要信息
                preview_items = []
                for i in range(min(item_count, 3)):
                    try:
                        item_text = list_items.nth(i).inner_text().strip()[:150]
                        preview_items.append(f"  [{i + 1}] {item_text}")
                    except:
                        pass

                if preview_items:
                    parts.append("预约预览:")
                    parts.extend(preview_items)

                if item_count > 3:
                    parts.append(f"  ... 还有 {item_count - 3} 条记录")
            else:
                parts.append("预约列表为空")

        except Exception as e:
            parts.append(f"获取预约表内容异常: {str(e)}")

        return "\n".join(parts) if parts else "预约表内容为空或无法读取"

    def _获取房间表内容(self) -> str:
        """获取房间表Tab的内容"""
        parts = []

        try:
            # 查找房间列表
            room_headers = self.page.locator(".room-header, [class*='room']:visible")
            if room_headers.count() > 0:
                room_names = []
                for i in range(min(room_headers.count(), 10)):
                    try:
                        name = room_headers.nth(i).inner_text().strip()
                        if name:
                            room_names.append(name)
                    except:
                        pass
                if room_names:
                    parts.append(f"房间列表({len(room_names)}个): {', '.join(room_names)}")

            # 查找时间轴
            time_slots = self.page.locator(".time-slot, [class*='time']:visible")
            slot_count = time_slots.count()
            if slot_count > 0:
                parts.append(f"时间段数量: {slot_count}")

            # 查找预约块
            booking_blocks = self.page.locator(".booking-block, [class*='booking']:visible")
            block_count = booking_blocks.count()
            parts.append(f"预约块数量: {block_count}")

        except Exception as e:
            parts.append(f"获取房间表内容异常: {str(e)}")

        return "\n".join(parts) if parts else "房间表内容为空或无法读取"

    def 验证Tab内容正常展示(self, tab_name: str) -> Dict:
        """
        验证指定Tab的内容是否正常展示（业务断言）
        :param tab_name: Tab名称
        :return: {"success": bool, "message": str}
        """
        try:
            logger.info(f"[Page] 验证 [{tab_name}] Tab 内容正常展示")

            # 基础验证：页面标题存在且可见
            try:
                self.预约管理起始页标题.wait_for(state="visible", timeout=3000)
            except Exception as e:
                return {"success": False, "message": f"页面标题不可见: {str(e)}"}

            # 验证Tab已激活
            if not self._验证Tab已激活(tab_name):
                return {"success": False, "message": f"Tab [{tab_name}] 未被激活"}

            # 根据不同Tab进行特定验证
            validation_passed = True
            validation_messages = []

            if tab_name == "时间表":
                # 验证时间表：应该有日期选择器或服务人员列表或时间轴
                has_date_selector = self.page.locator("[class*='date']:visible").count() > 0
                has_staff = self.page.locator("[class*='staff']:visible, [class*='employee']:visible").count() > 0
                has_time_axis = self.page.locator("[class*='time']:visible").count() > 0

                # 备选：查找包含日期文字的元素（如"周四"、"周五"、"今天"等）
                has_date_text = False
                try:
                    date_indicators = ["今天", "周四", "周五", "周六", "周日", "周一", "周二", "周三"]
                    for indicator in date_indicators:
                        date_element = self.page.get_by_text(indicator, exact=False)
                        if date_element.count() > 0 and date_element.first.is_visible():
                            has_date_text = True
                            break
                except:
                    pass

                # 备选：查找包含服务人员姓名的元素（通常在时间表中显示）
                has_staff_name = False
                try:
                    staff_name = self.page.locator(".table_right:visible")
                    if staff_name.count() > 0:
                        has_staff_name = True
                except:
                    pass

                if not (has_date_selector or has_staff or has_time_axis or has_date_text or has_staff_name):
                    validation_passed = False
                    validation_messages.append("时间表缺少关键元素（日期/服务人员/时间轴）")
                else:
                    elements_found = []
                    if has_date_selector:
                        elements_found.append("日期选择器")
                    if has_staff:
                        elements_found.append("服务人员列表")
                    if has_time_axis:
                        elements_found.append("时间轴")
                    if has_date_text:
                        elements_found.append("日期文字")
                    if has_staff_name:
                        elements_found.append("右侧表格区域")
                    validation_messages.append(f"✓ 包含: {', '.join(elements_found)}")

            elif tab_name == "预约表":
                # 验证预约表：应该有列表或空状态提示
                # 方法1：查找ons-list-item或通用列表项
                has_list = self.page.locator("ons-list-item:visible").count() > 0

                # 方法2：查找包含"全部预约"、"我的预约"等文字的元素
                has_filter_text = False
                try:
                    filter_text = self.page.get_by_text("全部预约", exact=False)
                    if filter_text.count() > 0 and filter_text.first.is_visible():
                        has_filter_text = True
                except:
                    pass

                # 方法3：查找包含预约相关信息的卡片/行
                has_appointment_info = False
                try:
                    # 查找包含"预约时间"、"预约项目"等关键字的元素
                    appointment_info = self.page.get_by_text("预约时间", exact=False)
                    if appointment_info.count() > 0 and appointment_info.first.is_visible():
                        has_appointment_info = True
                except:
                    pass

                # 方法4：查找任何可见的内容区域（排除空白）
                has_content = self.page.locator(
                    "ons-list:visible, [class*='list']:visible, [class*='content']:visible").count() > 0

                if not (has_list or has_filter_text or has_appointment_info or has_content):
                    validation_passed = False
                    validation_messages.append("预约表缺少关键内容")
                else:
                    elements_found = []
                    if has_list:
                        elements_found.append(f"列表项(ons-list-item)")
                    if has_filter_text:
                        elements_found.append("筛选文字(全部预约)")
                    if has_appointment_info:
                        elements_found.append("预约信息")
                    if has_content:
                        elements_found.append("内容区域")
                    validation_messages.append(f"✓ 包含: {', '.join(elements_found)}")

            elif tab_name == "房间表":
                # 验证房间表：应该有房间列表或时间轴
                has_rooms = self.page.locator("[class*='room']:visible").count() > 0
                has_time_grid = self.page.locator("[class*='grid']:visible, [class*='table']:visible").count() > 0

                # 备选：查找包含"未分配房间"、"单人房"、"双人房"等文字的元素
                has_room_text = False
                try:
                    room_indicators = ["未分配房间", "单人房", "双人房", "v1", "v2"]
                    for indicator in room_indicators:
                        room_element = self.page.get_by_text(indicator, exact=False)
                        if room_element.count() > 0 and room_element.first.is_visible():
                            has_room_text = True
                            break
                except:
                    pass

                # 备选：查找时间轴（09:00、09:30等）
                has_time_slot_text = False
                try:
                    time_slots = ["09:00", "09:30", "10:00"]
                    for slot in time_slots:
                        time_element = self.page.get_by_text(slot, exact=True)
                        if time_element.count() > 0 and time_element.first.is_visible():
                            has_time_slot_text = True
                            break
                except:
                    pass

                if not (has_rooms or has_time_grid or has_room_text or has_time_slot_text):
                    validation_passed = False
                    validation_messages.append("房间表缺少关键元素（房间列表/时间网格）")
                else:
                    elements_found = []
                    if has_rooms:
                        elements_found.append("房间列表")
                    if has_time_grid:
                        elements_found.append("时间网格")
                    if has_room_text:
                        elements_found.append("房间文字")
                    if has_time_slot_text:
                        elements_found.append("时间段文字")
                    validation_messages.append(f"✓ 包含: {', '.join(elements_found)}")

            message = f"Tab [{tab_name}] 验证{'通过' if validation_passed else '失败'}: {'; '.join(validation_messages)}"

            if validation_passed:
                logger.info(f"[Page] ✓ {message}")
            else:
                logger.warning(f"[Page] ✗ {message}")

            return {"success": validation_passed, "message": message}

        except Exception as e:
            error_msg = f"验证 [{tab_name}] Tab内容异常: {str(e)}"
            logger.error(f"[Page] {error_msg}")
            return {"success": False, "message": error_msg}
