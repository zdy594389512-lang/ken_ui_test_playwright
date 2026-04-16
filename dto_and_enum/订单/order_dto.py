from typing import Dict, List

from pydantic import BaseModel


class SearchOrderResult(BaseModel):
    """查询订单结果"""
    success: bool
    message: str
    order_list: List[Dict[str, str]]
    order_count: int
    search_conditions: str


class OrderInfo(BaseModel):
    """订单信息"""
    order_id: str = ""  # 订单编号
    order_date: str = ""  # 订单日期
    order_type: str = ""  # 订单类型
    order_create_time: str = ""  # 创建时间
    order_create_auth: str = ""  # 创建人
    order_belong_shop: str = ""  # 所属业务门店

    # 打印信息
    def __str__(self):
        return f"订单编号：{self.order_id}，订单日期：{self.order_date}，订单类型：{self.order_type}，创建时间：{self.order_create_time}，创建人：{self.order_create_auth}，所属业务门店：{self.order_belong_shop}"
