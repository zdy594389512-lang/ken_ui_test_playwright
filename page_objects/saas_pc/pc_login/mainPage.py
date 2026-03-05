import time

from driver.asserts import 断言
from driver.base_page import BasePage


class pc_main_page(BasePage):

    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.营业概况文字 = page.get_by_role("main")
        self.总览菜单 = page.get_by_text("总览")

        # self.page.locator('//*[@id="v-menu"]/div/div[1]/div/ul/li[2]/div').click()
        self.page.locator('//*[@id="v-menu"]//div[@class="mz-menu-title-box" and span[contains(text(), "客户")]]').click()
        self.page.locator('//*[@id="tab-客户筛选"]').click()
        self.page.locator('//*[@id="tab-客户跟进"]').click()
        self.page.locator('//*[@id="tab-客户评价"]').click()
        self.page.locator('//*[@id="tab-客户分配"]').click()
        self.page.locator('//*[@id="tab-客户资产操作记录"]').click()
        self.page.locator('//*[@id="tab-客户列表"]').click()
        self.page.get_by_role("textbox", name="关键字").fill("孙雷")
        page.get_by_role("button", name=" 查询").click()
        page.get_by_role("cell", name="孙雷").locator("a").click()

        self.page.locator('//*[@id="v-menu"]//div[@class="mz-menu-title-box" and span[contains(text(), "商品")]]').click()
        time.sleep(1)
        self.page.locator('//*[@id="v-menu"]//div[@class="mz-menu-title-box pl-10px" and span[contains(text(), "商品列表")]]').click()
        self.page.locator('//*[@id="tab-产品"]').click()
        self.page.get_by_role("button", name="新建商品").click()
        page.get_by_role("textbox", name="*商品名称").fill("测试产品")
        page.get_by_role("textbox", name="*商品名称").input_value()


        value = page.get_by_role("spinbutton", name="*售价").input_value()
        print(value)

        value = page.get_by_role("spinbutton", name="*售价").inner_text()
        print(value)

        page.evaluate("document.querySelector('[role=\"spinbutton\"]').value = '100'")
        page.get_by_role("textbox", name="商品编号").fill("ZDHCS001")

        page.get_by_role("textbox", name="*商品分类").click()
        page.get_by_text("产品", exact=True).click()
        page.get_by_text("家居产品").click()

        page.get_by_role("combobox", name="商品品牌").click()
        page.get_by_role("option", name="法尔曼").click()
        page.get_by_role("textbox", name="购买须知").fill("自动化测试填写的购买须知")
        page.get_by_role("spinbutton", name="销售奖励").fill("11")

        # page.locator("div:nth-child(2) > .el-form-item__content > .el-select > .el-select__wrapper > .el-select__selection > div:nth-child(2)").first.click()
        # page.get_by_text("默认销售岗").click()
        # page.get_by_role("combobox", name="销售开始时间").click()
        # page.get_by_role("gridcell", name="18").locator("span").click()
        # page.get_by_role("combobox", name="销售结束时间").click()
        # page.get_by_role("gridcell", name="30").locator("span").click()
        page.get_by_role("combobox", name="合作商家").click()
        page.get_by_role("textbox", name="限购次数").fill("10")
        page.get_by_role("combobox", name="合作商家").click()
        page.get_by_role("option", name="皮肤密码").click()
        page.locator(".el-input__prefix-inner > .el-select > .el-select__wrapper > .el-select__selection > div:nth-child(2)").click()
        page.get_by_text("固定金额").click()

        # 保存数据

        page.get_by_role("button", name="保存", exact=True).click()

        # 保存后返回到查询页面查到保存的产品
        self.page.locator('//*[@id="tab-产品"]').click()
        page.get_by_role("textbox", name="商品名称/价格").fill("测试产品")

        page.get_by_role("combobox", name="产品品牌").click()
        page.get_by_role("option", name="法尔曼").click()
        page.get_by_role("button", name="查询").click()

        # 点进产品明细页面
        page.get_by_text("测试产品").click()

        # 保存并上架
        page.get_by_role("button", name="保存并上架").click()

        # 保存后返回到查询页面查到保存的产品
        self.page.locator('//*[@id="tab-产品"]').click()
        page.get_by_role("textbox", name="商品名称/价格").fill("测试产品")
        page.get_by_role("combobox", name="产品品牌").click()
        page.get_by_role("option", name="法尔曼").click()
        page.get_by_role("button", name="查询").click()
        page.get_by_role("button", name="查询").click()

        # 点进产品明细页面
        page.get_by_text("测试产品").click()

        # 下架产品
        page.get_by_role("button", name="下架").click()
        page.get_by_role("button", name="确定").click()

        # 删除产品
        page.get_by_role("button", name="删除").click()
        page.get_by_role("button", name="确定").click()

        time.sleep(10)
