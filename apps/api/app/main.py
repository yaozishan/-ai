"""FastAPI 入口。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import knowledge, questions, practice, recommend, analysis, uploads, variants, reports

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
    return {
        "status": "ok",
        "ai_enabled": bool(settings.llm_api_key),
        "provider": settings.llm_provider,
        "model": settings.llm_model,
        "vision_enabled": bool(settings.llm_api_key),
    }


app.include_router(knowledge.router, prefix="/api/knowledge", tags=["① 知识点总结"])
app.include_router(questions.router, prefix="/api/questions", tags=["② 真题&模拟题"])
app.include_router(recommend.router, prefix="/api/recommend", tags=["③ 推荐课程"])
app.include_router(practice.router, prefix="/api/practice", tags=["④ 错题集"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["★ 错题复盘"])
app.include_router(variants.router, prefix="/api/analysis", tags=["🔁 举一反三"])
app.include_router(uploads.router, prefix="/api/uploads", tags=["📸 拍照上传错题"])
app.include_router(reports.router, prefix="/api/reports", tags=["📊 学习报告"])
