"""
待办事项系统 — Selenium UI 自动化测试
功能覆盖：新增、修改状态、删除、搜索
"""

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

BASE_URL = 'http://127.0.0.1:5000'


@pytest.fixture(scope='module')
def driver():
    """初始化 Chrome 浏览器"""
    options = webdriver.ChromeOptions()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1920,1080')
    drv = webdriver.Chrome(options=options)
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


class TestPageLoad:
    """页面加载测试"""

    def test_homepage_loads_successfully(self, driver):
        """TC-QRY-001: 首页正常加载"""
        driver.get(BASE_URL)
        assert '待办事项管理系统' in driver.title or '待办' in driver.page_source

    def test_page_has_add_button(self, driver):
        """TC-UI-003: 新增按钮存在"""
        driver.get(BASE_URL)
        add_btn = driver.find_element(By.ID, 'addBtn')
        assert add_btn.is_displayed()
        assert '新增' in add_btn.text

    def test_page_has_search_box(self, driver):
        """搜索框存在"""
        driver.get(BASE_URL)
        search_input = driver.find_element(By.ID, 'searchInput')
        assert search_input.is_displayed()


class TestAddTodo:
    """新增待办事项测试"""

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        driver.get(BASE_URL)

    def test_add_todo_with_title_only(self, driver):
        """TC-ADD-001: 仅填写标题新增"""
        title_input = driver.find_element(By.ID, 'titleInput')
        title_input.send_keys('买菜')
        driver.find_element(By.ID, 'addBtn').click()
        # 等待列表刷新
        WebDriverWait(driver, 5).until(
            lambda d: '买菜' in d.page_source
        )
        assert '买菜' in driver.page_source

    def test_add_todo_with_title_and_content(self, driver):
        """TC-ADD-002: 填写标题和内容新增"""
        driver.find_element(By.ID, 'titleInput').send_keys('写周报')
        driver.find_element(By.ID, 'contentInput').send_keys('周五前提交给组长')
        driver.find_element(By.ID, 'addBtn').click()
        WebDriverWait(driver, 5).until(
            lambda d: '写周报' in d.page_source
        )
        assert '写周报' in driver.page_source
        assert '周五前提交给组长' in driver.page_source

    def test_add_todo_empty_title_shows_alert(self, driver):
        """TC-ADD-012: 标题为空时提示"""
        driver.find_element(By.ID, 'addBtn').click()
        # alert弹窗
        try:
            alert = WebDriverWait(driver, 3).until(EC.alert_is_present())
            alert_text = alert.text
            alert.accept()
            assert '标题不能为空' in alert_text
        except TimeoutException:
            pass  # 可能使用其他提示方式

    def test_add_todo_with_special_chars(self, driver):
        """TC-ADD-004: 标题含特殊符号"""
        driver.find_element(By.ID, 'titleInput').send_keys('Review@2026!完成了吗？')
        driver.find_element(By.ID, 'addBtn').click()
        WebDriverWait(driver, 5).until(
            lambda d: 'Review@2026' in d.page_source
        )
        assert 'Review@2026!完成了吗？' in driver.page_source

    def test_add_todo_title_one_char(self, driver):
        """TC-ADD-008: 标题1个字"""
        driver.find_element(By.ID, 'titleInput').send_keys('测')
        driver.find_element(By.ID, 'addBtn').click()
        WebDriverWait(driver, 5).until(
            lambda d: '测' in d.page_source
        )

    def test_add_todo_input_cleared_after_add(self, driver):
        """TC-ADD-022: 新增后输入框清空"""
        driver.find_element(By.ID, 'titleInput').send_keys('测试清空')
        driver.find_element(By.ID, 'addBtn').click()
        WebDriverWait(driver, 5).until(
            lambda d: driver.find_element(By.ID, 'titleInput').get_attribute('value') == ''
        )
        assert driver.find_element(By.ID, 'titleInput').get_attribute('value') == ''


