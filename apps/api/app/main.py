"""FastAPI 入口。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import knowledge, questions, practice, recommend, analysis

app = FastAPI(title="错题复盘 AI 助手", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.include_router(knowledge.router, prefix="/api/knowledge", tags=["① 知识点总结"])
app.include_router(questions.router, prefix="/api/questions", tags=["② 真题&模拟题"])
app.include_router(recommend.router, prefix="/api/recommend", tags=["③ 推荐课程"])
app.include_router(practice.router, prefix="/api/practice", tags=["④ 错题集"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["★ 错题复盘"])
