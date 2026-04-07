import allure
import pytest
from config import case_data_dir
import pandas as pd

@allure.feature("店端 - 查单模块")
@allure.story("订单查询")
class TestShopQueryOrderSearch:

    @pytest.fixture(autouse=True)
    def setup_flow(self, order_flow_fixture):
        self.flow = order_flow_fixture

    @allure.title("关键字查询 - {keyword}")
    @pytest.mark.parametrize("keyword", [
        pytest.param("莎莎11111111188", id="客户查询"),
        # pytest.param("139", id="手机号查询"),
    ])
    def test_search_by_keyword_test(self, keyword):
        excel = case_data_dir / '赋能版-店端-测试数据.xlsx'
        users = pd.read_excel(excel, sheet_name="登录账号")
        for user in users.iloc:
            print(user)
            user_name = user.get("账号")
            user_pwd = user.get("密码")
            print(user_name)
            print(user_pwd)

    def test_search_by_keyword(self):
        excel = case_data_dir / '赋能版-店端-测试数据.xlsx'
        search_conditions = pd.read_excel(excel, sheet_name="订单查询")
        for search_condition in search_conditions.iloc:
            print(search_condition)
            keyword = search_condition.get("搜索条件")
            日期筛选 = search_condition.get("日期筛选")
            开始日期 = search_condition.get("开始日期")
            搜索类型 = search_condition.get("搜索类型")
            keyword = str(keyword).strip()

            search_result = self.flow.search_order(search_condition)

            # 断言: 查询流程执行成功
            assert search_result.success, f"查询成功: {search_result.message}"

            # 业务断言：应该能查到数据
            assert search_result.order_count > 0, f"关键字 '{keyword}' 查询结果为空，期望至少有一条记录, 实际结果数: {search_result.order_count}"

            # 业务断言：结果应该匹配查询条件
            for order in search_result.order_list:
                found_match = False
                if (keyword in order.get("客户") or
                        keyword in order.get("手机号")):
                    found_match = True
                assert found_match, f"查询结果中未找到包含关键字 '{keyword}' 的订单, 实际结果: {order}"

            allure.attach(
                f"查询关键字: {keyword}\n结果数量: {search_result.order_count}",
                "查询结果",
                allure.attachment_type.TEXT
            )
            # with allure.step(f"使用关键字 '{keyword}' 查询"):



