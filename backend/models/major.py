from sqlalchemy import Column, DateTime, Integer, String, Text, func

from database import Base


class Major(Base):
    __tablename__ = "majors"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, comment="专业名称")
    code = Column(String(10), comment="专业代码")
    category = Column(String(50), comment="美术学类/设计学类")
    intro = Column(Text, comment="专业介绍")
    career_desc = Column(Text, comment="就业方向")
    created_at = Column(DateTime, server_default=func.now())