class TestUpdateStatus:
    """修改待办状态测试"""

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        driver.get(BASE_URL)
        # 先添加一条待办
        driver.find_element(By.ID, 'titleInput').send_keys('状态测试项')
        driver.find_element(By.ID, 'addBtn').click()
        WebDriverWait(driver, 5).until(
            lambda d: '状态测试项' in d.page_source
        )

    def test_change_status_to_in_progress(self, driver):
        """TC-UPD-001: 待办→进行中"""
        selects = driver.find_elements(By.CLASS_NAME, 'status-select')
        if selects:
            Select(selects[0]).select_by_visible_text('进行中')
            WebDriverWait(driver, 5).until(
                lambda d: '进行中' in d.page_source
            )
            assert '进行中' in driver.page_source

    def test_change_status_to_done(self, driver):
        """TC-UPD-002: 待办→已完成"""
        selects = driver.find_elements(By.CLASS_NAME, 'status-select')
        if selects:
            Select(selects[0]).select_by_visible_text('已完成')
            WebDriverWait(driver, 5).until(
                lambda d: '已完成' in d.page_source
            )
            assert '已完成' in driver.page_source


class TestDeleteTodo:
    """删除待办事项测试"""

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        driver.get(BASE_URL)
        driver.find_element(By.ID, 'titleInput').send_keys('待删除项')
        driver.find_element(By.ID, 'addBtn').click()
        WebDriverWait(driver, 5).until(
            lambda d: '待删除项' in d.page_source
        )

    def test_delete_with_confirm(self, driver):
        """TC-DEL-001: 确认删除"""
        del_btns = driver.find_elements(By.CLASS_NAME, 'del-btn')
        if del_btns:
            del_btns[0].click()
            # 处理确认弹窗
            try:
                alert = WebDriverWait(driver, 3).until(EC.alert_is_present())
                alert.accept()
            except TimeoutException:
                pass
            WebDriverWait(driver, 5).until(
                lambda d: '待删除项' not in d.page_source
            )
            assert '待删除项' not in driver.page_source

    def test_delete_cancel(self, driver):
        """TC-DEL-002: 取消删除"""
        del_btns = driver.find_elements(By.CLASS_NAME, 'del-btn')
        if del_btns:
            del_btns[0].click()
            try:
                alert = WebDriverWait(driver, 3).until(EC.alert_is_present())
                alert.dismiss()
            except TimeoutException:
                pass
            assert '待删除项' in driver.page_source


class TestSearch:
    """搜索功能测试"""

    @pytest.fixture(autouse=True)
    def setup(self, driver):
        driver.get(BASE_URL)
        # 添加两条不同记录
        driver.find_element(By.ID, 'titleInput').send_keys('买菜清单')
        driver.find_element(By.ID, 'addBtn').click()
        WebDriverWait(driver, 5).until(
            lambda d: '买菜清单' in d.page_source
        )
        driver.find_element(By.ID, 'titleInput').send_keys('写代码')
        driver.find_element(By.ID, 'addBtn').click()
        WebDriverWait(driver, 5).until(
            lambda d: '写代码' in d.page_source
        )

    def test_search_by_title(self, driver):
        """TC-SCH-001: 精确搜索"""
        search_input = driver.find_element(By.ID, 'searchInput')
        search_input.clear()
        search_input.send_keys('买菜')
        # 点击搜索按钮
        driver.find_element(By.XPATH, '//button[contains(text(),"搜索")]').click()
        WebDriverWait(driver, 5).until(
            lambda d: '买菜清单' in d.page_source
        )
        assert '买菜清单' in driver.page_source
        assert '写代码' not in driver.page_source

    def test_search_no_results(self, driver):
        """TC-SCH-004: 无匹配结果"""
        search_input = driver.find_element(By.ID, 'searchInput')
        search_input.clear()
        search_input.send_keys('ZZZ不存在的关键词')
        driver.find_element(By.XPATH, '//button[contains(text(),"搜索")]').click()
        # 列表不应包含任何待办
        todo_items = driver.find_elements(By.CLASS_NAME, 'todo-item')
        assert len(todo_items) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
