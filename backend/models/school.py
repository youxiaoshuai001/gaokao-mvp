from sqlalchemy import Column, DateTime, Integer, String, Text, func

from database import Base


class School(Base):
    __tablename__ = "schools"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, comment="院校名称")
    name_en = Column(String(100), comment="英文名称")
    logo_url = Column(String(255), comment="Logo地址")
    city = Column(String(50), comment="所在城市")
    level = Column(String(20), default="本科", comment="本科/专科")
    tier = Column(String(50), comment="985,211,双一流(逗号分隔)")
    type = Column(String(20), comment="综合/理工/艺术/师范")
    department = Column(String(50), comment="省属/教育部")
    website = Column(String(255), comment="官网")
    intro = Column(Text, comment="学校简介")
    created_at = Column(DateTime, server_default=func.now())
