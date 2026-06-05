# 📋 待办事项管理系统 — 软件测试项目

> **一个完整的软件测试实战项目，适合作为测试岗位求职的作品展示。**

---

## 🎯 项目简介

本项目包含一个**待办事项管理系统（Todo App）**和**完整的测试套件**，覆盖软件测试全流程：

- ✅ 功能测试用例设计（108条）
- ✅ Selenium UI自动化测试（15+条）
- ✅ API接口自动化测试（20+条）
- ✅ 缺陷管理与报告（15个缺陷）
- ✅ 安全测试（SQL注入/XSS）
- ✅ 浏览器兼容性测试

---

## 🏗 项目结构

```
TestingProject/
├── app/                          # 被测系统（Flask Web应用）
│   ├── app.py                    # Flask后端（6个API接口）
│   ├── templates/index.html      # 前端页面（HTML+JS）
│   └── static/style.css          # 样式文件
├── test_docs/                    # 测试文档
│   ├── 测试用例.md               # 108条功能测试用例
│   ├── 缺陷报告.md               # 15个缺陷记录
│   └── 测试总结报告.md           # 测试总结与结论
├── automation/                   # 自动化测试脚本
│   ├── conftest.py               # pytest配置文件
│   ├── test_ui.py                # Selenium UI自动化测试
│   └── test_api.py               # API接口自动化测试
├── requirements.txt              # Python依赖
└── README.md                     # 本文件
```

---

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 启动被测系统
```bash
cd app
python app.py
# 访问 http://127.0.0.1:5000
```

### 3. 运行自动化测试
```bash
# API接口测试（不需要浏览器）
cd automation
pytest test_api.py -v

# UI自动化测试（需要Chrome浏览器）
pytest test_ui.py -v

# 运行全部测试
pytest -v
```

---

## 📊 测试成果

| 指标 | 数据 |
|------|------|
| 功能测试用例 | **108 条** |
| UI自动化脚本 | **15+ 条** |
| API自动化脚本 | **20+ 条** |
| 发现缺陷数 | **15 个**（含1个安全漏洞） |
| 测试通过率 | **88.9%** |

---

## 🛠 技术栈

| 层次 | 技术 |
|------|------|
| 被测系统 | Python Flask + SQLite + HTML/JS |
| 功能测试 | 等价类划分 / 边界值分析 / 错误推测法 |
| UI自动化 | Selenium WebDriver + pytest |
| API测试 | requests + pytest |
| 缺陷管理 | Markdown结构化缺陷报告 |

---

## 👤 关于作者

**钟锦** — 大数据专业应届生，自学软件测试理论与实践，独立完成本项目。

**求职方向**：软件测试工程师 / 功能测试 / QA

---

*本项目仅供学习与求职展示使用。*
