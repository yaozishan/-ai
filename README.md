<<<<<<< HEAD
# 课考脱节 AI 助学平台

> 解决大学平时课程与考试难度不一致问题：用 AI 把往年真题难度对齐到课程知识点，生成贴近真实考试的模拟题，并配套知识点总结、B站课程推荐、错题集。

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
LLM_PROVIDER=deepseek           # deepseek / zhipu / openai
LLM_API_KEY=sk-xxx
LLM_MODEL=deepseek-chat
DATABASE_URL=sqlite:///./app.db # M1 默认


```

## 技术栈

-   前端：Next.js 14 + TypeScript + Tailwind + shadcn/ui
-   后端：FastAPI + SQLAlchemy 2.0 + SQLite(M1)/PostgreSQL+pgvector(M2)
-   AI：DeepSeek-V3 出题 + 智谱 GLM-4 总结，LiteLLM 统一接口
-   爬虫/B站：Scrapy + B 站公开搜索 API

详见 `设计方案.md`。
=======
# -ai
ai期末大作业
>>>>>>> ddb80387c04af46404fb5d1e2312e292138738b2
