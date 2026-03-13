
from typing import Dict, Any, List

from pydantic import BaseModel

class CreateProductResult(BaseModel):
    """新增客户结果"""
    success: bool
    message: str
    product_name: str
    product_code: str


class EditProductResult(BaseModel):
    """编辑客户结果"""
    success: bool
    message: str
    old_name: str
    new_name: str
    new_code: str


class SearchProductResult(BaseModel):
    """查询客户结果"""
    success: bool
    message: str
    product_list: List[Dict[str, str]]
    product_count: int
    search_conditions: Dict[str, Any]

