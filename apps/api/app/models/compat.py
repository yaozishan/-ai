"""JSON 类型兼容层：SQLite 用 JSON，PostgreSQL 用 JSONB。"""
from sqlalchemy import JSON
from sqlalchemy.types import TypeDecorator


class JSONType(TypeDecorator):
    """跨数据库 JSON 类型。"""
    impl = JSON
    cache_ok = True
