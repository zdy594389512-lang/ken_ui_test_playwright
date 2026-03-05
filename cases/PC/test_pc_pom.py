import allure

from config import config
from driver.asserts import 断言


@allure.feature("SAAS_PC")
class TestDianLogin:

    @allure.step("success")
    def test_pc_login_success(self, playwright_pages):
        # 加载数据
        user = config.env_data.SAAS_PC_LOGIN.user
        pwd = config.env_data.SAAS_PC_LOGIN.pwd

        # 开始测试
        PcLoginPage = playwright_pages.PcLoginPage
        PcLoginPage.PcLogin(user, pwd)

        PcMainPage = playwright_pages.PcMainPage

    def test_dian_login_fail(self, playwright_pages):
        user = config.env_data.SAAS_PC_LOGIN.user
        pwd = config.env_data.SAAS_PC_LOGIN.pwd

        PcLoginPage= playwright_pages.PcLoginPage
        PcLoginPage.PcLogin(user, pwd)
        断言.元素包含文本(PcLoginPage.error,'密码错误')
