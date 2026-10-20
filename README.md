# LoRa 温湿度实时监测系统

这是上海交通大学《工程创新 2》课程的后端作业项目。项目基于 Django、Django Channels 与 WebSocket，实现通过 LoRa 网关接收温度、湿度数据，并将数据实时推送到网页端进行可视化展示。

## 功能特性

- 提供温湿度实时监测页面
- 接收 LoRa 网关或其他设备提交的温度、湿度数据
- 通过 Django Channels 的 WebSocket 将数据实时广播给在线客户端
- 使用 Chart.js 绘制最近一段时间的温湿度变化曲线
- 支持 HTTP 数据上报接口和 WebSocket 实时订阅
- 使用 SQLite 作为 Django 默认数据库

## 技术栈

- **Python**
- **Django**：Web 后端框架
- **Django Channels**：提供 WebSocket 和异步通信能力
- **Daphne**：ASGI 服务器
- **SQLite**：默认数据库
- **HTML / CSS / JavaScript**：前端页面
- **Chart.js**：温湿度数据可视化
- **LoRa**：传感器数据通信链路

## 项目结构

```text
.
├── LORA/
│   ├── asgi.py              # ASGI 应用入口，配置 HTTP 和 WebSocket 路由
│   ├── settings.py          # Django 项目配置
│   ├── urls.py              # HTTP 路由配置
│   └── wsgi.py              # WSGI 配置
├── myapp/
│   ├── consumers.py         # WebSocket 消费者
│   ├── models.py            # 数据模型
│   ├── routing.py           # WebSocket 路由
│   ├── views.py             # 页面和数据上报接口
│   └── templates/
│       └── index.html       # 温湿度实时监测页面
├── db.sqlite3               # SQLite 数据库
├── manage.py                 # Django 命令行工具
└── README.md
```

## 数据流说明

```text
温湿度传感器
    │
    │ LoRa
    ▼
LoRa 网关 / 数据转发程序
    │
    │ HTTP POST
    ▼
Django 后端 /post_data/
    │
    │ Channel Layer 广播
    ▼
WebSocket 客户端 /ws/sensors/
    │
    ▼
实时监测页面
```

后端接收到数据后，会将 `temperature` 和 `humidity` 字段发送到 `sensor_data` Channel Layer 群组，所有已连接的 WebSocket 客户端都会收到最新数据。

## 环境要求

建议使用以下环境运行项目：

- Python 3.10 或更高版本
- pip
- LoRa 网关或能够模拟数据上报的设备

## 安装与运行

### 1. 克隆仓库

```bash
git clone https://github.com/lin06121/-2-djiango_project.git
cd -2-djiango_project
```

### 2. 创建并激活虚拟环境（推荐）

Windows：

```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux / macOS：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. 安装依赖

```bash
pip install django channels daphne
```

### 4. 初始化数据库

```bash
python manage.py migrate
```

### 5. 启动开发服务器

由于项目使用 ASGI 和 WebSocket，建议使用 Daphne 启动：

```bash
daphne -b 0.0.0.0 -p 8000 LORA.asgi:application
```

启动后访问：

```text
http://127.0.0.1:8000/
```

也可以使用 Django 开发服务器启动 HTTP 服务进行基础测试：

```bash
python manage.py runserver
```

但在进行 WebSocket 功能测试时，建议优先使用 Daphne。

## 接口说明

### 监测页面

```text
GET /
```

返回温湿度实时监测页面。

### 温湿度数据上报

```text
POST /post_data/
Content-Type: application/json
```

请求示例：

```json
{
  "temperature": 25.6,
  "humidity": 61.2
}
```

成功响应示例：

```json
{
  "status": "ok",
  "data": {
    "temperature": 25.6,
    "humidity": 61.2
  }
}
```

使用 `curl` 模拟设备上报：

```bash
curl -X POST http://127.0.0.1:8000/post_data/ \
  -H "Content-Type: application/json" \
  -d '{"temperature": 25.6, "humidity": 61.2}'
```

### WebSocket 订阅

```text
ws://127.0.0.1:8000/ws/sensors/
```

连接成功后，客户端会接收到 JSON 格式的温湿度数据：

```json
{
  "temperature": 25.6,
  "humidity": 61.2
}
```

如果通过 HTTPS 部署，应使用 `wss://`：

```text
wss://your-domain.example/ws/sensors/
```

## 前端展示

打开首页后，页面会展示：

- 当前温度
- 当前湿度
- 最新一次读数
- 最近数据变化曲线
- WebSocket 连接状态

页面通过相对路径自动连接当前站点的 `/ws/sensors/` WebSocket 地址，因此通常不需要手动修改前端 IP 配置。

## 配置说明

当前项目适用于课程演示和本地开发，配置中使用了：

- SQLite 数据库
- 内存 Channel Layer
- `DEBUG = True`
- `ALLOWED_HOSTS = ['*']`

如果用于生产环境，建议：

1. 将 `SECRET_KEY` 放入环境变量，不要提交真实密钥。
2. 关闭 `DEBUG`。
3. 将 `ALLOWED_HOSTS` 修改为实际域名或服务器地址。
4. 使用 Redis 等持久化 Channel Layer 替代内存 Channel Layer。
5. 为数据上报接口增加身份认证、签名校验或访问令牌。
6. 使用 HTTPS 和 WSS 保护数据传输。

## 常见问题

### 页面显示“离线”或“已断开”

请确认：

- 服务端已通过 Daphne 或其他 ASGI 服务器启动。
- 浏览器访问地址和服务端端口一致。
- WebSocket 路径为 `/ws/sensors/`。
- 防火墙或反向代理没有阻止 WebSocket 升级请求。

### 上报接口返回 400

请检查请求体是否为合法 JSON，并且同时包含以下字段：

- `temperature`
- `humidity`

### 上报成功但页面没有更新

请确认浏览器已经连接 WebSocket，并检查服务端是否使用了正确的 ASGI 配置。开发环境中项目使用内存 Channel Layer，因此所有组件需要运行在同一个进程环境中才能正常广播消息。

## 课程项目说明

本项目用于演示 LoRa 传感器数据、Django 后端、WebSocket 实时通信与浏览器可视化之间的协同工作流程。
