# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: wework_msg_robot.py
@time: 2026-01-20 11:53
"""
import requests


class WeworkMsgRobot:

    def __init__(self, webhook_key=None):
        if webhook_key:
            self.web_hook_url = f"https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key={webhook_key}"
        else:
            # 默认webhook
            self.web_hook_url = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=ffbd3259-d459-46dc-9bf8-ab6b3f097200"

    def set_test_report_data(self, report_title, begin_time, runtime, test_result_dict, report_link=None):

        test_status = test_result_dict.get('TEST_RESULT', '未知')
        status_color = "warning" if "失败" in test_status or "错误" in test_status else "info"

        markdown_content = f"### {report_title}\n"
        markdown_content += f">开始时间: <font color=\"comment\">{begin_time}</font>\t"
        markdown_content += f"耗时: <font color=\"comment\">{runtime}s</font>\n"
        markdown_content += f">测试结果: <font color=\"{status_color}\">{test_status}</font>\n"

        markdown_content += "> **--------------------运行详情--------------------**\n"
        markdown_content += f"**测试用例总数: **<font color=\"comment\">{test_result_dict['TEST_TOTAL']}</font>\n"
        markdown_content += f"**通过: **<font color=\"info\">{test_result_dict['TEST_PASSED']}</font>\t"
        markdown_content += f"**失败: **<font color=\"warning\">{test_result_dict['TEST_FAILED']}</font>\t"
        markdown_content += f"**错误: **<font color=\"warning\">{test_result_dict['TEST_ERROR']}</font>\t"
        markdown_content += f"**跳过: **<font color=\"comment\">{test_result_dict['TEST_SKIPPED']}</font>\n"

        if report_link:
            markdown_content += f"\n[查看详情报告]({report_link})"

        self.data = {
            "msgtype": "markdown",
            "markdown": {
                "content": markdown_content
            }
        }

    def send(self):
        try:
            response = requests.post(self.web_hook_url, json=self.data)
            response.raise_for_status()
            result = response.json()

            if result.get('errcode') == 0:
                print("消息发送成功")
            else:
                print(f"消息发送失败: {result.get('errmsg')}")

        except Exception as e:
            print(f"请求发送失败: {e}")
            return False


def read_test_status_from_file(file_path):
    test_result = {}
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            key, value = line.strip().split('=')
            if key == 'TEST_DURATION':
                test_result[key] = float(value)
            elif key == 'TEST_RESULT':
                test_result[key] = value
            elif key.isdigit():
                test_result[key] = int(value)
            else:
                test_result[key] = int(value)

    return test_result
