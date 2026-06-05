"""
待办事项管理系统 — 被测系统（SUT）
一个简易的 Web 应用，用于演示软件测试全流程。
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
import os

app = Flask(__name__)
DATABASE = os.path.join(os.path.dirname(__file__), 'todo.db')


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT,
                status TEXT DEFAULT '待办',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')


@app.route('/')
def index():
    """主页 — 显示所有待办事项"""
    db = get_db()
    todos = db.execute('SELECT * FROM todos ORDER BY created_at DESC').fetchall()
    return render_template('index.html', todos=todos)


@app.route('/api/todos', methods=['GET'])
def get_todos():
    """API — 获取所有待办事项"""
    db = get_db()
    todos = db.execute('SELECT * FROM todos ORDER BY created_at DESC').fetchall()
    return jsonify([dict(row) for row in todos])


@app.route('/api/todos', methods=['POST'])
def add_todo():
    """API — 新增待办事项"""
    data = request.get_json()
    title = data.get('title', '').strip()
    content = data.get('content', '').strip()

    if not title:
        return jsonify({'error': '标题不能为空'}), 400
    if len(title) > 100:
        return jsonify({'error': '标题不能超过100字'}), 400

    db = get_db()
    cursor = db.execute(
        'INSERT INTO todos (title, content) VALUES (?, ?)',
        (title, content)
    )
    db.commit()
    return jsonify({'id': cursor.lastrowid, 'message': '添加成功'}), 201


@app.route('/api/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    """API — 更新待办事项"""
    data = request.get_json()
    db = get_db()
    todo = db.execute('SELECT * FROM todos WHERE id = ?', (todo_id,)).fetchone()
    if not todo:
        return jsonify({'error': '待办事项不存在'}), 404

    title = data.get('title', todo['title'])
    content = data.get('content', todo['content'])
    status = data.get('status', todo['status'])

    if status not in ('待办', '进行中', '已完成'):
        return jsonify({'error': '状态值非法'}), 400

    db.execute(
        'UPDATE todos SET title=?, content=?, status=? WHERE id=?',
        (title, content, status, todo_id)
    )
    db.commit()
    return jsonify({'message': '更新成功'})


@app.route('/api/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    """API — 删除待办事项"""
    db = get_db()
    todo = db.execute('SELECT * FROM todos WHERE id = ?', (todo_id,)).fetchone()
    if not todo:
        return jsonify({'error': '待办事项不存在'}), 404

    db.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
    db.commit()
    return jsonify({'message': '删除成功'})


@app.route('/api/todos/search', methods=['GET'])
def search_todos():
    """API — 搜索待办事项"""
    keyword = request.args.get('q', '')
    if not keyword:
        return jsonify({'error': '搜索关键词不能为空'}), 400

    db = get_db()
    results = db.execute(
        'SELECT * FROM todos WHERE title LIKE ? OR content LIKE ?',
        (f'%{keyword}%', f'%{keyword}%')
    ).fetchall()
    return jsonify([dict(row) for row in results])


if __name__ == '__main__':
    init_db()
    print('待办事项系统已启动: http://127.0.0.1:5000')
    app.run(debug=True, port=5000)
