# Python 语法速查（hot-radar 项目向）

> 目标：看得懂、写得出 W2 这种 30～100 行的 Python 脚本。
> 不追求写完整个 Python 语法；先复习项目真正会用到的部分。
> 会一点 Java 的话，可以重点看每节的“和 Java 不一样”。

## 1. 最小程序怎么运行

```python
# hello.py
def main():
    print("hello")

if __name__ == "__main__":
    main()
```

在 `hot-radar` 目录运行：

```powershell
.\.venv\Scripts\python.exe hello.py
```

- Python 用**缩进**表示代码块，通常 4 个空格；不用 Java 的 `{ }`。
- 每行末尾不用写 `;`。
- `#` 后面是注释。
- 打印用 `print(...)`，不是 `System.out.println(...)`。
- `if __name__ == "__main__":` 的意思是“只有直接运行这个文件，才执行 `main()`”。现在先照写即可。

## 2. 变量和类型

```python
name = "hot-radar"        # str，字符串
count = 3                 # int，整数
score = 3.5               # float，小数
ok = True                 # bool，只有 True / False（大写开头）
nothing = None            # None，类似 Java 的 null
```

**Python 不声明变量类型**；变量名可以指向任意类型的值：

```python
x = 1
x = "one"                 # 合法
print(type(x))            # <class 'str'>
```

**类型属于值，不属于变量名。** 代价是很多错误要到运行时才暴露。

常用类型：

| Python | 用途 | Java 里近似 |
|---|---|---|
| `str` | 字符串 | `String` |
| `int` | 整数 | `int` / `long` |
| `float` | 小数 | `double` |
| `bool` | `True` / `False` | `boolean` |
| `None` | 没有值 | `null` |
| `list` | 可变的有序列表 | `ArrayList` |
| `dict` | 键值对映射 | `HashMap` |
| `tuple` | 不可变的元组 | 没有直接对应 |

类型转换：

```python
int("3")       # 3
str(3)         # "3"
float("3.5")   # 3.5
```

## 3. 真假判断和 `if`

```python
if token:
    print("有 token")
elif count > 0:
    print("没有 token，但 count 大于 0")
else:
    print("其他情况")
```

- 条件后面要加 `:`。
- 逻辑运算写 `and`、`or`、`not`，不是 `&&`、`||`、`!`。
- 判断相等用 `==`，不等用 `!=`；Python 字符串比较内容直接用 `==`。
- 这些值当作条件时为假：`False`、`None`、`0`、`""`、`[]`、`{}`。其他多数为真。

所以：

```python
token = os.getenv("GITHUB_TOKEN")   # str 或 None
if token:                           # 非空字符串才为真
    ...
```

判断是不是 `None`，推荐写 `token is None` / `token is not None`。

## 4. 字符串 `str`

```python
s = "hello"
t = 'hello'               # 单双引号都可以

s.upper()                 # "HELLO"
s.lower()                 # "hello"
s.strip()                 # 去掉首尾空白
s.replace("l", "L")       # "heLLo"
s.split(",")              # 按逗号切成 list
"l" in s                  # True
len(s)                    # 5（是函数，不是 s.length()）
```

### f-string

```python
name = "MCP"
print(f"search: {name}")  # search: MCP
```

大括号里的变量会被替换成它的值。项目里的：

```python
headers["Authorization"] = f"Bearer {token}"
```

就是拼接出 `"Bearer 你的token"`。

### 引号嵌套

```python
query = '"MCP server" in:description created:2026-09-24..2026-12-24'
```

- 外层是单引号，内层双引号是字符串内容的一部分。
- GitHub 里给短语加双引号表示短语搜索，不是 Python 的字符串边界。

### 三引号

```python
sql = """
INSERT INTO items (source, title)
VALUES (?, ?)
"""
```

三个引号可以写多行字符串，适合放 SQL。

## 5. 列表 `list`

