"""数据库连接配置"""

import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://gaokao:gaokao123@localhost:5432/gaokao",
)
