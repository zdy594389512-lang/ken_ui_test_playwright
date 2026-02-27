# -*- coding: utf-8 -*-
"""
@author: Joe
@software: PyCharm
@file: allure_info_utils.py
@time: 2026-02-26 20:59
"""
import functools
import inspect
import sys
from pathlib import Path

from config import logger
from driver.base_page import BasePage


def create_allure_step_decorator():
    import allure

    def get_caller_info():
        import traceback
        stack = traceback.extract_stack()
        for frame in stack[:-2]:
            if frame.name == "do":
                filename = str(frame.filename)
                if "base_page" in filename or "gen_test_dynamic" in filename:
                    return True
        return False

    def allure_step_wrapper(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            is_called_by_do = get_caller_info()
            if not is_called_by_do:
                class_name = args[0].__class__.__name__ if args else "UnknownClass"
                method_name = func.__name__
                sig = inspect.signature(func)
                bound_args = sig.bind(*args, **kwargs)
                bound_args.apply_defaults()
                params = bound_args.arguments
                if "self" in params:
                    del params["self"]
                params_str = ", ".join([f"{k}={repr(v)}" for k, v in params.items()])
                if params_str:
                    step_info = f"{class_name}.{method_name}({params_str})"
                else:
                    step_info = f"{class_name}.{method_name}()"
                with allure.step(step_info):
                    return func(*args, **kwargs)
            else:
                return func(*args, **kwargs)

        return wrapper

    return allure_step_wrapper


def patch_class_methods(cls, allure_decorator):
    class_attrs = cls.__dict__
    for attr_name, attr in class_attrs.items():
        if attr_name.startswith("_"):
            continue
        if not callable(attr):
            continue
        base_attr = getattr(BasePage, attr_name, None)
        if base_attr is not None:
            continue
        if hasattr(attr, '_allure_step_decorated'):
            continue
        decorated_method = allure_decorator(attr)
        decorated_method._allure_step_decorated = True
        setattr(cls, attr_name, decorated_method)


def is_page_objects_module(module):
    module_name = getattr(module, '__name__', '')
    module_file = str(getattr(module, '__file__', ''))
    if 'page_objects' in module_name:
        return True
    if 'page_objects' in module_file:
        return True
    return False


def find_and_patch_basepage_subclasses(module, allure_decorator, patched_classes=None):
    if patched_classes is None:
        patched_classes = set()

    try:
        for name, obj in inspect.getmembers(module):
            if inspect.isclass(obj):
                if getattr(obj, '__module__', None) != getattr(module, '__name__', None):
                    continue

                if issubclass(obj, BasePage) and obj is not BasePage:
                    if obj not in patched_classes:
                        logger.info(f"为类 {obj.__name__} 添加allure步骤装饰器")
                        patch_class_methods(obj, allure_decorator)
                        patched_classes.add(obj)
            elif inspect.ismodule(obj):
                if is_page_objects_module(obj) and obj not in patched_classes:
                    find_and_patch_basepage_subclasses(obj, allure_decorator, patched_classes)
    except Exception as e:
        module_name = getattr(module, '__name__', str(module))
        logger.error(f"处理模块 {module_name} 时出错: {e}")


def monitor_page_object_methods(page_objects_dir):
    import importlib
    import importlib.util
    logger.info(f"监控page_objects目录: {page_objects_dir}")
    allure_decorator = create_allure_step_decorator()
    patched_classes = set()
    for module_name, module in list(sys.modules.items()):
        if is_page_objects_module(module):
            try:
                find_and_patch_basepage_subclasses(module, allure_decorator, patched_classes)
            except Exception as e:
                logger.error(f"处理已导入模块 {module_name} 时出错: {e}")

    def scan_and_import(directory, package_prefix="page_objects"):
        for item in Path(directory).iterdir():
            if item.is_file() and item.suffix == ".py" and item.name != "__init__.py":
                module_name = f"{package_prefix}.{item.stem}"
                if module_name in sys.modules:
                    continue
                try:
                    spec = importlib.util.spec_from_file_location(module_name, item)
                    module = importlib.util.module_from_spec(spec)
                    sys.modules[module_name] = module
                    spec.loader.exec_module(module)
                    find_and_patch_basepage_subclasses(module, allure_decorator, patched_classes)
                except Exception as e:
                    logger.error(f"导入并处理文件 {item} 时出错: {e}")
            elif item.is_dir() and item.name not in ["__pycache__", ".git", "venv", ".idea"]:
                new_prefix = f"{package_prefix}.{item.name}"
                scan_and_import(item, new_prefix)

    scan_and_import(Path(page_objects_dir))
    logger.info(f"共为 {len(patched_classes)} 个类添加了allure步骤装饰器")
