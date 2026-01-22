# !/usr/bin/env python 
# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm 
@file: config_dto.py
@time: 2026-01-12 09:55
"""

from typing import Dict

from pydantic import BaseModel, Field


class BizLine(BaseModel):
    login_url: str
    user: str = Field(default="")
    pwd: str = Field(default="")


class EnvConfig(BaseModel):
    '''
    环境yaml映射
    '''
    biz: Dict[str, BizLine]
    time_out: int = Field(default=15000)
