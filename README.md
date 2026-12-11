# 食品成分智能筛选与导购平台

> Smart Ingredient Guide — 基于 RAG 与大语言模型的智能食品导购平台

一个前后端分离的食品电商平台，在传统购物流程之上，融入 **RAG 混合检索**、**AI 营养解读**、**过敏原预警** 与 **个性化推荐**，帮助消费者看懂配料表、避开过敏原、做出更健康的选购决策。

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🔍 **RAG 混合检索** | 向量检索（ChromaDB + BGE-M3）与 BM25 关键词检索双路召回，RRF 倒数排名融合 |
| 🤖 **AI 智能分析** | 接入 DeepSeek 大模型，提供营养解读、食品对比、个性化推荐 |
| ⚠️ **过敏原预警** | 结合用户健康档案自动标注过敏风险，并溯源过敏原来源 |
| 🛒 **完整电商闭环** | 购物车 → 下单 → 支付 → 订单状态流转 |
| 👥 **双角色权限** | 管理员（食品/订单/员工管理）与普通用户（购物/健康档案） |

## 🛠 技术栈

**后端**

| 类别 | 技术 |
|------|------|
| Web 框架 | FastAPI |
| ORM | SQLAlchemy 2.0 |
| 认证 | JWT + bcrypt |
| 向量数据库 | ChromaDB |
| 大模型 | DeepSeek API（支持 Mock 降级） |
| 嵌入模型 | bge-m3 |
| 数据校验 | Pydantic v2 |

**前端**

| 类别 | 技术 |
|------|------|
| UI 框架 | React 18 |
| 组件库 | Ant Design 5 |
| 路由 | React Router 6 |
| 构建 | Vite + TypeScript |

**基础设施**：SQLite / MySQL、Redis、MinIO、Docker Compose

## 📁 项目结构

```
├── backend/                # FastAPI 后端
│   ├── app/
│   │   ├── routers/        # API 路由（users/foods/search/ai/compare/cart/orders）
│   │   ├── services/       # 业务服务（RAG/向量检索/Embedding/LLM）
│   │   ├── models.py       # SQLAlchemy 数据模型
│   │   ├── schemas.py      # Pydantic 数据校验
│   │   ├── auth.py         # JWT 认证
│   │   └── main.py         # 应用入口
│   ├── static/             # 食品图片资源
│   └── tests/              # pytest 测试
├── frontend/               # React 前端
│   └── src/
│       ├── pages/          # 页面组件
│       ├── components/     # 公共组件
│       └── contexts/       # 全局状态
├── scripts/                # 种子数据与向量库初始化脚本
├── docker-compose.yml      # Docker 编排
└── 项目汇报文档.md          # 项目汇报文档
```

## 🚀 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+

### 1. 启动后端

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env          # 按需修改配置
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API 文档：http://localhost:8000/docs

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问前端：http://localhost:5173

### 3. 初始化数据

```bash
cd scripts
pip install -r requirements.txt
python seed_sample_data.py    # 导入食品样本数据
python init_chroma.py         # 初始化向量库
```

### 4. Docker 一键部署（可选）

```bash
docker-compose up -d
```

## ⚙️ 环境配置

在 `backend/.env` 中配置（参考 `.env.example`）：

```env
DATABASE_URL=sqlite:///./food_guide.db          # 本地开发用 SQLite；Docker 用 MySQL
LLM_API_KEY=your-api-key-here                   # DeepSeek API Key（不配置则自动降级为 Mock 模式）
LLM_API_BASE=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
JWT_SECRET_KEY=your-secret-key                  # 生产环境务必修改
```

> 💡 **Mock 降级**：未配置 `LLM_API_KEY` 时，AI 分析功能会自动切换到本地规则生成，核心流程不受影响。

## 📸 界面预览

| 首页与个性化推荐 | 语义搜索 |
|:---:|:---:|
| ![首页](docs/screenshots/01-home.png) | ![搜索](docs/screenshots/03-search.png) |
| **食品详情与营养表** | **AI 营养解读** |
| ![详情](docs/screenshots/02-detail.png) | ![AI 解读](docs/screenshots/06-ai-analysis.png) |
| **多食品营养对比** | **订单管理** |
| ![对比](docs/screenshots/07-compare.png) | ![订单](docs/screenshots/04-orders.png) |

<details>
<summary>后台食品管理</summary>

![食品管理](docs/screenshots/05-admin-foods.png)

</details>

## 👤 演示账号

账号使用**手机号**登录，由 `scripts/seed_sample_data.py` 初始化：

| 角色 | 账号（手机号） | 密码 | 权限 |
|------|----------------|------|------|
| 管理员 | 13900139000 | admin123 | 食品管理、订单管理、员工管理 |
| 普通用户 | 13800138000 | 123456 | 购物、健康档案、个性化推荐 |

## 🔍 检索链路（RRF 混合召回）

```
用户 query
   ├─ 向量召回：ChromaDB + BGE-M3，取 top 2k
   └─ BM25 召回：中文「单字 + 相邻二元组」切分，索引按语料签名缓存
        ↓
   RRF 融合：score(d) = Σ w_i / (k + rank_i(d))，k = 60，向量 0.7 / BM25 0.3
        ↓
   元数据硬过滤（过敏原 / 品类）→ 按健康档案个性化降权
        ↓
   LLM 生成（DeepSeek）；生成前再拦截一次过敏原，未配置 Key 时降级为本地规则
```

采用 RRF 而不是分数加权求和，是因为余弦相似度落在 0~1、BM25 分数无上界，
直接按分数加权需要归一化，而"除以批次最大值"的归一化会被单条异常高分带偏；
RRF 只用排名，天然规避尺度问题。

## 🧪 测试

```bash
cd backend
python -m pytest tests -q
```

覆盖用户注册/登录、商品、购物车、订单与检索链路（`tests/` 下 5 个测试文件，53 个用例）。
其中 `tests/test_integration.py` 需要后端已在 `http://localhost:8000` 运行。
