from typing import Dict, Any, List

from pydantic import BaseModel
class SearchOrderResult(BaseModel):
    """查询订单结果"""
    success: bool
    message: str
    order_list: List[Dict[str, str]]
    order_count: int
    search_conditions: Dict[str, Any]