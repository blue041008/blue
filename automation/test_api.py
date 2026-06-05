"""
待办事项系统 — API 接口自动化测试
使用 requests 库测试 RESTful API
"""

import pytest
import requests

BASE_URL = 'http://127.0.0.1:5000'


class TestGetTodos:
    """GET /api/todos — 获取待办列表"""

    def test_get_all_todos_returns_list(self):
        """TC-QRY-009: 返回JSON数组"""
        resp = requests.get(f'{BASE_URL}/api/todos')
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_get_todos_has_required_fields(self):
        """TC-QRY-013: 返回字段完整性"""
        # 先新增一条确保有数据
        requests.post(f'{BASE_URL}/api/todos', json={'title': '字段检查'})
        resp = requests.get(f'{BASE_URL}/api/todos')
        todos = resp.json()
        assert len(todos) > 0
        todo = todos[0]
        for field in ['id', 'title', 'content', 'status', 'created_at']:
            assert field in todo, f'缺少字段: {field}'


class TestAddTodo:
    """POST /api/todos — 新增待办"""

    def test_add_todo_success(self):
        """TC-ADD-001: 正常新增"""
        resp = requests.post(f'{BASE_URL}/api/todos', json={
            'title': '买菜',
            'content': '去超市'
        })
        assert resp.status_code == 201
        data = resp.json()
        assert 'id' in data
        assert data['message'] == '添加成功'

    def test_add_todo_empty_title(self):
        """TC-ADD-012: 标题为空"""
        resp = requests.post(f'{BASE_URL}/api/todos', json={'title': ''})
        assert resp.status_code == 400
        assert '标题不能为空' in resp.json()['error']

    def test_add_todo_missing_title_field(self):
        """TC-ADD-024: 缺少title字段"""
        resp = requests.post(f'{BASE_URL}/api/todos', json={})
        assert resp.status_code == 400

    def test_add_todo_title_too_long(self):
        """TC-ADD-010: 标题超过100字"""
        resp = requests.post(f'{BASE_URL}/api/todos', json={
            'title': '测' * 101
        })
        assert resp.status_code == 400
        assert '100' in resp.json()['error']

    def test_add_todo_title_exactly_100_chars(self):
        """TC-ADD-009: 标题恰好100字"""
        title = '测' * 100
        resp = requests.post(f'{BASE_URL}/api/todos', json={'title': title})
        assert resp.status_code == 201

    def test_add_todo_sql_injection(self):
        """TC-ADD-015: SQL注入防护"""
        resp = requests.post(f'{BASE_URL}/api/todos', json={
            'title': "'; DROP TABLE todos;--"
        })
        assert resp.status_code == 201  # 应该作为普通字符串安全存储
        # 验证系统仍然正常
        resp2 = requests.get(f'{BASE_URL}/api/todos')
        assert resp2.status_code == 200

    def test_add_todo_xss_protection(self):
        """TC-ADD-016: XSS防护"""
        resp = requests.post(f'{BASE_URL}/api/todos', json={
            'title': '<script>alert(1)</script>'
        })
        assert resp.status_code == 201
        # 存储在数据库中应保持原样
        todo_id = resp.json()['id']
        resp2 = requests.get(f'{BASE_URL}/api/todos')
        todos = resp2.json()
        found = [t for t in todos if t['id'] == todo_id]
        assert len(found) > 0


class TestUpdateTodo:
    """PUT /api/todos/<id> — 更新待办"""

    @pytest.fixture
    def todo_id(self):
        """创建一条测试数据"""
        resp = requests.post(f'{BASE_URL}/api/todos', json={'title': '待更新项'})
        return resp.json()['id']

    def test_update_status(self, todo_id):
        """TC-UPD-001: 更新状态"""
        resp = requests.put(f'{BASE_URL}/api/todos/{todo_id}', json={'status': '已完成'})
        assert resp.status_code == 200

    def test_update_not_exist(self):
        """TC-UPD-009: 更新不存在的ID"""
        resp = requests.put(f'{BASE_URL}/api/todos/99999', json={'status': '已完成'})
        assert resp.status_code == 404
        assert '不存在' in resp.json()['error']

    def test_update_invalid_status(self, todo_id):
        """TC-UPD-013: 非法状态值"""
        resp = requests.put(f'{BASE_URL}/api/todos/{todo_id}', json={'status': '已取消'})
        assert resp.status_code == 400
        assert '非法' in resp.json()['error']

    def test_update_title(self, todo_id):
        """TC-UPD-006: 更新标题"""
        resp = requests.put(f'{BASE_URL}/api/todos/{todo_id}', json={'title': '新标题'})
        assert resp.status_code == 200


class TestDeleteTodo:
    """DELETE /api/todos/<id> — 删除待办"""

    @pytest.fixture
    def todo_id(self):
        resp = requests.post(f'{BASE_URL}/api/todos', json={'title': '待删除项'})
        return resp.json()['id']

    def test_delete_success(self, todo_id):
        """TC-DEL-006: 成功删除"""
        resp = requests.delete(f'{BASE_URL}/api/todos/{todo_id}')
        assert resp.status_code == 200
        assert resp.json()['message'] == '删除成功'

    def test_delete_not_exist(self):
        """TC-DEL-007: 删除不存在的记录"""
        resp = requests.delete(f'{BASE_URL}/api/todos/99999')
        assert resp.status_code == 404
        assert '不存在' in resp.json()['error']

    def test_delete_twice(self, todo_id):
        """TC-DEL-008: 重复删除"""
        requests.delete(f'{BASE_URL}/api/todos/{todo_id}')
        resp = requests.delete(f'{BASE_URL}/api/todos/{todo_id}')
        assert resp.status_code == 404


class TestSearch:
    """GET /api/todos/search?q= — 搜索"""

    @pytest.fixture(autouse=True)
    def setup(self):
        requests.post(f'{BASE_URL}/api/todos', json={'title': '买菜清单'})
        requests.post(f'{BASE_URL}/api/todos', json={'title': '写代码'})

    def test_search_found(self):
        """TC-SCH-001: 精确搜索"""
        resp = requests.get(f'{BASE_URL}/api/todos/search?q=买菜')
        assert resp.status_code == 200
        results = resp.json()
        assert len(results) >= 1

    def test_search_no_match(self):
        """TC-SCH-004: 无匹配结果"""
        resp = requests.get(f'{BASE_URL}/api/todos/search?q=ZZZZZZ')
        assert resp.status_code == 200
        assert resp.json() == []

    def test_search_empty_keyword(self):
        """TC-SCH-006: 空关键词"""
        resp = requests.get(f'{BASE_URL}/api/todos/search?q=')
        assert resp.status_code == 400

    def test_search_no_param(self):
        """TC-SCH-015: 不带参数"""
        resp = requests.get(f'{BASE_URL}/api/todos/search')
        assert resp.status_code == 400


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
