
# 错题复盘 AI 助手

“聚焦错题复盘与针对性练习：用 AI 整理知识点，从真题生成模拟题，推荐 B 站课程，并自动归集错题。”

## 四大板块

1.  **知识点总结** — 课程总览/章节精讲/知识点卡片 + 重难点判定 + 解题技巧库
2.  **真题 & 模拟题** — 真题入库 + AI 难度对齐出题 + 模拟组卷
3.  **推荐课程** — B 站学习资源搜索 + 多维度排序推荐
4.  **错题集** — 错题归集 + 根因分析 + 艾宾浩斯巩固 + 个性化复习手册

## 快速开始（M1 骨架）

### 后端（FastAPI）

```bash
cd apps/api
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # 填入大模型 API key
python -m app.init_db           # 建表 + 示例数据
uvicorn app.main:app --reload   # http://localhost:8000/docs


```

M1 默认用 SQLite，开箱即用，无需装 Postgres。M2 起切换 pgvector。

### 前端（Next.js）

```bash
cd apps/web
npm install
npm run dev                     # http://localhost:3000


```

## 环境变量

后端 `apps/api/.env`（参考 `.env.example`）：

```
LLM_PROVIDER=zhipu              # zhipu（免费）/ deepseek / openai
LLM_API_KEY=                    # 智谱 bigmodel.cn 创建 Key，无需充值
LLM_MODEL=glm-4.6v-flash        # 免费视觉+文本模型，支持拍照识别
LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4
DATABASE_URL=sqlite:///./app.db # M1 默认


```

## 技术栈

-   前端：Next.js 14 + TypeScript + Tailwind + shadcn/ui
-   后端：FastAPI + SQLAlchemy 2.0 + SQLite(M1)/PostgreSQL+pgvector(M2)
-   AI：OpenAI 兼容接口（默认智谱免费 `glm-4.6v-flash` 视觉+文本，可切换 DeepSeek）
-   爬虫/B站：Scrapy + B 站公开搜索 API

详见 `设计方案.md`。




