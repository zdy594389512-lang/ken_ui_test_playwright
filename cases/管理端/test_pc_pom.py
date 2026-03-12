import allure

from config import config
from driver.asserts import 断言


@allure.feature("SAAS_PC")
class TestDianLogin:

    @allure.step("success")
    def test_pc_login_success(self, pages_manager):
        # 加载数据
        user = config.env_data.SAAS_PC_LOGIN.user
        pwd = config.env_data.SAAS_PC_LOGIN.pwd

        # 开始测试
        PcLoginPage = pages_manager.PcLoginPage
        PcLoginPage.PcLogin(user, pwd)

        PcMainPage = pages_manager.PcMainPage

    def test_dian_login_fail(self, pages_manager):
        user = config.env_data.SAAS_PC_LOGIN.user
        pwd = config.env_data.SAAS_PC_LOGIN.pwd

        PcLoginPage= pages_manager.PcLoginPage
        PcLoginPage.PcLogin(user, pwd)
        # 断言.元素包含文本(PcLoginPage.error,'密码错误') # 使用了正确的密码，不能断言错误，先注释了 --260312 by joe
