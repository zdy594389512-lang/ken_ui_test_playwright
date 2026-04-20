# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: emp_appointmentF_fow.py
@time: 2026-04-17 10:06
"""
from typing import Dict

from page_objects.人端.预约模块.人端_预约_起始页 import 人端_预约_起始页


class EmpAppointmentFlow:
    def __init__(self, page):
        self.page = page
        self.appointment_init_page = 人端_预约_起始页(page)

    def 验证在人端_预约_起始页(self) -> Dict:
        """验证当前在人端_预约_起始页"""
        if self.appointment_init_page.验证在人端_预约_起始页()['success']:
            return {'success': True, 'message': "进入了预约_起始页"}
        else:
            return {'success': False, 'message': "未进入预约_起始页"}
