# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: codegen_to_excel.py
@time: 2026-01-21 10:02
"""
import inspect
import re
from pathlib import Path
from typing import List, Dict, Optional

import pandas as pd


class CodegenToExcel:
    """Codegen 脚本转 Excel 测试用例工具类"""

    def __init__(self):
        """初始化工具类"""
        # 初始化操作映射
        self.action_map = {}

        # 尝试使用反射获取BasePage中的所有可执行方法
        try:
            from driver.base_page import BasePage
            self._update_action_map_from_base_page(BasePage)
        except ImportError:
            # 如果无法导入BasePage，则使用默认的action_map
            self.action_map = {
                'fill': 'fill',
                'click': 'click',
                'check': 'check',
                'select_option': 'select',
                'clear': 'clear',
                'goto': 'goto',
                'press': 'press',
                'exist': 'exist',
                'visible': 'visible',
                'not_visible': 'not_visible',
                'contain_text': 'contain_text',
                'do': 'do'
            }

        # 断言映射（codegen断言 -> BasePage支持的断言）
        self.assertion_map = {
            'to_contain_text': 'contain_text',
            'to_be_visible': 'visible',
            'to_be_hidden': 'not_visible'
        }

        # Excel列名 - 完全匹配项目现有格式
        self.excel_columns = [
            '案例标题',
            '案例步骤',
            '定位',
            '操作',
            '附加参数',
            '是否截图'
        ]

    def _update_action_map_from_base_page(self, base_page_class):
        """使用反射从BasePage动态获取可执行方法"""
        try:
            # 获取BasePage类的所有公共方法
            methods = inspect.getmembers(base_page_class, predicate=inspect.isfunction)

            # 排除特殊方法和私有方法，只保留可执行的方法
            self.action_map = {}
            for name, method in methods:
                if not name.startswith('_') and name != 'do':  # 排除特殊方法和do方法
                    self.action_map[name] = name
        except Exception:
            # 如果反射失败，使用默认的action map
            self.action_map = {
                'fill': 'fill',
                'click': 'click',
                'check': 'check',
                'select_option': 'select',
                'clear': 'clear',
                'goto': 'goto',
                'press': 'press',
                'exist': 'exist',
                'visible': 'visible',
                'not_visible': 'not_visible',
                'contain_text': 'contain_text',
                'do': 'do'
            }

    def set_action_map(self, action_map: Dict[str, str]) -> "CodegenToExcel":
        """设置操作映射

        Args:
            action_map: 操作映射字典

        Returns:
            self: 工具类实例，支持链式调用
        """
        self.action_map.update(action_map)
        return self

    def set_assertion_map(self, assertion_map: Dict[str, str]) -> "CodegenToExcel":
        """设置断言映射

        Args:
            assertion_map: 断言映射字典

        Returns:
            self: 工具类实例，支持链式调用
        """
        self.assertion_map.update(assertion_map)
        return self

    def parse_script(self, script_content: str) -> List[Dict]:
        """解析 Codegen 脚本内容

        Args:
            script_content: Codegen 脚本内容

        Returns:
            解析后的步骤列表
        """
        steps = []

        # 提取run函数内部的内容
        run_function_pattern = r'def run\(playwright: Playwright\) -> None:(.*?)(?=with sync_playwright\(|def |$)'
        run_match = re.search(run_function_pattern, script_content, re.DOTALL)

        if not run_match:
            return steps

        run_content = run_match.group(1)

        # 按照原始脚本中的顺序解析每一行
        lines = run_content.split('\n')

        for line in lines:
            line = line.strip()
            if not line or line.startswith('#') or line.startswith('browser') or line.startswith(
                    'context') or line.startswith('page =') or line.startswith('playwright'):
                continue

            # 检查是否是 goto 操作
            goto_match = re.search(r'page\.goto\((.*)\)', line)
            if goto_match:
                url = goto_match.group(1).strip().strip('"\'')
                step = self._create_step('goto', '', [url])
                if step:
                    steps.append(step)
                continue

            # 检查是否是 expect 断言
            expect_match = re.search(r'expect\((.*?)\)\.(\w+)\((.*)\)', line)
            if expect_match:
                locator_part = expect_match.group(1).strip()
                action = expect_match.group(2)
                args_str = expect_match.group(3)

                # 提取定位器
                locator = self._extract_locator_from_expression(locator_part)

                # 处理参数
                args = []
                if args_str:
                    # 移除引号
                    arg_clean = args_str.strip().strip('"\'')
                    args = [arg_clean]

                # 映射操作名称
                if action.startswith('to_'):
                    action = action[3:]  # 移除 'to_' 前缀

                step = self._create_step(action, locator, args)
                if step:
                    steps.append(step)
                continue

            # 检查普通链式调用
            chain_match = re.search(r'(page\.[^(]+\([^)]*\)(?:\.[^(]+\([^)]*\))*(?:\.[^(]+\([^)]*\))*)', line)
            if chain_match:
                full_expr = chain_match.group(1)

                # 跳过清理操作
                if '.close(' in full_expr or '.wait_for(' in full_expr:
                    continue

                # 解析链式调用
                step = self._parse_chain_call(full_expr)
                if step:
                    steps.append(step)

        return steps

    def _find_assertion_expressions(self, run_content: str):
        """手动解析expect()断言表达式

        Args:
            run_content: 运行函数内容

        Returns:
            匹配结果列表，模拟re.finditer的返回格式
        """
        import re
        results = []

        # 使用正则表达式，但更灵活地处理括号
        # 先找出所有expect(...)的模式
        # 由于expect()内部可能有嵌套括号，我们采用逐字符扫描的方法
        pos = 0
        while pos < len(run_content):
            expect_start = run_content.find('expect(', pos)
            if expect_start == -1:
                break

            # 找到expect(，现在解析expect(...)部分
            paren_count = 1  # 初始为1，因为刚遇到一个 (
            start_idx = expect_start + 7  # 跳过 'expect('

            i = start_idx
            while i < len(run_content) and paren_count > 0:
                if run_content[i] == '(':
                    paren_count += 1
                elif run_content[i] == ')':
                    paren_count -= 1
                i += 1

            if paren_count == 0:  # 成功找到匹配的括号
                expect_content = run_content[start_idx:i - 1]  # -1 to exclude the closing parenthesis

                # 现在查找后续的方法调用，如 .to_contain_text("...")
                remaining = run_content[i:].strip()
                method_match = re.match(r'\.([a-z_]+)\((.*?)\)', remaining)

                if method_match:
                    method_name = method_match.group(1)
                    method_args = method_match.group(2)

                    # 创建一个模拟Match对象
                    class MockMatch:
                        def __init__(self, expect_content, method_name, method_args, start_pos, end_pos):
                            self._groups = [f"expect({expect_content}).{method_name}({method_args})",
                                            expect_content, method_name, method_args]
                            self._start_pos = start_pos
                            self._end_pos = end_pos

                        def group(self, n):
                            return self._groups[n]

                        def start(self):
                            return self._start_pos

                        def end(self):
                            return self._end_pos

                    # 计算结束位置
                    total_length = len(f'expect({expect_content}).{method_name}({method_args})')
                    mock_match = MockMatch(
                        expect_content.strip(),
                        method_name,
                        method_args,
                        expect_start,
                        expect_start + total_length
                    )
                    results.append(mock_match)

                pos = i  # 移动到expect(...)之后继续查找
            else:
                # 没有找到匹配的括号，移动到下一个位置
                pos = expect_start + 1

        return results

    def _parse_chain_call(self, full_expr: str) -> Optional[Dict]:
        """解析链式调用表达式

        Args:
            full_expr: 完整的链式调用表达式

        Returns:
            解析后的步骤字典或None
        """
        # 将链式调用分解为各个方法调用
        # 例如: page.locator("label").filter(has_text="已阅读并同意").locator("span").nth(1).click()
        # 分解为: ['page', 'locator("label")', 'filter(has_text="已阅读并同意")', 'locator("span")', 'nth(1)', 'click()']

        # 首先分离各个方法调用
        parts = []
        current_part = ""
        paren_count = 0
        in_parens = False
        in_quotes = False
        quote_char = None

        i = 0
        while i < len(full_expr):
            char = full_expr[i]

            if char in '"\'' and not in_quotes:
                in_quotes = True
                quote_char = char
                current_part += char
            elif char == quote_char and in_quotes:
                # 检查是否是转义的引号
                if i > 0 and full_expr[i - 1] != '\\':
                    in_quotes = False
                    quote_char = None
                current_part += char
            elif char == '(' and not in_quotes:
                paren_count += 1
                in_parens = True
                current_part += char
            elif char == ')' and not in_quotes:
                paren_count -= 1
                current_part += char
                if paren_count == 0:
                    in_parens = False
                    # 完成了一个方法调用，添加到parts
                    parts.append(current_part.strip())
                    current_part = ""
            elif char == '.' and not in_parens and not in_quotes:
                # 遇到点号且不在括号内也不在引号内，说明前面是一个完整的方法调用
                if current_part.strip():
                    parts.append(current_part.strip())
                    current_part = ""
            else:
                current_part += char

            i += 1

        # 添加最后的部分
        if current_part.strip():
            parts.append(current_part.strip())

        if len(parts) < 2:
            return None

        # 确定定位器部分和操作部分
        locator_parts = []
        action_part = None
        action_args = []

        # 从后往前找，直到找到一个操作方法
        for i in range(len(parts) - 1, 0, -1):  # 从最后一个方法开始，但跳过第一个'page'
            part = parts[i]

            # 提取方法名
            method_match = re.match(r'^([a-zA-Z_][a-zA-Z0-9_]*)\((.*)\)$', part)
            if method_match:
                method_name = method_match.group(1)

                # 检查这是否是一个操作方法
                if method_name in self.action_map:
                    # 这是操作方法，之前的都是定位器
                    action_part = method_name
                    action_args_str = method_match.group(2)
                    action_args = self._parse_args(action_args_str)

                    # 前面的部分构成定位器
                    locator_parts = parts[1:i]  # 跳过'page'
                    break
            else:
                # 如果不是标准的方法调用形式，继续检查
                simple_method_match = re.match(r'^([a-zA-Z_][a-zA-Z0-9_]*)$', part)
                if simple_method_match:
                    method_name = simple_method_match.group(1)
                    if method_name in self.action_map:
                        # 这是无参数的操作方法
                        action_part = method_name
                        action_args = []

                        # 前面的部分构成定位器
                        locator_parts = parts[1:i]  # 跳过'page'
                        break

        # 如果没有找到操作方法，可能整个链都是定位器，最后一个是操作方法
        if action_part is None and len(parts) > 1:
            last_part = parts[-1]
            method_match = re.match(r'^([a-zA-Z_][a-zA-Z0-9_]*)\((.*)\)$', last_part)
            if method_match:
                method_name = method_match.group(1)
                if method_name in self.action_map:
                    action_part = method_name
                    action_args_str = method_match.group(2)
                    action_args = self._parse_args(action_args_str)
                    locator_parts = parts[1:-1]  # 跳过'page'和最后一个操作方法

        # 构建步骤
        if action_part:
            locator_str = f"page.{'.'.join(locator_parts)}" if locator_parts else ""
            if locator_str.endswith('.'):
                locator_str = locator_str[:-1]  # 移除末尾多余的点

            return self._create_step(
                action=action_part,
                locator=locator_str,
                args=action_args
            )

        # 如果找不到操作方法，尝试处理直接操作如 page.goto
        if len(parts) >= 2 and parts[0] == 'page':
            first_part = parts[1]
            method_match = re.match(r'^([a-zA-Z_][a-zA-Z0-9_]*)\((.*)\)$', first_part)
            if method_match:
                method_name = method_match.group(1)
                if method_name in self.action_map:
                    action_part = method_name
                    action_args_str = method_match.group(2)
                    action_args = self._parse_args(action_args_str)

                    return self._create_step(
                        action=action_part,
                        locator="",  # 直接操作不需要定位器
                        args=action_args
                    )

        return None

    def _extract_locator_from_expression(self, expr: str) -> str:
        """从表达式中提取定位器部分

        Args:
            expr: 表达式字符串

        Returns:
            定位器字符串
        """
        # 移除可能的括号
        expr = expr.strip()
        if expr.startswith('(') and expr.endswith(')'):
            expr = expr[1:-1].strip()

        # 如果表达式包含expect，移除expect部分
        if expr.startswith('expect('):
            # 找到匹配的括号
            paren_count = 0
            start = 6  # len('expect(')
            for i, char in enumerate(expr[start:], start):
                if char == '(':
                    paren_count += 1
                elif char == ')':
                    paren_count -= 1
                    if paren_count == -1:  # 找到匹配的右括号
                        expr = expr[start:i]
                        break

        return expr.strip()

    def _parse_args(self, args_str: str) -> List[str]:
        """解析参数字符串

        Args:
            args_str: 参数字符串

        Returns:
            参数列表
        """
        if not args_str or args_str.strip() == '':
            return []

        args = []
        current_arg = ''
        paren_count = 0
        in_quotes = False
        quote_char = None

        for char in args_str:
            if char in '"\'' and not in_quotes:
                in_quotes = True
                quote_char = char
                current_arg += char
            elif char == quote_char and in_quotes and (len(current_arg) == 0 or current_arg[-1] != '\\'):
                in_quotes = False
                quote_char = None
                current_arg += char
            elif char == '(' and not in_quotes:
                paren_count += 1
                current_arg += char
            elif char == ')' and not in_quotes:
                paren_count -= 1
                current_arg += char
            elif char == ',' and not in_quotes and paren_count == 0:
                args.append(current_arg.strip())
                current_arg = ''
            else:
                current_arg += char

        # 添加最后一个参数
        if current_arg.strip():
            args.append(current_arg.strip())

        # 清理参数（移除外层引号等）
        cleaned_args = []
        for arg in args:
            arg = arg.strip()
            # 如果参数被引号包围，移除外层引号
            if (arg.startswith('"') and arg.endswith('"')) or (arg.startswith("'") and arg.endswith("'")):
                if len(arg) > 1:
                    arg = arg[1:-1]
            cleaned_args.append(arg)

        return cleaned_args

    def _create_step(self, action: str, locator: str, args: List[str]) -> Dict:
        """创建步骤字典

        Args:
            action: 操作类型
            locator: 定位器表达式
            args: 操作参数

        Returns:
            步骤字典
        """
        # 映射操作
        mapped_action = self.action_map.get(action, action)

        # 验证操作是否在BasePage支持的方法内
        if mapped_action not in self.action_map.values():
            print(f"警告: 操作 '{mapped_action}' 不在BasePage支持的方法内，需要在BasePage中添加支持")

        # 确定附加参数
        argument = ''
        if args:
            if mapped_action in ['fill', 'select', 'press', 'contain_text', 'visible', 'not_visible']:
                # 这些操作的参数是附加参数
                argument = args[0] if len(args) > 0 else ''

        # 生成步骤描述
        step_desc = self._generate_step_description(mapped_action, locator, argument)

        return {
            'case_step_name': step_desc,
            'locator': locator,
            'action': mapped_action,
            'argument': argument,
            'original_action': action
        }

    def _generate_step_description(self, action: str, locator: str, argument: str) -> str:
        """生成步骤描述

        Args:
            action: 操作类型
            locator: 定位器
            argument: 附加参数

        Returns:
            步骤描述字符串
        """
        desc_map = {
            'goto': '导航到URL',
            'fill': '填写文本',
            'click': '点击元素',
            'check': '勾选复选框',
            'select': '选择选项',
            'clear': '清除文本',
            'press': '按下按键',
            'contain_text': '断言包含文本',
            'visible': '断言元素可见',
            'not_visible': '断言元素隐藏'
        }

        base_desc = desc_map.get(action, f"执行{action}操作")

        # 如果有定位器参数，可以添加更具体的描述
        if locator:
            # 简单的定位器描述提取
            locator_desc = locator
            if len(locator_desc) > 50:
                locator_desc = locator_desc[:50] + "..."
            base_desc += f" ({locator_desc})"

        # 如果有附加参数，也可以添加描述
        if argument and action in ['fill', 'select', 'press']:
            if len(argument) > 20:
                argument = argument[:20] + "..."
            base_desc += f" -> {argument}"

        return base_desc

    def generate_excel(self,
                       steps: List[Dict],
                       output_path: str,
                       case_title: str = "Generated Test Case",
                       screenshot_default: str = "N") -> None:
        """生成 Excel 测试用例

        Args:
            steps: 解析后的步骤列表
            output_path: 输出 Excel 文件路径
            case_title: 测试用例标题
            screenshot_default: 默认是否截图（Y/N）
        """
        # 准备数据
        excel_data = []
        for step in steps:
            row = [
                case_title,  # 案例标题
                step.get('case_step_name', ''),  # 案例步骤
                step.get('locator', ''),  # 定位
                step.get('action', ''),  # 操作
                step.get('argument', ''),  # 附加参数
                screenshot_default  # 是否截图
            ]
            excel_data.append(row)

        # 创建 DataFrame 并保存
        df = pd.DataFrame(excel_data, columns=self.excel_columns)
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Sheet1', index=False)

    def convert_file(self,
                     script_path: str,
                     output_path: str,
                     case_title: str = "Generated Test Case",
                     screenshot_default: str = "N") -> None:
        """转换 Codegen 脚本文件为 Excel

        Args:
            script_path: Codegen 脚本文件路径
            output_path: 输出 Excel 文件路径
            case_title: 测试用例标题
            screenshot_default: 默认是否截图（Y/N）
        """
        # 读取脚本文件
        script_content = Path(script_path).read_text(encoding='utf-8')

        # 解析脚本
        steps = self.parse_script(script_content)

        # 生成 Excel
        self.generate_excel(steps, output_path, case_title, screenshot_default)

    def convert_string(self,
                       script_content: str,
                       output_path: str,
                       case_title: str = "Generated Test Case",
                       screenshot_default: str = "N") -> None:
        """转换 Codegen 脚本字符串为 Excel

        Args:
            script_content: Codegen 脚本内容
            output_path: 输出 Excel 文件路径
            case_title: 测试用例标题
            screenshot_default: 默认是否截图（Y/N）
        """
        # 解析脚本
        steps = self.parse_script(script_content)

        # 生成 Excel
        self.generate_excel(steps, output_path, case_title, screenshot_default)