```python
nums = [1, 2, 3]

nums[0]        # 1，下标从 0 开始
nums[-1]       # 3，最后一个
len(nums)      # 3
nums.append(4) # 末尾添加
nums[0] = 10   # 修改
4 in nums      # True
nums[:2]       # [1, 2]，切片：从 0 到 2 之前
```

循环：

```python
for n in nums:
    print(n)

for i, n in enumerate(nums):
    print(i, n)          # 同时拿到下标和值

for i in range(3):
    print(i)             # 0、1、2，不包括 3
```

列表里可以装字典：

```python
data = {"items": [{"full_name": "a/b"}, {"full_name": "c/d"}]}

for repo in data["items"]:
    print(repo["full_name"])
```

列表推导式（先认识，不用急着写）：

```python
squares = [n * n for n in nums]
```

## 6. 字典 `dict`

字典存“键 → 值”：

```python
repo = {
    "full_name": "wrong-nebula/sculta",
    "stargazers_count": 37219,
    "description": "A 1.2 MB pure-Rust 3D modeling engine...",
}
```

操作：

```python
repo["full_name"]              # 取值；键不存在会报 KeyError
repo.get("description")        # 取值；键不存在返回 None
repo.get("language", "")       # 键不存在时用给定默认值
repo["score"] = 10             # 新增或修改
"score" in repo                # 是否有这个键
repo.keys()                    # 所有键
repo.values()                  # 所有值
repo.items()                   # 键值对
```

遍历：

```python
for key, value in repo.items():
    print(key, value)

for repo in data["items"]:
    print(repo.get("description"))
```

字典的嵌套：

```python
params = {
    "q": SEARCH_QUERY,
    "sort": "stars",
    "order": "desc",
    "per_page": 3,
    "page": 1,
}
```

`requests` 会把这个字典自动转换成 URL 查询参数。

## 7. 函数 `def`

```python
def add(a, b):
    return a + b

print(add(2, 3))      # 5
```

- 用 `def` 定义函数；不需要写返回类型和参数类型。
- 用 `return` 返回值；没有写 `return` 就返回 `None`。
- 函数能有默认参数：

```python
def fetch_page(keyword, page=1, per_page=100):
    ...
```

- 调用时可按名字传参，项目里的 `requests.get` 就用了这种写法：

```python
requests.get(API_URL, headers=headers, params=params, timeout=30)
```

以后写抓取逻辑时，每个函数只做一件事，例如：

```python
def fetch_page(keyword, page):
    ...

def normalize(repo):
    ...
```

## 8. 导入模块和虚拟环境

```python
import os
import sqlite3
import requests
from datetime import datetime
```

- `os.getenv(...)`：读环境变量。
- `requests.get(...)`：发 HTTP GET 请求。
- `sqlite3.connect(...)`：连接 SQLite 数据库。
- `datetime.fromisoformat(...)`：解析 ISO 时间字符串。

`import` 后面的名字通常是**模块名**；用 `模块名.函数名(...)` 调用，不是把整个库复制进内存。

项目里统一使用虚拟环境里的解释器：

```powershell
.\.venv\Scripts\python.exe 你的脚本.py
```

第三方库先写进 `requirements.txt`，安装用：

```powershell
.\.venv\Scripts\python.exe -m pip install requests
```

## 9. `requests` 和 JSON

```python
response = requests.get(API_URL, headers=headers, params=params, timeout=30)

response.status_code                 # 200、403、404...
response.headers.get("X-RateLimit-Remaining")
response.text                        # 响应正文的原始文本
data = response.json()               # 把 JSON 转成 Python 的 dict / list
```

- `requests.get(...)` 返回的是 **Response 对象**；正文还在里面，要用 `.text` 或 `.json()` 取。
- GitHub 的 JSON 对象会变成 Python 的 `dict`；JSON 数组变成 `list`。
- JSON 的 `null` 变成 `None`，`true/false` 变成 `True/False`。
- 状态码不是 200 时，`requests` 默认不会自动抛异常，要自己判断。
- `timeout=30` 表示最多等 30 秒。

