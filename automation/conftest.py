import pytest
import os

# Selenium WebDriver 配置
HEADLESS = os.environ.get('HEADLESS', 'false').lower() == 'true'
BASE_URL = 'http://127.0.0.1:5000'
IMPLICIT_WAIT = 5  # 隐式等待秒数

# 测试用浏览器
BROWSER = 'chrome'  # 可选: chrome, firefox, edge
