# auto_ui_test_playwright 项目文档

## 项目概述

基于 Playwright 的 UI 测试框架，采用 Page Object Model (POM) 设计模式，同时支持 Excel 表格的数据驱动。

## 项目特性

- **多业务线支持**: 支持运维平台、管理端、人端、店端（H5）等web业务线的测试
- **POM 设计模式**: 页面对象管理
- **Excel 驱动测试**: 通过 Excel 表格编排用例
- **环境配置管理**: 支持不同环境（uat/prod）的配置切换
- **Allure 报告**: 生成测试报告
- **企业微信通知**: 测试结果推送至企业微信群

## 项目结构

```
auto_ui_test_playwright/
├── cases/                 # 测试用例
│   ├── conftest.py        # 按需定义 fixture，修改playwright远程/本地执行
│   ├── test_with_excel.py # Excel 驱动测试
│   └── test_with_pom.py   # POM 模式测试
├── config/               # 配置文件
│   ├── __init__.py
│   ├── constants.py      # 常量定义
│   ├── logging_config.py # 日志配置
│   └── settings.py       # 环境配置
├── datas/                # 数据文件
│   └── env_data/         # 环境数据
│       └── uat_env_data.yaml
├── debug/                # 调试工具
├── driver/               # 驱动层
│   ├── base_page.py      # 基础页面类
│   ├── asserts.py        # 断言类
│   ├── gen_test_dynamic.py # 动态测试执行
│   └── page_manager.py   # 页面管理器
├── dto/                  # 数据传输对象
├── page_objects/         # 页面对象
│   ├── 人端/             # 人端页面
│   │   └── 登录模块/
│   │       └── 人端登录页.py
│   └── 店端/             # 店端页面
│       ├── 主菜单/
│       │   └── 主页.py
│       └── 登录模块/
│           └── 店端登录页.py
├── utils/                # 工具类
│   ├── codegen_to_excel.py # 代码生成 Excel 工具
│   ├── common_utils.py    # 通用工具
│   ├── decorators.py      # 装饰器
│   ├── excel_utils.py     # Excel 工具
│   ├── playwright_utils.py # Playwright 工具
│   └── wework_msg_robot.py # 企业微信机器人
├── output/               # 输出目录（测试报告、日志等）
├── pytest_hook/          # 统计测试结果
├── conftest.py           # 根目录的conftest.py，定义了一些 pytest 钩子
├── debug_show_report.py  # 调试时，查看报告用
├── main.py               # 项目入口文件，调试时：注意将 robot.send() 注释调，才不会推送消息
├── pytest.ini            # pytest的配置文件，目前设定了案例发现规则，以及环境参数 --env=uat 
└── run_test_docker.sh    # jenkins构建job时，会执行的脚本
```


## 环境配置

### 依赖安装

```bash
pip install -r requirements.txt
# 安装好环境后，还需执行playwright install安装内置浏览器，才能在本地调试：
playwright install
```


### 环境变量配置

在 datas/env_data 目录下创建环境配置文件，如 uat_env_data.yaml：

```yaml
biz:
  店端:
    login_url: https://jz-uat.mezeron.cn/dianwu/
    user: '17890998876'
    pwd: Mezeron123#
  人端:
    login_url: https://jz-uat.mezeron.cn/empv2/index.html
time_out: 15000
```
如后续要配置生产环境，可创建：
prod_env_data.yaml

使用xx_env_data.yaml 的前缀xx，来区分环境

建议使用 config.settings 作为统一的数据入口

在yaml文件新增项时，应更新dto.config_dto.py中的字段定义

## 测试执行

### 全量运行

```bash
python main.py
```


### 单独运行 Excel 驱动测试

```bash
pytest cases/test_with_excel.py -v --env=uat
```


### 指定环境执行

```bash
# 默认执行uat环境，可在pytest.ini中修改
--env=uat
--env=prod
```


## 代码规范

### Page Object 编写规范

```python
from config import settings
from driver.base_page import BasePage

class 店端登录页(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.page_url = settings.biz_info("店端").login_url
        
        self.用户名 = page.get_by_role("textbox", name="账号")
        self.密码 = page.get_by_role("textbox", name="密码")
        self.登录按钮 = page.get_by_role("button", name="登录")
    
    def 登录店端(self, username, password):
        self.goto(self.page_url)
        self.用户名.fill(username)
        self.密码.fill(password)
        self.登录按钮.click()
```


### 测试用例编写规范

待完善


## Excel 驱动测试

Excel 测试用例格式：

| 案例标题 | 案例步骤 | 定位 | 操作 | 附加参数 | 是否截图 |
|----------|----------|------|------|----------|----------|
| 登录测试 | 输入用户名 | page.get_by_role("textbox", name="账号") | fill | 17890998876 | N |
| 登录测试 | 输入密码 | page.get_by_role("textbox", name="密码") | fill | Mezeron123# | N |
| 登录测试 | 点击登录 | page.get_by_role("button", name="登录") | click | | Y |

## 工具功能

### 1. Codegen 转 Excel 工具

将 Playwright Codegen 生成的脚本转换为 Excel 测试用例：

```python
from utils.codegen_to_excel import CodegenToExcel

tool = CodegenToExcel()
tool.convert_file(
    script_path="recorded_script.py",
    output_path='test_cases.xlsx',
    case_title="转换用例",
    screenshot_default="Y"
)
```


### 2. 企业微信通知

测试完成后自动发送结果到企业微信群


## 配置文件说明

### pytest.ini

环境配置在 pytest.ini 中定义，默认使用 uat 环境。

### settings.py

环境配置管理类，支持动态加载不同环境的配置文件。

### 日志配置

使用 loguru 进行日志管理，默认保存在 `output/log` 目录下。

## 报告生成

测试报告使用 Allure 框架生成：

- 结果数据存储在 `output/reports/allure-results`
- 报告输出到 `output/reports/allure-report`



## 扩展说明

### 新增页面对象

1. 在 page_objects 目录下创建对应业务线和模块的页面类
2. 继承 BasePage  类
3. 在 PageManager 中注册新页面

### 新增基础操作方法

在 BasePage 类中添加新的操作方法，并确保与 Excel 驱动兼容。

## 注意事项

1. 定位器优先使用 Playwright 推荐的语义化定位策略，复杂元素建议用 XPATH 选择器
2. 测试数据应从环境配置文件中读取，避免硬编码
3. 测试用例应具有独立性，不依赖其他用例的结果
4. 建议 使用 Allure 装饰器（注解）提高报告可读性
5. 合理使用 fixture + yield 管理测试资源，如 前置准备 和 后置数据清理