## 10. 异常与报错

```python
try:
    data = response.json()
except ValueError as exc:
    print("返回内容不是 JSON:", exc)
```

- `try` 里放可能失败的代码；`except` 捕获指定异常。
- `raise SystemExit(1)`：立即结束程序，并给一个非零退出码。
- `requests.RequestException` 是 `requests` 常见错误的基类。

常见错误：

| 报错 | 常见原因 |
|---|---|
| `NameError` | 变量名拼错，或还没赋值 |
| `KeyError` | 字典里没有这个键 |
| `IndexError` | 列表越界 |
| `TypeError` | 把类型用错，比如 `"3" + 3` |
| `ModuleNotFoundError` | 用错解释器，或没安装库 |
| `IndentationError` | 缩进不一致 |
| `requests.exceptions.Timeout` | 请求超时 |

## 11. SQLite 会用到的最少 Python

```python
import sqlite3

conn = sqlite3.connect("data/hot_radar.db")

conn.execute(
    "INSERT INTO items (source, source_id) VALUES (?, ?)",
    ("github", "123"),
)
conn.commit()

rows = conn.execute(
    "SELECT title, score FROM items WHERE source = ?",
    ("github",),
).fetchall()

conn.close()
```

- SQL 里的 `?` 是占位符，真正的值放进第二个参数的**元组**里。
- 这样不用字符串拼接 SQL，能正确处理引号等特殊字符。
- 增删改后记得 `conn.commit()`。
- `fetchone()` 取一行，`fetchall()` 取全部行。
- SQL 本身在 `w2_tutorial.md` 里查，不用在这份语法表里全背。

## 12. 回头看 `github_probe.py`

```python
token = os.getenv("GITHUB_TOKEN")
if token:
    headers["Authorization"] = f"Bearer {token}"

response = requests.get(API_URL, headers=headers, params=params, timeout=30)

if response.status_code != 200:
    print("message:", response.text[:500])
    raise SystemExit(1)

data = response.json()
for repo in data["items"]:
    print(repo["full_name"], "|", repo["created_at"], "|",
          repo["stargazers_count"], "|", repo.get("description"))
```

读法：

1. 从环境变量取 token；有就放进 `headers["Authorization"]`。
2. 发 GET；得到 Response 对象。
3. 不是 200 就打印错误并结束。
4. `.json()` 得到字典 `data`。
5. `data["items"]` 是列表，逐个拿出字典 `repo`。
6. 用 `repo["字段"]` 取需要的值，打印出来。

## 13. Java → Python 对照

| Java | Python |
|---|---|
| `System.out.println(x);` | `print(x)` |
| `String s = "a";` | `s = "a"` |
| `boolean ok = true;` | `ok = True` |
| `null` | `None` |
| `&&` / `\|\|` / `!` | `and` / `or` / `not` |
| `s.equals(t)` | `s == t` |
| `s.length()` | `len(s)` |
| `arr.length` | `len(arr)` |
| `ArrayList` | `list` |
| `HashMap` | `dict` |
| `map.getOrDefault(k, 0)` | `d.get(k, 0)` |
| `for (int i = 0; i < n; i++)` | `for i in range(n):` |
| `for (X x : xs)` | `for x in xs:` |

## 14. 自测：能答出来再写第 1 关

1. `x = 3; x = "a"` 在 Python 里合法吗？为什么？
2. `"hello".length()` 对吗？不对该写什么？
3. `repo["x"]` 和 `repo.get("x")` 的差别？
4. `for i in range(3): print(i)` 打印什么？
5. `f"Bearer {token}"` 里的 `{token}` 会被替换成什么？
6. `response = requests.get(...)` 之后，正文为什么不能直接当字典用？要先做什么？
7. `if token:` 什么时候为假？

能用自己的话回答，就可以回来看 SQLite 和脚本。
