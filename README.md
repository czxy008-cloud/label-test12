# 个人财务记账应用

一个基于 Flask + Vue3 的全栈个人财务记账应用。

## 技术栈

### 后端
- Python 3.8+
- Flask 3.0
- Flask-SQLAlchemy
- MySQL 5.7+
- PyMySQL

### 前端
- Vue 3
- Vue Router 4
- Pinia
- Axios
- ECharts
- Vite

## 项目结构

```
test12/
├── backend/                 # 后端 Flask 后端代码
│   ├── routes/            # API 路由
│   │   ├── __init__.py
│   │   ├── auth.py         # 认证相关 API
│   │   ├── categories.py   # 分类管理 API
│   │   └── transactions.py # 交易记录 API
│   ├── config.py         # 配置文件
│   ├── models.py         # 数据库模型
│   ├── run.py          # 应用入口
│   ├── requirements.txt
│   └── .env.example    # 环境变量示例
├── frontend/            # Vue3 前端代码
│   ├── src/
│   │   ├── api/        # API 接口封装
│   │   ├── layouts/    # 布局组件
│   │   ├── router/     # 路由配置
│   │   ├── stores/   # 状态管理
│   │   ├── styles/   # 全局样式
│   │   ├── views/    # 页面组件
│   │   ├── App.vue
│   │   └── main.js
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── database/
│   └── schema.sql     # 数据库 DDL 脚本
└── .gitignore
```

## 快速开始

### 1. 初始化数据库

```bash
# 登录 MySQL
mysql -u root -p

# 执行 DDL 脚本
source database/schema.sql
```

### 2. 后端设置

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# Windows 激活虚拟环境
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 复制环境变量配置
copy .env.example .env

# 修改 .env 中的数据库配置

# 启动后端服务
python run.py
```

后端服务将运行在 http://localhost:5000

### 3. 前端设置

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将运行在 http://localhost:5173

## 功能特性

- 用户注册/登录（Session 管理）
- 仪表盘：月度收支趋势图
- 交易录入：快速选择常用分类
- 历史记录：支持多条件筛选查询
- 分类管理：支持自定义分类

## API 接口

### 认证相关
- POST /api/auth/register - 用户注册
- POST /api/auth/login - 用户登录
- POST /api/auth/logout - 用户登出
- GET /api/auth/status - 登录状态检查

### 分类管理
- GET /api/categories - 获取分类列表
- POST /api/categories - 创建分类
- PUT /api/categories/:id - 更新分类
- DELETE /api/categories/:id - 删除分类

### 交易记录
- GET /api/transactions - 获取交易列表
- POST /api/transactions/:id - 获取交易详情
- POST /api/transactions - 创建交易
- PUT /api/transactions/:id - 更新交易
- DELETE /api/transactions/:id - 删除交易
- GET /api/transactions/summary - 获取收支汇总
- GET /api/transactions/monthly-trend - 获取月度趋势
- GET /api/transactions/category-stats - 获取分类统计
