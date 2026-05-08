# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: emp_appointment_fow.py
@time: 2026-04-17 10:06
"""
from typing import Dict

from config import logger
from driver.page_components.人端页面组件.emp_common_components import EmpCommonComponents
from page_objects.人端.客户模块.人端_客户宝页 import 人端客户宝页
from page_objects.人端.客户模块.人端_客户详情页 import 人端客户详情页
from page_objects.人端.预约模块.人端_预约_成功页 import 人端_预约_成功页
from page_objects.人端.预约模块.人端_预约_日期选择页 import 人端_预约_日期选择页
from page_objects.人端.预约模块.人端_预约_服务人员选择页 import 人端_预约_服务人员选择页
from page_objects.人端.预约模块.人端_预约_起始页 import 人端_预约_起始页
from page_objects.人端.预约模块.人端_预约_项目选择页 import 人端_预约_项目选择页


class EmpAppointmentFlow:
    def __init__(self, page):
        self.page = page
        self.appointment_init_page = 人端_预约_起始页(page)
        self.appointment_employee_select_page = 人端_预约_服务人员选择页(page)
        self.appointment_date_select_page = 人端_预约_日期选择页(page)
        self.appointment_product_select_page = 人端_预约_项目选择页(page)
        self.appointment_success_page = 人端_预约_成功页(page)
        self.emp_common_components = EmpCommonComponents(page)
        self.customer_bao_page = 人端客户宝页(page)

    def 验证在人端_预约_起始页(self) -> Dict:
        """验证当前在人端_预约_起始页"""
        if self.appointment_init_page.验证在人端_预约_起始页()['success']:
            return {'success': True, 'message': "进入了预约_起始页"}
        else:
            return {'success': False, 'message': "未进入预约_起始页"}

    def select_appointment_date(self, year: str, month: str, day: str) -> Dict:
        """选择预约日期
        :param year: 年，如 '2026'
        :param month: 月，如 '04'
        :param day: 日，如 '17'
        :return: {"success": bool, "message": str}
        """

        def is_date_in_next_59_days(year: str, month: str, day: str) -> bool:
            from datetime import datetime, timedelta
            try:
                # 将字符串转为整数并构建 date 对象（使用 datetime 便于比较）
                input_date = datetime(int(year), int(month), int(day)).date()
            except (ValueError, TypeError):
                # 无效日期（如 2026-02-30）或非数字输入
                return False

            today = datetime.now().date()
            end_date = today + timedelta(days=60)

            return today <= input_date < end_date

        try:

            if not is_date_in_next_59_days(year, month, day):
                # 传入的日期不是未来的60内，不可预约
                return {"success": False, "message": f"只能预约未来60天的时间，现在待选的日期为: {year}-{month}-{day}"}

            # 进入日期选择
            self.appointment_init_page.进入_日期选择()

            # 等待弹窗出现
            self.page.wait_for_timeout(500)

            # 通过 nth index 获取年、月、日的 listbox
            try:
                res_data_select = self.emp_common_components.人端预约日期选择器(year, month, day)
                if not res_data_select['success']:
                    raise Exception(res_data_select['message'])


                # 点击确定
                self.page.get_by_role("button", name="确定").click()
                self.page.wait_for_timeout(500)

                logger.info(f"成功选择日期: {year}-{month}-{day}")
                return {"success": True, "message": f"成功选择日期: {year}-{month}-{day}"}
            except Exception as inner_e:
                logger.warning(f"选择日期过程中出现问题: {inner_e}，尝试点击取消")
                # 如果出错，点击取消关闭弹窗
                try:
                    self.page.get_by_role("button", name="取消").click()
                    self.page.wait_for_timeout(300)
                except:
                    pass
                return {"success": False, "message": f"选择日期失败: {str(inner_e)}"}

        except Exception as e:
            return {"success": False, "message": f"选择日期异常: {str(e)}"}

    def select_service_employee(self, employee_name: str = None, duration: str = "1.0小时") -> Dict:
        """选择服务人员
        :param employee_name: 服务人员姓名，不指定则选择第一个可用人员
        :param duration: 服务时长，默认1.0小时
        :return: {"success": bool, "message": str}
        """
        try:
            # 进入服务人员选择页
            self.appointment_init_page.进入_服务人员选择()

            # 验证页面
            result = self.appointment_employee_select_page.验证在人端_预约_服务人员选择页()
            if not result["success"]:
                return {"success": False, "message": f"未进入服务人员选择页: {result['message']}"}

            # 选择服务时长
            self.appointment_employee_select_page.选择服务时长(duration)

            # 选择服务人员
            if employee_name:
                select_special_result = self.appointment_employee_select_page.选择指定的服务人员(employee_name)
                if not select_special_result:
                    logger.info(f"选择指定服务人员【{employee_name}】失败，尝试选择第一个可选的服务人员")
                    select_no_1_result = self.appointment_employee_select_page.选择第一个可用服务人员()
                    if not select_no_1_result:
                        return {"success": False, "message": f"选择服务人员[{employee_name}]失败"}


            # 点击确定返回
            self.appointment_employee_select_page.点击确定()

            return {"success": True, "message": "选择服务人员成功"}
        except Exception as e:
            return {"success": False, "message": f"选择服务人员异常: {str(e)}"}

    def select_appointment_product(self, product_name: str) -> Dict:
        """选择预约项目
        :param product_name: 项目名称
        :return: {"success": bool, "message": str, "selected_count": int}
        """
        try:
            # 进入项目选择页
            self.appointment_init_page.进入_项目选择()

            # 验证页面
            result = self.appointment_product_select_page.验证在人端_预约_项目选择页()
            if not result["success"]:
                return {"success": False, "message": f"未进入项目选择页: {result['message']}"}

            # 搜索并选择项目
            self.appointment_product_select_page.搜索项目(product_name)
            select_result = self.appointment_product_select_page.选择项目(product_name)

            if not select_result:
                return {"success": False, "message": f"选择项目[{product_name}]失败"}

            # 获取已选数量
            selected_count = self.appointment_product_select_page.获取已选项目数量()

            # 点击确定返回
            self.appointment_product_select_page.点击确定()

            return {
                "success": True,
                "message": f"成功选择项目[{product_name}]",
                "selected_count": selected_count
            }
        except Exception as e:
            return {"success": False, "message": f"选择项目异常: {str(e)}"}

    def set_appointment_people_count(self, count: int) -> Dict:
        """设置预约人数
        :param count: 人数
        :return: {"success": bool, "message": str}
        """
        try:
            self.appointment_init_page.设置预约人数(count)
            return {"success": True, "message": f"设置预约人数为: {count}"}
        except Exception as e:
            return {"success": False, "message": f"设置预约人数失败: {str(e)}"}

    def submit_appointment(self) -> Dict:
        """提交预约
        :return: {"success": bool, "message": str}
        """
        try:
            # 等待页面稳定
            self.page.wait_for_timeout(200)

            # 点击确认预约
            self.appointment_init_page.点击确认预约()

            # 等待页面跳转
            self.page.wait_for_timeout(200)

            # 验证预约成功
            success_result = self.appointment_success_page.验证预约成功()

            # 验证客户宝是否跳转
            is_in_customer_bao = self.customer_bao_page.验证在客户宝页()

            if success_result["success"] and is_in_customer_bao:
                return {"success": True, "message": "预约成功"}
            else:
                return {"success": False, "message": f"预约失败: {success_result['message']}"}
        except Exception as e:
            return {"success": False, "message": f"提交预约异常: {str(e)}"}

    def create_appointment(self, appointment_data: dict) -> Dict:
        """完整的创建预约流程
        :param appointment_data: 预约数据字典
            {
                "客户姓名": "xxx",
                "预约日期": {"年": "2026", "月": "04", "日": "17"},
                "服务人员": "xxx",
                "服务时长": "1.0小时",
                "预约人数": 1,
                "预约项目": "xxx"
            }
        :return: {"success": bool, "message": str}
        """
        try:
            # 1. 选择预约日期
            if "预约日期" in appointment_data:
                date_data = appointment_data["预约日期"]
                result = self.select_appointment_date(
                    date_data.get("年", "2026"),
                    date_data.get("月", "04"),
                    date_data.get("日", "17")
                )
                if not result["success"]:
                    return result

            # 2. 选择服务人员
            if "服务人员" in appointment_data or "服务时长" in appointment_data:
                result = self.select_service_employee(
                    appointment_data.get("服务人员"),
                    appointment_data.get("服务时长", "1.0小时")
                )
                if not result["success"]:
                    return result

            # 3. 设置预约人数
            if "预约人数" in appointment_data:
                result = self.set_appointment_people_count(appointment_data["预约人数"])
                if not result["success"]:
                    return result

            # 4. 选择预约项目
            if "预约项目" in appointment_data:
                result = self.select_appointment_product(appointment_data["预约项目"])
                if not result["success"]:
                    return result

            # 5. 提交预约
            result = self.submit_appointment()
            return result

        except Exception as e:
            return {"success": False, "message": f"创建预约流程异常: {str(e)}"}
