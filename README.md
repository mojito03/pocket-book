# 后端口袋书

Django 渲染的中文后端复习手册。左侧树状目录切换文章，右侧从 Markdown 二、三级标题生成本文目录。手机使用抽屉导航和折叠的本文目录。页面提供关键字搜索、上一篇与下一篇、收藏、学习进度、深色模式和复制链接。

![桌面阅读页](docs/desktop.png)

[查看手机阅读页](docs/mobile.png)

## 首次启动

已用 Python 3.12、Node.js 24 和本机 Chrome 测试。已包含编译后的 CSS，只阅读、编辑内容和启动服务时可以只装 Python。以下命令都在包含 manage.py 的目录执行。

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_notes
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_notes
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

- [阅读首页](http://127.0.0.1:8000/) 打开后台指定的知识点，未指定或不可用时显示目录中第一篇已发布文章。通过右上角复制链接可得到文章的固定地址。
- [管理后台](http://127.0.0.1:8000/admin/) 使用自己创建的账号登录。项目不附带账号或预设密码。
- `seed_notes` 可选，仅在没有任何分类时导入 10 类、20 篇示例。准备从空白手册开始时跳过该命令。如果已经有本地数据库，先备份，迁移会沿用原数据。
- 首次迁移文件已附带。修改 models.py 后才需要运行 `python manage.py makemigrations handbook`，检查新迁移再运行 `python manage.py migrate`。日常编辑文章无需迁移。
- 下文的 `python` 指已激活虚拟环境中的解释器。在 Windows 上也可以继续使用 `.\.venv\Scripts\python.exe`。

## 设置默认起始页

在后台的“知识点”列表查看 ID，进入[默认起始页](http://127.0.0.1:8000/admin/handbook/homepage/)，在“默认知识点 ID”栏填写数字并保存。例如希望首页展示 `/notes/23/`，填 `23` 即可。

设置对所有读者生效，首页地址保持 `/`。留空、编号不存在或目标未发布时，按目录顺序展示第一篇已发布的文章。没有已发布文章时显示空库引导。直接访问文章链接仍显示对应文章，浏览其他文章不会修改这项设置。

## 维护内容

1. 登录后台，从“分类”新增根分类，上级分类留空。设置上级即可建立子目录，可选择图标。分类名在同一级内唯一，不能把自身或后代选作上级。
2. 从“知识点”新增笔记，填写标题、分类和 Markdown 正文。标签用中文或英文逗号分隔。取消“发布”即可保存草稿，草稿不会出现在前台、搜索结果或公开详情页中。
3. 同级分类和同一分类内的文章分别按顺序升序排列，同序按 ID 排序。先显示该分类直属文章，再显示下级目录。空分类会自动隐藏。后台列表可以搜索、筛选和直接调整顺序。
4. 改名、移动、编辑知识点不会改变文章地址。登录且有修改权限时，阅读页上方会显示铅笔入口。删除分类前先移走或删除其子分类和文章。删除文章会移除数据库中的正文，请先备份。

正文从二级标题开始写，标题栏已生成一级标题。表格、引用、列表、图片及标明语言的代码块都可使用。渲染后会过滤脚本、事件属性和不允许的链接协议。图片使用可访问的 URL，未配置上传服务。

````markdown
## 什么是缓存击穿

热点键失效时，大量请求同时回源。

### 如何缓解

- 合并相同键的回源请求
- 提前刷新热点数据

> 复习时说明锁超时和刷新失败如何处理。

```python
def cache_key(user_id):
    return f"profile:{user_id}"
```
````

## 路由与存储

| 地址 | 功能 |
| --- | --- |
| `/` | 默认起始页、第一篇公开笔记或空库引导 |
| `/admin/handbook/homepage/` | 修改全站默认起始页 |
| `/notes/<id>/` | 公开知识点，未发布或不存在时返回 404 |
| `/search/?q=Redis` | GET 查询标题、正文、标签和直属分类，最多返回 50 条匹配的标题、链接与分类 |
| `/admin/handbook/category/` | 分类列表及增删改查 |
| `/admin/handbook/note/` | 知识点列表及增删改查 |

写入操作使用 Django Admin 的账号、模型权限和 CSRF 校验。没有开放匿名写入或独立的 REST 写接口。公开阅读页不要求登录，私密手册需要在入口另加访问控制。收藏、主题和掌握进度保存在浏览器 localStorage，按站点和文章编号记录，清除站点数据后重置，不跨设备同步。

## 目录与关键代码

```text
pocket-book/
├── .gitignore
├── README.md
├── manage.py
├── requirements.txt
├── package.json
├── package-lock.json
├── config/
│   ├── __init__.py
│   ├── settings.py             # 数据库、中文、时区及生产配置
│   ├── urls.py                 # 阅读、搜索、管理路由
│   ├── asgi.py
│   └── wsgi.py
├── assets/
│   └── main.css                # Tailwind、DaisyUI 入口及阅读排版
├── handbook/
│   ├── __init__.py
│   ├── apps.py
│   ├── models.py               # 分类自关联、循环校验、知识点及删除保护
│   ├── admin.py                # 分类与知识点的后台表单、列表和筛选
│   ├── markdown.py             # 渲染、语法高亮、HTML 过滤和目录提取
│   ├── views.py                # 构建目录树、文章切换、搜索
│   ├── samples.json
│   ├── tests.py
│   ├── management/
│   │   ├── __init__.py
│   │   └── commands/
│   │       ├── __init__.py
│   │       └── seed_notes.py
│   ├── migrations/
│   │   ├── __init__.py
│   │   ├── 0001_initial.py
│   │   └── 0002_homepage.py
│   ├── templates/handbook/
│   │   ├── read.html           # 阅读页、搜索和收藏弹窗
│   │   ├── tree.html           # 递归侧栏
│   │   ├── toc.html            # 本文目录
│   │   └── icons.html          # 内联 SVG 图标
│   └── static/handbook/
│       ├── app.css             # 已编译，修改源文件后重新构建
│       ├── book.svg
│       ├── hashmap.svg
│       └── reader.js           # 搜索、收藏、进度、主题与导航
├── tests/
│   └── reader.spec.js          # Chrome 桌面与手机视口测试
└── docs/
    ├── desktop.png
    └── mobile.png
```

运行时会另行生成 `db.sqlite3`、`staticfiles/` 等本地文件。源码包不含数据库、虚拟环境、依赖目录或密钥。

## 依赖、构建与测试

| 组件 | 用途 |
| --- | --- |
| Django 5.2.20、SQLite | 模型、迁移、模板、后台和默认持久化 |
| Markdown 3.11.5、Pygments 2.21.1、nh3 0.3.8 | Markdown、代码高亮、HTML 白名单过滤 |
| WhiteNoise 6.12.0、Waitress 3.0.2 | 静态文件与生产 WSGI 服务 |
| Tailwind CSS 4.3.5、@tailwindcss/cli 4.3.5、DaisyUI 5.8.3 | 样式构建与组件 |
| @playwright/test | 可选浏览器测试，使用本机 Chrome |

Python 直接和间接依赖见 requirements.txt，前端确切版本见 package-lock.json。更改模板中的工具类或 assets/main.css 后运行以下命令。

```bash
npm ci
npm run build
```

开发时可在第二个终端执行 `npm run dev` 监听样式。后台保存内容不需要构建。前端资源均在本地提供。

- `python manage.py test` 创建独立测试库，验证管理后台增删改查、目录层级、删除保护、草稿隔离、搜索、示例导入和 Markdown 过滤。
- `python manage.py makemigrations --check --dry-run` 检查模型与迁移是否一致。
- `npm test` 需要 npm 依赖、本机 Chrome 和运行在 127.0.0.1:8000 的示例站，使用未修改的示例标题。若已自定义内容，用独立的 SQLITE_PATH 创建测试库后再导入示例并启动。截图会写到 test-results/。

## 部署准备

适合个人或小团队单机部署。示例采用同机 HTTPS 反向代理、Waitress、WhiteNoise 和持久化 SQLite。上线前先备份数据库，并确保运行用户对数据库所在目录有写权限。静态文件目录应与数据库目录分开。

| 环境变量 | 说明 |
| --- | --- |
| DJANGO_DEBUG | 本地默认 1，生产必须设置为 0 |
| DJANGO_SECRET_KEY | 生产必填，在主机密钥管理中保存，重启沿用 |
| DJANGO_ALLOWED_HOSTS | 用英文逗号分隔域名，域名之间不加空格，不带协议 |
| SQLITE_PATH | 可选，默认项目根目录的 db.sqlite3。生产建议使用持久卷上的绝对路径 |
| HSTS_INCLUDE_SUBDOMAINS、HSTS_PRELOAD | 默认关闭，设为 1 才启用对应指令 |

一次性运行 `python -c "import secrets; print(secrets.token_urlsafe(64))"` 生成密钥，把输出持久保存到服务环境。项目使用系统环境变量，不自动读取 .env。以下为 Linux 部署示例，假设已安装 Python 依赖、已注入 DJANGO_SECRET_KEY，目录 /srv/pocket-book-data 已创建且可写。

```bash
export DJANGO_DEBUG=0
export DJANGO_ALLOWED_HOSTS=notes.example.com
export SQLITE_PATH=/srv/pocket-book-data/db.sqlite3
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
python manage.py check --deploy
waitress-serve --listen=127.0.0.1:8080 --url-scheme=https config.wsgi:application
```

创建管理员只需执行一次。已有数据时请让 SQLITE_PATH 指向已备份并迁移好的数据库。生产模式强制 HTTPS 和安全 Cookie，默认 HSTS 时长为 3600 秒。检查中的 security.W005 和 security.W021 分别提示未覆盖子域和未声明预加载。确认所有子域均能长期使用 HTTPS 后再评估子域设置。预加载需要单独评估和配置期限，默认不申请。

将域名解析到服务器，配置 TLS 证书和 HTTP 到 HTTPS 跳转。仅让 HTTPS 入口转发到上述本地端口，保留原始 Host。以下片段放到匹配域名的 Nginx HTTPS server 块。

```nginx
location / {
    proxy_set_header Host $host;
    proxy_pass http://127.0.0.1:8080;
}
```

用系统服务托管 Waitress 并设置启动目录、环境变量和重启策略。上线后检查首页、后台登录、搜索和 /static/handbook/app.css。定期使用 SQLite 在线备份或停服后备份数据库，并测试恢复。多实例或高并发写入时需要另行配置共享数据库。


# 数据集

## 本地导出

`dumpdata handbook` 包含默认起始页设置。只想同步分类和知识点、保留云端起始页时，将导出命令中的 `dumpdata handbook` 换成 `dumpdata handbook.category handbook.note`。

```python -X utf8 manage.py dumpdata handbook --indent 2 --output handbook_data.json```

云端文件没权限

```
chown 10001:10001 /data/handbook_data.json
chmod 600 /data/handbook_data.json
```

然后，云端导入数据

```
/app/entrypoint.sh python manage.py loaddata /data/handbook_data.json
```

## 云端备份

云端数据库位于：/data/db.sqlite3

```
/app/entrypoint.sh python -X utf8 manage.py dumpdata handbook --indent 2 --output /data/handbook_backup_$(date +%Y%m%d_%H%M%S).json
```

这样就能

```
/data/
├── db.sqlite3
├── handbook_backup_20261229_100000.json
├── handbook_backup_20261230_153000.json
└── handbook_backup_20261231_180000.json
```

