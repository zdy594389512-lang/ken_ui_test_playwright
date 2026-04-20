# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: 人端_预约_服务人员选择页.py
@time: 2026-04-17 12:14
"""


from typing import Dict

from config import logger
from driver.base_page import BasePage


class 人端_预约_服务人员选择页(BasePage):
    """人端_预约_服务人员选择页"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        # 页面标题
        self.预约_服务人员选择页_标题 = page.get_by_text("选择服务人员", exact=True)

    def 验证在人端_预约_服务人员选择页(self) -> Dict:
        """验证当前在人端_预约_服务人员选择页"""
        try:
            self.预约_服务人员选择页_标题.wait_for(state="visible")

            服务人员选择页_标题 = self.预约_服务人员选择页_标题.inner_text()
            exp_title = '选择服务人员'
            assert 服务人员选择页_标题 == exp_title, f"页面的标题不是:【{exp_title}】，而是【{服务人员选择页_标题}】"
            logger.info("成功进入了:人端_预约_服务人员选择页")
            return {'success': True, 'message': "进入了预约_服务人员选择页"}
        except Exception as e:
            return {'success': False, 'message': e}
