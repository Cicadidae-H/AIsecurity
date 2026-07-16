import requests                        # 发 HTTP 请求
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse, ParseResult

# ---------- 1. 获取用户输入 ----------
url = input("请输入网址: ")

# 如果用户没写协议头，自动补 https://
if not url.startswith("http://") and not url.startswith("https://"):
    url = "https://" + url

# 让用户输入 Cookie（DVWA 这类网站需要登录态，否则会被重定向到登录页）
cookie_str = input("请输入 Cookie（没有就直接回车）: ").strip()

# 构造请求头，模拟浏览器访问
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Cookie": cookie_str,                        # 把 Cookie 放进去，空字符串也不影响
}

# ---------- 2. 基础请求：先正常访问一次 ----------
print("\n===== 正常请求 =====")
resp = requests.get(url, headers=headers)
print("状态码:", resp.status_code)
print("响应长度:", len(resp.text), "字符")

# 简单判断是否被重定向到了登录页（登录页通常很短，且包含 login 字样）
if len(resp.text) < 500 and "login" in resp.text.lower():
    print("⚠ 警告：响应内容很短且包含 'login'，你可能没有登录，请提供有效的 Cookie！")

print("响应内容（前500个字符）:")
print(resp.text[:500])

# ---------- 3. SQL 注入检测 ----------
print("\n===== SQL 注入检测 =====")

# 把网址拆成各个部分：协议、域名、路径、参数、片段等
parsed = urlparse(url)

# 把查询参数解析成字典，比如 ?id=2&Submit=Submit → {"id": ["2"], "Submit": ["Submit"]}
params = parse_qs(parsed.query)

if not params:
    print("网址没有查询参数，跳过 SQL 注入检测。")
else:
    # 要检测的错误关键词
    error_keywords = ["SQL syntax", "mysql_fetch", "ORA-", "unclosed quotation mark"]

    for param_name in params:
        # ---- 测试1：把参数值替换成纯单引号 ----
        # 比如 id=2 变成 id='，因为直接把值换成单引号最容易触发 SQL 语法错误
        test_params = params.copy()
        test_params[param_name] = ["'"]          # 值直接换成一个单引号

        new_query = urlencode(test_params, doseq=True)
        new_parsed = ParseResult(
            scheme=parsed.scheme,
            netloc=parsed.netloc,
            path=parsed.path,
            params=parsed.params,
            query=new_query,
            fragment=parsed.fragment
        )
        test_url = urlunparse(new_parsed)

        print(f"\n[检测] 参数 '{param_name}' → 替换为单引号")
        print(f"       请求: {test_url}")

        try:
            test_resp = requests.get(test_url, headers=headers, timeout=10)
        except Exception as e:
            print(f"       请求失败: {e}")
            continue

        found = False
        for keyword in error_keywords:
            if keyword.lower() in test_resp.text.lower():
                print(f"       ⚠ 发现关键词: \"{keyword}\"")
                found = True

        if found:
            print(f"       ❌ 发现可能的 SQL 注入漏洞！（参数: {param_name}）")
        else:
            print(f"       ✓ 未发现异常")
    