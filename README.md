# Playwright UI 自动化测试框架

基于 Playwright 的企业级 UI 自动化测试框架，采用 Page Object Model (POM) 设计模式，支持 Excel 数据驱动和代码驱动两种测试方式。

## 📋 目录

- [项目特性](#-项目特性)
- [项目结构](#-项目结构)
- [快速开始](#-快速开始)
- [环境配置](#-环境配置)
- [测试执行](#-测试执行)
- [Page Object 编写规范](#-page-object-编写规范)
- [Excel 驱动测试](#-excel-驱动测试)
- [工具功能](#-工具功能)
- [配置说明](#-配置说明)
- [报告生成](#-报告生成)
- [扩展指南](#-扩展指南)
- [注意事项](#-注意事项)

## 🎯 项目特性

- ✅ **多业务线支持**: 支持运维平台、管理端、人端、店端（H5）等 Web 业务线的测试
- ✅ **POM 设计模式**: 采用页面对象模型，实现页面逻辑与测试逻辑分离
- ✅ **Excel 驱动测试**: 通过 Excel 表格编排测试用例，降低测试门槛
- ✅ **动态代码生成**: 支持从 Playwright Codegen 生成的脚本转换为 Excel 用例
- ✅ **环境配置管理**: 支持不同环境（uat/prod）的配置切换
- ✅ **Allure 报告**: 生成美观的测试报告，包含详细步骤和失败截图
- ✅ **企业微信通知**: 测试完成后自动推送结果到企业微信群
- ✅ **失败重试**: 支持测试失败自动重试机制
- ✅ **视频录制**: 失败用例自动录制视频，便于问题排查
- ✅ **高亮截图**: 测试步骤自动高亮并截图，提升报告可读性

## 📁 项目结构

```
ui_test_by_trae/
├── cases/                      # 测试用例目录
│   ├── conftest.py            # Pytest 钩子和 Fixture 定义
│   ├── test_with_excel.py     # Excel 驱动测试用例
│   └── test_shop_login.py     # 店端 POM 模式测试用例
├── config/                     # 配置文件目录
│   ├── __init__.py            # 配置模块初始化
│   ├── config.py              # 环境配置管理
│   ├── constants.py           # 常量定义（路径等）
│   └── logging_config.py      # 日志配置
├── datas/                      # 测试数据目录
│   ├── env_data/              # 环境配置数据
│   │   └── uat_env_data.yaml  # UAT 环境配置
│   └── test_data/             # 测试用例数据
│       └── test_cases.xlsx    # Excel 测试用例
├── debug/                      # 调试工具
│   └── recorded_script_to_excel.py  # 录制脚本转 Excel 工具
├── driver/                     # 驱动层
│   ├── base_page.py           # 基础页面类
│   ├── asserts.py             # 断言扩展
│   ├── gen_test_dynamic.py    # 动态测试执行
│   └── page_manager.py        # 页面管理器
├── dto/                        # 数据传输对象
│   └── excel_case_dto.py      # Excel 用例 DTO
├── page_objects/               # 页面对象层
│   ├── 人端/                   # 人端页面
│   │   └── 登录模块/
│   │       └── 人端登录页.py
│   └── 店端/                   # 店端页面
│       ├── 主菜单/
│       │   └── 主页.py
│       └── 登录模块/
│           └── 店端登录页.py
├── utils/                      # 工具类目录
│   ├── allure_info_utils.py   # Allure 相关工具
│   ├── codegen_to_excel.py    # Codegen 转 Excel 工具
│   ├── common_utils.py        # 通用工具类
│   ├── decorators.py          # 装饰器
│   ├── excel_utils.py         # Excel 处理工具
│   ├── playwright_utils.py    # Playwright 工具
│   └── wework_msg_robot.py    # 企业微信机器人
├── output/                     # 输出目录（测试报告、日志、视频等）
├── pytest_hook/               # pytest 结果钩子
├── main.py                     # 项目入口文件
├── pytest.ini                  # pytest 配置文件
├── requirements.txt            # 项目依赖
└── run_test_docker.sh          # Docker/CI/CD 构建脚本
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 安装 Playwright 浏览器

```bash
playwright install
# 或者安装所有浏览器
playwright install chromium firefox webkit
```

### 3. 配置环境

在 `datas/env_data/` 目录下创建环境配置文件，参考 [环境配置](#环境配置) 章节。

### 4. 运行测试

```bash
# 方式一：通过 main.py 运行（推荐）
python main.py

# 方式二：直接使用 pytest
pytest cases/ -v --env=uat
```

## ⚙️ 环境配置

### 配置文件位置

环境配置文件位于 `datas/env_data/` 目录下，文件命名格式为 `{环境名}_env_data.yaml`。

### 配置示例

```yaml
base:
  playwright_ws:                          # 远程 Playwright 服务地址（可选）
    - 'ws://192.168.2.203:3001'
    - 'ws://192.168.2.203:3002'
  base_url: https://jz-uat.mezeron.cn     # 基础 URL
  time_out: 15000                         # 全局超时时间（毫秒）
  base_pwd: Mezeron123#                   # 基础密码

店端数据:
  login_url: ${base.base_url}/dianwu/     # 店端登录地址
  user: '17890998876'                     # 默认用户名
  pwd: ${base.base_pwd}                   # 默认密码

人端数据:
  login_url: ${base.base_url}/empv2/index.html  # 人端登录地址
```

### 环境切换

通过环境变量 `ENV` 指定运行环境，默认为 `uat`：

```bash
# 使用 UAT 环境
pytest cases/test_with_excel.py --env=uat

# 使用生产环境
pytest cases/test_with_excel.py --env=prod
```

或在运行 main.py 前设置：

```bash
# Windows
set ENV=prod
python main.py

# Linux/Mac
ENV=prod python main.py
```

## 🧪 测试执行

### 全量运行

```bash
python main.py
```

该命令会：
1. 并行执行所有测试用例（本地模式 4 个 worker，远程模式 2 个 worker）
2. 生成 Allure 测试报告
3. 推送测试结果到企业微信

### 单独运行 Excel 驱动测试

```bash
pytest cases/test_with_excel.py -v --env=uat
```

### 按业务线运行

```bash
# 只运行店端测试
pytest cases/ -k "店端" -v --env=uat

# 只运行人端测试
pytest cases/ -k "人端" -v --env=uat
```

### 远程模式运行

```bash
# 设置运行模式为远程
set RUN_MODE=remote

# 设置企业微信通知（可选）
set NOTIFY=test_team

# 运行测试
python main.py
```

### 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `--env` | 指定运行环境 | `--env=uat` |
| `--browser` | 指定浏览器 | `--browser=chromium` |
| `-n` | 并行 worker 数量 | `-n=4` |
| `-v` | 详细输出 | `-v` |
| `-s` | 显示 print 输出 | `-s` |

## 📝 Page Object 编写规范

### 基础结构

```python
from config import config
from driver.base_page import BasePage


class 店端登录页(BasePage):
    """店端登录页"""
    
    def __init__(self, page):
        super().__init__(page)
        self.page = page
        self.page_url = config.env_data.店端数据.login_url
        
        # 定义页面元素（使用 Playwright 语义化定位器）
        self.用户名 = page.get_by_role("textbox", name="账号")
        self.密码 = page.get_by_role("textbox", name="密码")
        self.同意隐私 = page.locator("label").filter(has_text="已阅读并同意").locator("span").nth(1)
        self.登录按钮 = page.get_by_role("button", name="登录")

    # 单个操作方法
    def 输入用户名(self, username):
        """输入用户名"""
        self.用户名.fill(username)

    def 输入密码(self, password):
        """输入密码"""
        self.密码.fill(password)

    def 选择同意隐私协议(self):
        """选择同意隐私协议"""
        self.同意隐私.check()

    def 点击登录按钮(self):
        """点击登录按钮"""
        self.登录按钮.click()

    # 组合业务方法
    def 登录店端(self, username, password):
        """登录店端"""
        self.goto(self.page_url)
        self.输入用户名(username)
        self.输入密码(password)
        self.选择同意隐私协议()
        self.点击登录按钮()
```

### 定位器选择原则

1. **优先使用语义化定位器**：
   - `get_by_role()` - 基于 ARIA 角色
   - `get_by_text()` - 基于文本内容
   - `get_by_label()` - 基于标签文本
   - `get_by_placeholder()` - 基于占位符

2. **复杂元素使用 CSS/XPath**：
   - `locator()` - 自定义 CSS 选择器
   - `get_by_alt_text()` - 图片替代文本
   - `get_by_title()` - title 属性

3. **避免使用硬编码的 CSS/XPath**，除非必要

### 命名规范

- **类名**：使用业务模块名称，如 `店端登录页`
- **方法名**：使用动词开头的中文描述，如 `输入用户名`、`点击登录按钮`
- **元素名**：使用中文描述元素用途，如 `用户名`、`密码`、`登录按钮`

## 📊 Excel 驱动测试

### Excel 文件格式

Excel 文件位于 `datas/test_data/test_cases.xlsx`，包含以下字段：

| 字段名 | 说明 | 必填 | 示例 |
|--------|------|------|------|
| 案例标题 | 测试用例名称 | ✅ | 登录测试 |
| 案例步骤 | 步骤描述 | ✅ | 输入用户名 |
| 定位 | Playwright 定位器 | ✅ | `page.get_by_role("textbox", name="账号")` |
| 操作 | 执行动作 | ✅ | fill/click/check |
| 附加参数 | 操作所需参数 | ❌ | 17890998876 |
| 是否截图 | 是否截图 | ❌ | Y/N |

### Excel 示例

| 案例标题 | 案例步骤 | 定位 | 操作 | 附加参数 | 是否截图 |
|----------|----------|------|------|----------|----------|
| 登录测试 | 输入用户名 | `page.get_by_role("textbox", name="账号")` | fill | 17890998876 | N |
| 登录测试 | 输入密码 | `page.get_by_role("textbox", name="密码")` | fill | Mezeron123# | N |
| 登录测试 | 点击登录 | `page.get_by_role("button", name="登录")` | click | | Y |

### 支持的操作

- `click` - 点击元素
- `fill` - 填充文本
- `check` - 选中复选框
- `select` - 选择下拉框选项
- `clear` - 清空输入框
- `press` - 按键
- `be_visible` - 断言元素可见
- `not_be_visible` - 断言元素不可见
- `contain_text` - 断言包含文本
- `not_contain_text` - 断言不包含文本

### 生成测试用例

Excel 文件会自动转换为测试用例，无需手动编写代码。文件中的每个 Sheet 会生成一个测试计划，每个案例标题会生成一个测试用例。

## 🔧 工具功能

### 1. Codegen 转 Excel 工具

将 Playwright Codegen 生成的脚本转换为 Excel 测试用例：

```python
from utils.codegen_to_excel import CodegenToExcel

tool = CodegenToExcel()
tool.convert_file(
    script_path="recorded_script.py",     # Codegen 生成的脚本路径
    output_path='test_cases.xlsx',        # 输出 Excel 路径
    case_title="转换用例",                 # 用例标题
    screenshot_default="Y"                # 默认是否截图
)
```

### 2. 企业微信通知

测试完成后自动推送结果到企业微信群：

```python
from utils.wework_msg_robot import WeworkMsgRobot

robot = WeworkMsgRobot(webhook_key="your_webhook_key")
robot.set_test_report_data(
    report_title="UI测试报告",
    begin_time="2026-01-20 10:00:00",
    runtime=120,
    test_result_dict=test_results,
    report_link="http://example.com/report"
)
robot.send()
```

### 3. 失败截图和视频

测试失败时自动：
- 对失败元素进行高亮截图
- 录制测试视频
- 附加到 Allure 报告中

## 📋 配置说明

### pytest.ini

```ini
[pytest]
console_output_style = utf-8
python_files = test*.py
python_functions = test*
testpaths = cases/
addopts =
    -v
    --durations=5
    --tb=short
    --strict-config
    --color=yes
    -s
    --browser chromium
    --alluredir=./output/reports/allure-results
reruns=1
filterwarnings =
    ignore::DeprecationWarning
    ignore::PendingDeprecationWarning
```

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `ENV` | 运行环境 | `uat` |
| `RUN_MODE` | 运行模式（local/remote） | `local` |
| `NOTIFY` | 企业微信通知类型（debug/test_team） | `debug` |
| `PYTEST_XDIST_WORKER` | pytest-xdist worker 标识 | `gw0` |

### 日志配置

日志文件位于 `output/log/` 目录下：
- `全局.log` - 全局日志，按 10MB 切分，保留 7 天

## 📊 报告生成

### Allure 报告

测试报告使用 Allure 框架生成：

- **结果数据**: `output/reports/allure-results`
- **报告输出**: `output/reports/allure-report`
- **视频录制**: `output/videos`

### 查看报告

```bash
# 生成报告
allure generate ./output/reports/allure-results -o ./output/reports/allure-report --clean

# 查看报告
allure open ./output/reports/allure-report
```

### 报告内容

- ✅ 测试概览（通过率、耗时等）
- ✅ 详细测试步骤
- ✅ 失败截图（高亮显示）
- ✅ 失败视频
- ✅ 浏览器控制台日志

## 📖 扩展指南

### 新增页面对象

1. 在 `page_objects/{业务线}/{模块}/` 目录下创建页面类
2. 继承 `BasePage` 类
3. 定义页面元素和业务方法
4. 在 `PageManager` 中注册页面（如果需要）

```python
# page_objects/店端/登录模块/店端登录页.py
from config import config
from driver.base_page import BasePage


class 店端登录页(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.page_url = config.env_data.店端数据.login_url
        self.用户名 = page.get_by_role("textbox", name="账号")
        # ... 其他元素
```

### 新增基础操作方法

在 `BasePage` 类中添加新方法：

```python
# driver/base_page.py
class BasePage:
    def custom_action(self, loc, param=None):
        """自定义操作"""
        # 实现逻辑
        pass
```

### 新增测试用例

**方式一：Excel 驱动**
- 在 `datas/test_data/test_cases.xlsx` 中添加测试用例

**方式二：POM 模式**
- 在 `cases/` 目录下创建测试文件
- 使用 PageManager 注入页面对象

```python
# cases/test_shop_login.py
import pytest


class TestShopLogin:
    @pytest.mark.shop
    def test_shop_login(self, pages_manager):
        """店端登录测试"""
        login_page = pages_manager.店端登录页
        login_page.登录店端("17890998876", "Mezeron123#")
        # 添加断言
```

## ⚠️ 注意事项

1. **定位器选择**: 优先使用 Playwright 推荐的语义化定位策略，复杂元素建议用 XPath 选择器
2. **测试数据管理**: 测试数据应从环境配置文件中读取，避免硬编码
3. **用例独立性**: 测试用例应具有独立性，不依赖其他用例的结果
4. **Allure 装饰器**: 建议使用 Allure 装饰器（如 `@allure.title`、`@allure.description`）提高报告可读性
5. **资源管理**: 合理使用 fixture + yield 管理测试资源，如前置准备和后置数据清理
6. **等待策略**: 使用 Playwright 的自动等待机制，避免使用 `time.sleep()`
7. **元素稳定性**: 对于动态元素，使用 `wait_for` 或 `expect` 进行等待
8. **环境变量**: 生产环境的敏感信息应通过环境变量注入，不要提交到代码仓库
9. **代码审查**: 提交代码前进行审查，确保符合项目规范
10. **测试频率**: 合理安排测试执行频率，避免对测试环境造成压力

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 👥 作者

- Joe

## 🙏 致谢

- [Playwright](https://playwright.dev/) - 强大的端到端测试框架
- [Pytest](https://docs.pytest.org/) - Python 测试框架
- [Allure](https://docs.qameta.io/allure/) - 测试报告工具
