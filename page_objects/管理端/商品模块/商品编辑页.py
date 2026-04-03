import re
import time

from config import config, logger
from driver.base_page import BasePage

class 商品编辑页(BasePage):
    """商品编辑页（也用于新增客户）"""

    def __init__(self, page):
        super().__init__(page)
        self.page = page

        self.商品名称输入 = page.get_by_role("textbox", name="商品名称")
        self.商品编号输入 = page.get_by_role("textbox", name="商品编号")

        self.保存按钮 = page.get_by_role("button", name="保存")

        # 卡项消耗金额输入框
        self.卡项消耗金额输入 = page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(1)

    def 点击保存(self):
        """点击保存按钮"""
        self.保存按钮.click()
        self.page.wait_for_load_state("networkidle")

    def 点击删除按钮(self, row_index: int = 0):
        """
        点击指定行的删除按钮
        :param row_index: 行索引，默认第一行
        """
        self.page.get_by_text("测试新增产品-自动化").click()
        self.等待页面稳定()
        self.page.get_by_role("button", name="删除").click()
        self.page.get_by_role("button", name="确定").click()


    def 确认删除对话框(self):
        """在删除确认对话框中点击确定"""
        logger.info("确认删除对话框")

        # 等待对话框出现
        dialog = self.page.locator(".el-message-box, .el-dialog").filter(has_text="确定")

        # 点击确定按钮
        confirm_button = self.page.get_by_role("button", name="确定")
        confirm_button.click()

        # 等待对话框消失
        self.page.wait_for_timeout(1000)

        # 等待页面稳定
        self.等待页面稳定()

    def 填写商品基本信息(self, product_info,item):
        """填写商品基本信息"""
        if product_info.get("商品名称"):
           self.商品名称输入.fill(product_info.get("商品名称")+item)
        if product_info.get("商品编号"):
           self.商品编号输入.fill(product_info.get("商品编号"))
        if product_info.get("商品分类"):
            self.page.get_by_role("textbox", name="*商品分类").click()
            self.page.get_by_role("menuitem", name="面部").locator("span").click()
            self.page.get_by_text(product_info.get("商品分类")).click()
        if product_info.get("业务类型"):
            self.page.locator("div").filter(has_text=re.compile(r"^美容$")).nth(2).click()
            self.page.get_by_role("option", name=product_info.get("业务类型")).click()
        if product_info.get("商品品牌"):
            self.page.locator("div").filter(has_text=re.compile(r"^商品品牌请选择产品品牌$")).get_by_role("img").click()
            self.page.get_by_role("option", name=product_info.get("商品品牌")).click()
        if product_info.get("售价"):
            self.page.locator(".el-input-number > .el-input > .el-input__wrapper").nth(0).locator("input").fill(product_info.get("售价"), force=True)
        if product_info.get("购买须知"):
            self.page.get_by_role("textbox", name="购买须知").click()
            self.page.get_by_role("textbox", name="购买须知").fill(product_info.get("购买须知"))
        if product_info.get("销售奖励"):
            self.page.get_by_role("spinbutton", name="销售奖励").click()
            self.page.get_by_role("spinbutton", name="销售奖励").fill(product_info.get("销售奖励"))
        if product_info.get("销售奖励分配方式"):
            self.page.locator("div").filter(has_text=re.compile(r"^销售奖励分配方式请选择$")).get_by_role("img").click()
            self.page.get_by_text(product_info.get("销售奖励分配方式")).click()
        if product_info.get("销售开始时间"):
            self.page.get_by_role("combobox", name="销售开始时间").click()
            self.page.get_by_role("combobox", name="销售开始时间").fill(product_info.get("销售开始时间"))
        if item == "产品":
            if product_info.get("启用有效期管理"):
                self.page.locator("div").filter(has_text=re.compile(r"^启用有效期管理$")).locator("span").nth(2).click()
        if item=="基础护理":
            if product_info.get("手工"):
                self.page.get_by_role("textbox", name="*手工（无手工可输入0）").click()
                self.page.get_by_role("textbox", name="*手工（无手工可输入0）").fill(product_info.get("手工"))
            if product_info.get("赠送手工"):
                self.page.get_by_role("textbox", name="*赠送手工（0实收手工消耗手工，可输入0）").click()
                self.page.get_by_role("textbox", name="*赠送手工（0实收手工消耗手工，可输入0）").fill(product_info.get("赠送手工"))

        if item=="促销":
            if product_info.get("商品名称2"):
                self.商品名称输入.fill(product_info.get("商品名称2") + item)
            if product_info.get("商品编号2"):
                self.商品编号输入.fill(product_info.get("商品编号2"))
        self.等待页面稳定()

    def 填写储值卡信息(self, product_info):
        """填写储值卡信息"""
        if product_info.get("商品名称3"):
            self.商品名称输入.fill(product_info.get("商品名称3"))
        if product_info.get("商品编号3"):
            self.商品编号输入.fill(product_info.get("商品编号3"))
        if product_info.get("售价"):
            self.page.get_by_role("spinbutton", name="*售价").click()
            self.page.get_by_role("spinbutton", name="*售价").fill(product_info.get("售价"))
        if product_info.get("购买须知"):
            self.page.get_by_role("textbox", name="购买须知").click()
            self.page.get_by_role("textbox", name="购买须知").fill(product_info.get("购买须知"))
        if product_info.get("储值卡商品分类"):
            self.page.get_by_role("textbox", name="*商品分类").click()
            self.page.get_by_role("menuitem", name="储值卡").locator("span").click()
            self.page.get_by_role("menuitem", name=product_info.get("储值卡商品分类")).click()
        if product_info.get("储值卡类型"):
            self.page.locator("div").filter(has_text=re.compile(r"^请选择$")).nth(1).get_by_role("img").nth(0).click()
            self.page.get_by_role("option", name=product_info.get("储值卡类型")).click()
        if product_info.get("销售开始时间"):
            self.page.get_by_role("combobox", name="销售开始时间").click()
            self.page.get_by_role("combobox", name="销售开始时间").fill(product_info.get("销售开始时间"))
        if product_info.get("销售奖励"):
            self.page.get_by_role("textbox", name="销售奖励").click()
            self.page.get_by_role("textbox", name="销售奖励").fill(product_info.get("销售奖励"))

    def 添加价格标签(self):
        bqs = config.test_data_manage.商品测试数据.新增产品['添加价格标签']
        for bq in bqs:
            self.page.get_by_role("button", name="添加价格").click()
            self.page.get_by_role("row", name="0 删除").get_by_placeholder("请输入价格标签").click()
            self.page.get_by_role("row", name="0 删除").get_by_placeholder("请输入价格标签").fill(bq.标签)
            self.page.get_by_role("cell", name="0").get_by_placeholder("请输入价格").click()
            self.page.get_by_role("cell", name="0").get_by_placeholder("请输入价格").fill(bq.价格)

    def 添加可售门店(self):
        shopNames = config.test_data_manage.商品测试数据.新增产品['可售门店']
        self.page.locator("div").filter(has_text=re.compile(r"^限定可销售门店 添加门店$")).get_by_role("button").click()
        for shopName in shopNames:
            self.page.get_by_role("textbox", name="关键字").click()
            self.page.get_by_role("textbox", name="关键字").clear()
            self.page.get_by_role("textbox", name="关键字").fill(shopName)
            self.page.get_by_role("button", name="查询").click()
            self.page.get_by_role("row", name=shopName).get_by_role("button").click()
        self.page.get_by_role("button", name="确认").click()

    def 添加可耗门店(self):
        shopNames = config.test_data_manage.商品测试数据.新增产品['可耗门店']
        self.page.locator("div").filter(has_text=re.compile(r"^限定可消耗门店$")).locator("..").get_by_role("button").click()
        # self.page.locator("div").filter(has_text=re.compile(r"^限定可消耗门店添加门店$")).get_by_role("button").click()
        for shopName in shopNames:
            self.page.get_by_role("textbox", name="关键字").click()
            self.page.get_by_role("textbox", name="关键字").clear()
            self.page.get_by_role("textbox", name="关键字").fill(shopName)
            self.page.get_by_role("button", name="查询").click()
            self.page.locator("div").filter(has_text=re.compile(r"^限定可消耗门店$")).locator("..").get_by_role("row", name=shopName).get_by_role("button").click()
        self.page.get_by_role("button", name="确认").click()

    def 添加配料(self):
        productNames = config.test_data_manage.商品测试数据.新增产品['添加配料']
        self.page.get_by_role("button", name="添加配料").click()
        for productName in productNames:
            self.page.get_by_role("textbox", name="关键字").click()
            self.page.get_by_role("textbox", name="关键字").clear()
            self.page.get_by_role("textbox", name="关键字").fill(productName)
            self.page.get_by_role("button", name="查询").click()
            self.page.get_by_role("row", name=productName).get_by_role("button").click()
        self.page.get_by_role("button", name="确认").click()

    def 添加消耗部位(self):
        bws = config.test_data_manage.商品测试数据.新增产品['消耗部位']
        for bw in bws:
            self.page.get_by_role("button", name="添加部位").click()
            self.page.get_by_role("textbox", name="*部位名称").click()
            self.page.get_by_role("textbox", name="*部位名称").fill(bw)
            self.page.get_by_role("button", name="确认").click()


    def 点击编辑按钮(self, row_index: int = 0):
        """
        点击指定行的编辑按钮
        :param row_index: 行索引，默认第一行
        """
        logger.info(f"点击第 {row_index + 1} 行的编辑按钮")

        # 获取指定行的编辑按钮
        edite_button = self.page.locator("tbody tr").nth(row_index).locator("td").nth(-1).locator("text=编辑")

        edite_button.click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 保存并上架(self):
        self.page.get_by_role("button", name="保存并上架").click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 下架(self, row_index: int = 0):
        """
               点击指定行的编辑按钮
               :param row_index: 行索引，默认第一行
               """
        logger.info(f"点击第 {row_index + 1} 行的编辑按钮")


        self.page.get_by_role("button", name="下架").click()
        self.page.get_by_role("button", name="确定").click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 点击进入详情页(self, 商品名称):
        self.page.get_by_text(商品名称).click(modifiers=["ControlOrMeta"])
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 删除(self):
        self.page.locator("button").filter(has_text=re.compile(r"^删除$")).click()
        self.page.get_by_role("button", name="确定").click()
        self.等待页面稳定()
        self.page.wait_for_timeout(500)

    def 搜索并添加卡项(self, keyword: str = None) -> bool:
        """
        在商品编辑页搜索并添加卡项
        :param keyword: 搜索关键字，默认从配置文件读取
        :return: bool, 是否添加成功
        """
        try:
            if keyword is None:
                keyword = config.test_data_manage.商品测试数据.次卡配置项.卡项名称
            logger.info(f"搜索并添加卡项：{keyword}")

            # 点击添加卡项按钮
            self.page.get_by_role("button", name="添加卡项").click()
            self.等待页面稳定()
            time.sleep(0.5)

            # 输入搜索关键字
            search_input = self.page.get_by_role("textbox", name="关键字")
            search_input.click()
            search_input.fill(keyword)
            self.等待页面稳定()

            # 点击查询按钮
            self.page.get_by_role("button", name="查询").click()
            self.等待页面稳定()
            time.sleep(0.5)

            # 点击搜索结果（匹配关键字的行）
            result_row = self.page.get_by_role("row", name=keyword)
            if result_row.count() > 0:
                result_row.get_by_role("button").click()
                self.等待页面稳定()
                time.sleep(0.5)

                # 点击确认按钮
                confirm_button = self.page.get_by_role("button", name="确认")
                if confirm_button.count() > 0:
                    confirm_button.click()
                    self.等待页面稳定()
                    logger.info(f"成功添加卡项：{keyword}")
                    return True
                else:
                    logger.warning("未找到确认按钮")
                    return False
            else:
                logger.warning(f"未找到匹配的卡项：{keyword}")
                return False

        except Exception as e:
            logger.error(f"搜索并添加卡项失败：{str(e)}")
            return False

    def 添加卡项消耗金额(self, amount: int = None) -> bool:
        """
        填写卡项消耗金额
        :param amount: 消耗金额数值，默认从配置文件读取(与售价一样)
        :return: bool, 是否填写成功
        """
        try:
            if amount is None:
                amount = config.test_data_manage.商品测试数据.新增产品.售价
            logger.info(f"填写卡项消耗金额：{amount}")

            # 定位消耗金额输入框
            amount_input = self.卡项消耗金额输入

            # 点击输入框并填写金额
            amount_input.click()
            amount_input.fill(str(amount))

            self.等待页面稳定()

            logger.info(f"成功填写卡项消耗金额：{amount}")
            return True

        except Exception as e:
            logger.error(f"填写卡项消耗金额失败：{str(e)}")
            return False

    # 促销卡删除操作
    def 次卡删除(self):
        self.page.locator("button").filter(has_text=re.compile(r"^删除$")).click()
        self.等待页面稳定()
        self.page.get_by_role("button", name="确定").click()

    def 搜索并添加多个卡项_组合卡(self, keywords: list[str], total_count: str) -> bool:
        """
        批量搜索并添加多个卡项（组合卡模式）
        :param keywords: 卡项关键字列表
        :param total_count: 卡项总次数
        :return: bool, 是否添加成功
        """
        try:
            logger.info(f"开始添加组合卡，卡项：{keywords}, 总次数：{total_count}")

            # 1. 填写卡项总次数
            self.page.get_by_role("textbox", name="*卡项总次数").click()
            self.page.get_by_role("textbox", name="*卡项总次数").fill(str(total_count))
            self.等待页面稳定()
            time.sleep(0.5)

            # 2. 点击添加卡项按钮
            self.page.get_by_role("button", name="添加卡项").click()
            self.等待页面稳定()
            time.sleep(0.5)

            # 3. 遍历添加每个卡项
            for index, keyword in enumerate(keywords):
                logger.info(f"正在添加第 {index + 1} 个卡项：{keyword}")

                # 输入搜索关键字
                self.page.get_by_role("textbox", name="关键字").click()

                if index == 0:
                    # 第一个卡项：直接填充并按回车
                    self.page.get_by_role("textbox", name="关键字").fill(keyword)
                    self.page.get_by_role("textbox", name="关键字").press("Enter")
                else:
                    # 后续卡项：先清空，再查询
                    self.page.get_by_role("textbox", name="关键字").fill("")
                    self.page.get_by_role("button", name="查询").click()
                    self.等待页面稳定()
                    time.sleep(0.5)

                    self.page.get_by_role("textbox", name="关键字").click()
                    self.page.get_by_role("textbox", name="关键字").fill(keyword)
                    self.page.get_by_role("button", name="查询").click()

                self.等待页面稳定()
                time.sleep(0.5)

                # 点击选择的卡项
                result_row = self.page.get_by_role("row", name=keyword)
                if result_row.count() > 0:
                    result_row.get_by_role("button").click()
                    self.等待页面稳定()
                    time.sleep(0.5)
                    logger.info(f"已选择卡项：{keyword}")
                else:
                    logger.error(f"未找到卡项：{keyword}")
                    return False

            # 4. 点击确认按钮
            self.page.get_by_role("button", name="确认").click()
            self.等待页面稳定()
            time.sleep(0.5)

            logger.info(f"成功添加 {len(keywords)} 个卡项的组合卡")
            return True

        except Exception as e:
            logger.error(f"添加组合卡失败：{str(e)}")
            return False

    def 搜索并添加多个卡项_不限次卡(self, keywords: list[str], is_prepaid_card: bool = False) -> bool:
        """
        批量搜索并添加多个卡项（不限次卡模式）
        :param keywords: 卡项关键字列表
        :param is_prepaid_card: 是否是储值卡
        :return: bool, 是否添加成功
        """
        try:
            logger.info(f"开始添加不限次卡，卡项：{keywords}")

            # 1. 点击添加卡项按钮
            if is_prepaid_card:
                self.page.get_by_role("button", name="添加指定商品").first.click()
                logger.info("点击储值卡添加指定商品按钮")
            else:
                self.page.get_by_role("button", name="添加卡项").click()
                logger.info("点击普通添加卡项按钮")
            self.等待页面稳定()
            time.sleep(0.5)

            # 2. 遍历添加每个卡项
            for index, keyword in enumerate(keywords):
                logger.info(f"正在添加第 {index + 1} 个卡项：{keyword}")

                # 输入搜索关键字
                self.page.get_by_role("textbox", name="关键字").click()

                if index == 0:
                    # 第一个卡项：直接填充并按回车
                    self.page.get_by_role("textbox", name="关键字").fill(keyword)
                    self.page.get_by_role("textbox", name="关键字").press("Enter")
                else:
                    # 后续卡项：先清空，再查询
                    self.page.get_by_role("textbox", name="关键字").fill("")
                    self.page.get_by_role("button", name="查询").click()
                    self.等待页面稳定()
                    time.sleep(0.5)

                    self.page.get_by_role("textbox", name="关键字").click()
                    self.page.get_by_role("textbox", name="关键字").fill(keyword)
                    self.page.get_by_role("button", name="查询").click()

                self.等待页面稳定()
                time.sleep(0.5)

                # 点击选择的卡项
                result_row = self.page.get_by_role("row", name=keyword)
                if result_row.count() > 0:
                    result_row.get_by_role("button").click()
                    self.等待页面稳定()
                    time.sleep(0.5)
                    logger.info(f"已选择卡项：{keyword}")
                else:
                    logger.error(f"未找到卡项：{keyword}")
                    return False

            # 3. 点击确认按钮
            self.page.get_by_role("button", name="确认").click()
            self.等待页面稳定()
            time.sleep(0.5)

            logger.info(f"成功添加 {len(keywords)} 个卡项的不限次卡")
            return True

        except Exception as e:
            logger.error(f"添加不限次卡失败：{str(e)}")
            return False

    def 添加分组(self, group_count: int, group_price: float) -> bool:
        """
        添加分组
        :param group_count: 分组数量
        :param group_price: 分组价格
        :return: bool, 是否添加成功
        """
        try:
            logger.info(f"开始添加分组，数量：{group_count}，价格：{group_price}")

            # 点击添加分组按钮
            self.page.get_by_role("button", name="添加分组").click()
            self.等待页面稳定()
            time.sleep(0.5)

            # 填写分组数量
            self.page.get_by_placeholder("分组数量").click()
            self.page.get_by_placeholder("分组数量").fill(str(group_count))
            self.等待页面稳定()
            time.sleep(0.5)

            # 填写分组价格
            self.page.get_by_placeholder("分组价格").click()
            self.page.get_by_placeholder("分组价格").fill(str(group_price))
            self.等待页面稳定()
            time.sleep(0.5)

            logger.info(f"成功添加分组，数量：{group_count}，价格：{group_price}")
            return True

        except Exception as e:
            logger.error(f"添加分组失败：{str(e)}")
            return False
            return False

    def 编辑卡项内容(self, card_config) -> bool:
        """
        编辑卡项内容
        :param card_config: 卡项配置（任选次卡或任选套卡）
        :return: bool, 是否编辑成功
        """
        try:
            logger.info("开始编辑卡项内容")

            # 卡项一可选次数
            self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(0).click()
            self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(0).fill(str(card_config.卡项一可选次数))
            self.等待页面稳定()
            time.sleep(0.5)

            # 卡项一消耗单价
            if hasattr(card_config, '卡项一消耗单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(1).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(1).fill(str(card_config.卡项一消耗单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项一手工
            if hasattr(card_config, '卡项一手工'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(2).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(2).fill(str(card_config.卡项一手工))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项一退换单价
            if hasattr(card_config, '卡项一退换单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(3).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(3).fill(str(card_config.卡项一退换单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项二可选次数
            self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(5).click()
            self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(5).fill(str(card_config.卡项二可选次数))
            self.等待页面稳定()
            time.sleep(0.5)

            # 卡项二消耗单价
            if hasattr(card_config, '卡项二消耗单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(6).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(6).fill(str(card_config.卡项二消耗单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项二手工
            if hasattr(card_config, '卡项二手工'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(7).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(7).fill(str(card_config.卡项二手工))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项二退换单价
            if hasattr(card_config, '卡项二退换单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(8).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(8).fill(str(card_config.卡项二退换单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项三可选次数（如果存在）
            if hasattr(card_config, '卡项三可选次数'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(10).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(10).fill(str(card_config.卡项三可选次数))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项三消耗单价（如果存在）
            if hasattr(card_config, '卡项三消耗单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(11).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(11).fill(str(card_config.卡项三消耗单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项三手工（如果存在）
            if hasattr(card_config, '卡项三手工'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(12).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(12).fill(str(card_config.卡项三手工))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项三退换单价（如果存在）
            if hasattr(card_config, '卡项三退换单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(13).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(13).fill(str(card_config.卡项三退换单价))
                self.等待页面稳定()
                time.sleep(0.5)

            logger.info("成功编辑卡项内容")
            return True

        except Exception as e:
            logger.error(f"编辑卡项内容失败：{str(e)}")
            return False

    def 赠送卡项(self, gift_card_name: str) -> bool:
        """
        赠送卡项操作
        :param gift_card_name: 赠送卡项名称
        :return: bool, 是否操作成功
        """
        try:
            logger.info(f"开始赠送卡项：{gift_card_name}")

            # 点击赠送卡项按钮
            self.page.get_by_role("button", name="赠送卡项").click()
            self.等待页面稳定()
            time.sleep(0.5)

            # 输入关键字
            search_input = self.page.get_by_role("textbox", name="关键字")
            search_input.click()
            search_input.fill(gift_card_name)
            self.等待页面稳定()
            time.sleep(0.5)

            # 点击查询按钮
            self.page.get_by_role("button", name="查询").click()
            self.等待页面稳定()
            time.sleep(0.5)

            # 点击选择卡项
            result_row = self.page.get_by_role("row", name=gift_card_name)
            if result_row.count() > 0:
                result_row.get_by_role("button").click()
                self.等待页面稳定()
                time.sleep(0.5)
                logger.info(f"已选择赠送卡项：{gift_card_name}")
            else:
                logger.error(f"未找到赠送卡项：{gift_card_name}")
                return False

            # 点击确认按钮
            confirm_button = self.page.get_by_role("button", name="确认")
            if confirm_button.count() > 0:
                confirm_button.click()
                self.等待页面稳定()
                logger.info(f"成功赠送卡项：{gift_card_name}")
                return True
            else:
                logger.warning("未找到确认按钮")
                return False

        except Exception as e:
            logger.error(f"赠送卡项失败：{str(e)}")
            return False

    def 赠送优惠券(self, coupon_name: str) -> bool:
        """
        赠送优惠券操作
        :param coupon_name: 优惠券名称
        :return: bool, 是否操作成功
        """
        try:
            logger.info(f"开始赠送优惠券：{coupon_name}")

            # 点击赠送优惠券按钮
            self.page.get_by_role("button", name="赠送优惠券").click()
            self.等待页面稳定()
            time.sleep(0.5)

            # 输入关键字
            search_input = self.page.get_by_role("textbox", name="关键字")
            search_input.click()
            search_input.fill(coupon_name)
            self.等待页面稳定()

            # 点击查询按钮
            self.page.get_by_role("button", name="查询").click()
            self.等待页面稳定()
            time.sleep(0.5)

            # 点击选择优惠券
            result_row = self.page.get_by_role("row", name=coupon_name)
            if result_row.count() > 0:
                result_row.get_by_role("button").click()
                self.等待页面稳定()
                time.sleep(0.5)
                logger.info(f"已选择赠送优惠券：{coupon_name}")
            else:
                logger.error(f"未找到赠送优惠券：{coupon_name}")
                return False

            # 点击确认按钮
            confirm_button = self.page.get_by_role("button", name="确认")
            if confirm_button.count() > 0:
                confirm_button.click()
                self.等待页面稳定()
                logger.info(f"成功赠送优惠券：{coupon_name}")
                return True
            else:
                logger.warning("未找到确认按钮")
                return False

        except Exception as e:
            logger.error(f"赠送优惠券失败：{str(e)}")
            return False

    def 编辑不限次卡项内容(self, unlimited_card_config) -> bool:
        """
        编辑不限次卡项内容
        :param unlimited_card_config: 不限次卡配置
        :return: bool, 是否编辑成功
        """
        try:
            logger.info("开始编辑不限次卡项内容")

            # 卡项一消耗单价
            if hasattr(unlimited_card_config, '卡项一消耗单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(0).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(0).fill(str(unlimited_card_config.卡项一消耗单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项一手工
            if hasattr(unlimited_card_config, '卡项一手工'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(1).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(1).fill(str(unlimited_card_config.卡项一手工))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项一退换单价
            if hasattr(unlimited_card_config, '卡项一退换单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(2).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(2).fill(str(unlimited_card_config.卡项一退换单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项二消耗单价
            if hasattr(unlimited_card_config, '卡项二消耗单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(4).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(4).fill(str(unlimited_card_config.卡项二消耗单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项二手工
            if hasattr(unlimited_card_config, '卡项二手工'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(5).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(5).fill(str(unlimited_card_config.卡项二手工))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项二退换单价
            if hasattr(unlimited_card_config, '卡项二退换单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(6).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(6).fill(str(unlimited_card_config.卡项二退换单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项三消耗单价（如果存在）
            if hasattr(unlimited_card_config, '卡项三消耗单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(8).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(8).fill(str(unlimited_card_config.卡项三消耗单价))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项三手工（如果存在）
            if hasattr(unlimited_card_config, '卡项三手工'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(9).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(9).fill(str(unlimited_card_config.卡项三手工))
                self.等待页面稳定()
                time.sleep(0.5)

            # 卡项三退换单价（如果存在）
            if hasattr(unlimited_card_config, '卡项三退换单价'):
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(10).click()
                self.page.locator("div").filter(has_text=re.compile(r"^卡项$")).locator("..").locator("tbody input").nth(10).fill(str(unlimited_card_config.卡项三退换单价))
                self.等待页面稳定()
                time.sleep(0.5)

            logger.info("成功编辑不限次卡项内容")
            return True

        except Exception as e:
            logger.error(f"编辑不限次卡项内容失败：{str(e)}")
            return False

    def 储值卡消费权益编辑(self,prepaid_card_config) -> bool:
        """
        储值卡消费权益编辑
        :return: bool, 是否编辑成功
        """
        try:
            logger.info("开始编辑储值卡消费权益")

            #卡项一权益价
            if hasattr(prepaid_card_config, '卡项一权益价'):
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(0).click()
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(0).fill(str(prepaid_card_config.卡项一权益价))
                self.等待页面稳定()
                time.sleep(0.5)

            #卡项一次数
            if hasattr(prepaid_card_config, '卡项一次数'):
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(1).click()
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(1).fill(str(prepaid_card_config.卡项一次数))
                self.等待页面稳定()
                time.sleep(0.5)

            #卡项二权益价
            if hasattr(prepaid_card_config, '卡项二权益价'):
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(2).click()
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(2).fill(str(prepaid_card_config.卡项二权益价))
                self.等待页面稳定()
                time.sleep(0.5)

            #卡项二次数
            if hasattr(prepaid_card_config, '卡项二次数'):
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(3).click()
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(3).fill(str(prepaid_card_config.卡项二次数))
                self.等待页面稳定()
                time.sleep(0.5)

            #卡项三权益价
            if hasattr(prepaid_card_config, '卡项三权益价'):
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(4).click()
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(4).fill(str(prepaid_card_config.卡项三权益价))
                self.等待页面稳定()
                time.sleep(0.5)

            #卡项三次数
            if hasattr(prepaid_card_config, '卡项三次数'):
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(5).click()
                self.page.get_by_text("消费权益").locator("../..").locator("div").locator("div.el-table__body-wrapper").locator("input").nth(5).fill(str(prepaid_card_config.卡项三次数))
                self.等待页面稳定()
                time.sleep(0.5)

            logger.info("成功编辑不限次卡项内容")
            return True

        except Exception as e:
            logger.error(f"编辑不限次卡项内容失败：{str(e)}")
            return False