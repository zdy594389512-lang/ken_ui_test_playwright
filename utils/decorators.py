# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: decorators.py
@time: 2026-01-12 09:59
"""


def no_locator(func):
    """标记该方法不需要 Locator 参数"""
    func._no_locator = True
    return func
