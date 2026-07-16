# AIsecurity 🔍

> 一个轻量级的 SQL 注入漏洞扫描器，自动检测网页 URL 参数的注入风险。

[![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## ✨ 功能介绍

- 🌐 对目标网址发送 HTTP GET 请求，查看状态码和响应内容
- 🔍 自动解析 URL 查询参数，逐个替换为单引号进行注入测试
- 🚨 检测响应中的 SQL 错误关键词，判断是否存在注入漏洞
- 🍪 支持自定义 Cookie，方便测试需要登录的网站（如 DVWA）

## 📦 安装依赖

```bash
pip install requests

唯一的外部依赖是 requests 库。urllib.parse 是 Python 标准库，无需额外安装。

🚀 使用方法

python Scanner.py

程序会依次询问：

┌─────────────────┬───────────────────────────────────────────┐
│      提示       │                   说明                    │
├─────────────────┼───────────────────────────────────────────┤
│ 请输入网址:     │ 输入目标 URL（可带或不带 http://）        │
├─────────────────┼───────────────────────────────────────────┤
│ 请输入 Cookie:  │ 需要登录的网站粘贴 Cookie，不需要直接回车 │
└─────────────────┴───────────────────────────────────────────┘

🧪 工作原理

用户输入 URL（例：http://example.com/search?id=1&page=2）
↓
解析查询参数 → {"id": "1", "page": "2"}
↓
遍历每个参数，把值替换成单引号 '
↓
发送改造后的请求（如 ?id='&page=2）
↓
在响应中搜索 SQL 错误关键词：
• SQL syntax      → MySQL 语法错误
• mysql_fetch     → PHP MySQL 函数报错
• ORA-            → Oracle 数据库错误
• unclosed quotation mark → SQL Server 未闭合引号
↓
找到 → ❌ 报告漏洞 | 没找到 → ✓ 未发现异常

📝 示例

请输入网址: http://testphp.vulnweb.com/listproducts.php?cat=1
请输入 Cookie（没有就直接回车）:

===== 正常请求 =====
状态码: 200
响应长度: 5432 字符

===== SQL 注入检测 =====

[检测] 参数 'cat' → 替换为单引号
请求: http://testphp.vulnweb.com/listproducts.php?cat=%27
⚠ 发现关键词: "SQL syntax"
❌ 发现可能的 SQL 注入漏洞！（参数: cat）

⚠️  注意事项

- 仅用于授权测试：只在你拥有权限的网站（如本地 DVWA、testphp.vulnweb.com 等公开测试平台）上使用
- 结果仅供参考：检测到关键词不一定 100% 可被利用，需手动验证
- 依赖登录态：需要认证的网站务必填写有效 Cookie，否则会被重定向到登录页
- 请求频率：目前是逐参数单次测试，不会对目标造成压力

📄 许可协议

MIT License

---