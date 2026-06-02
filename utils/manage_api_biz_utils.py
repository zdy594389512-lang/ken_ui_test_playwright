# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: manage_api_biz_utils.py
@time: 2026-03-12 11:08
"""
from copy import deepcopy
from pprint import pprint

import requests

from config import config


class ManageAPIBizUtils(object):
    def __init__(self):
        self.token = self._login_manage_api()

    def _login_manage_api(self):
        """
        管理端登录api
        :param user: 用户名
        :param pwd: 密码
        :return: 登录成功后的响应数据
        """
        login_manage_url = config.env_data.base.base_url + "/v2/web/rest/api/security/doLogin"
        user = config.env_data.管理端数据.user
        pwd = config.env_data.管理端数据.pwd_encrypt
        data = {
            "clientType": "manage",
            "password": pwd,
            "username": user,
            "loginType": 0,
            "deviceInfo": {
                "brand": "Chrome",
                "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
                "osType": "Win10",
                "osVer": "10.0",
                "uuid": "f543cff9-66a7-4fc7-8c43-ff6e6e739f3e",
                "deviceType": "browser"
            }
        }
        response = requests.post(url=login_manage_url, json=data)
        response.raise_for_status()
        resp = response.json()

        if resp.get('success') is True and resp.get('errMsg') == '请求成功':
            return resp.get('data').get('token')
        else:
            raise Exception(resp.get('errMsg'))

    def _find_custom_in_manager(self, key_word: str) -> dict:

        url = config.env_data.base.base_url + "/v2/web/customer/getCustomerList"

        data = {
            "pageIndex": 1,
            "pageSize": 10,
            "shopId": None,
            "status": None,
            "keywords": key_word,
            "level": None,
            "total": 1
        }

        response = requests.post(url, headers={"token": self.token}, json=data)
        response.raise_for_status()
        resp = response.json()
        if resp.get('success') is True and resp.get('errMsg') == '请求成功':
            if resp.get('data').get('content'):
                content = resp.get('data').get('content')
                if len(content) > 0 and content[0].get('phoneNumber') == key_word:
                    return {'success': True, 'customer_id': content[0].get('id')}
        else:
            return {'success': False, 'customer_id': None}

    def _delete_custom_in_manager_by_id(self, customer_id: str):
        url = config.env_data.base.base_url + f"/v2/web/customer/recycle?customerId={customer_id}"
        response = requests.get(url, headers={"token": self.token})
        response.raise_for_status()
        assert response.json().get('success') is True
        assert response.json().get('errMsg') == '请求成功'
        assert response.json().get('data') == 'success'
        print(response.json())

    def find_and_delete_custom_in_manager_by_phone(self, phone: str):
        res = self._find_custom_in_manager(phone)
        if res['success'] is True:
            self._delete_custom_in_manager_by_id(res['customer_id'])

    def query_consumption_agreements_in_manager(self) -> dict:
        # 查询原始的消费协议设定
        url = config.env_data.base.base_url + "/v2/web/agreements/query"
        data = {"typeCode":1,"page":1,"pageSize":10}

        response = requests.post(url, headers={"token": self.token}, json=data)
        response.raise_for_status()
        resp = response.json()

        if resp.get('success') is True and resp.get('errMsg') == '请求成功':
            if resp.get('data').get('content'):
                content = resp.get('data').get('content')
                if len(content) > 0 :
                    return {'success': True, 'raw_content': content}
        else:
            return {'success': False}

    def _set_one_agreement_to_disable_in_manager(self,payload:dict) -> dict:
        # 查询原始的消费协议设定
        url = config.env_data.base.base_url + "/v2/web/agreements/update"
        data = payload

        response = requests.put(url, headers={"token": self.token}, json=data)
        response.raise_for_status()
        resp = response.json()

        if resp.get('success') is True and resp.get('errMsg') == '请求成功':
            if resp.get('data'):
                data = resp.get('data')
                msg = data.get('agreementName') + " set_to -> " + str(data.get('isEnabled')) + "      at " + data.get('updatedTime')
                return {'success': True, 'msg': msg}
        else:
            return {'success': False}

    def set_agreements_to_disable_in_manager(self, agreement_contents: list):
        agreements = deepcopy(agreement_contents)
        for i in agreements:
            i.pop('createdTime')
            i['isEnabled'] = 0
            resp = self._set_one_agreement_to_disable_in_manager(i)
            if resp.get('success'):
                print(resp.get('msg'))

    def restore_agreements_to_disable_in_manager(self, agreement_contents: list):
        agreements = deepcopy(agreement_contents)
        for i in agreements:
            i.pop('createdTime')
            resp = self._set_one_agreement_to_disable_in_manager(i)
            if resp.get('success'):
                print(resp.get('msg'))

if __name__ == '__main__':
    utils = ManageAPIBizUtils()
    agreements_resp = utils.query_consumption_agreements_in_manager()

    if agreements_resp['success'] :
        utils.set_agreements_to_disable_in_manager(agreements_resp['raw_content'])
        print('*'*68)
        utils.restore_agreements_to_disable_in_manager(agreements_resp['raw_content'])
