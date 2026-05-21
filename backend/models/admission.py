from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint, func

from database import Base


class EnrollmentPlan(Base):
    __tablename__ = "enrollment_plans"

    id = Column(Integer, primary_key=True)
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=False)
    major_id = Column(Integer, ForeignKey("majors.id"), nullable=False)
    year = Column(Integer, nullable=False, comment="招生年份")
    subject_req = Column(String(100), comment="选科要求")
    plan_count = Column(Integer, comment="计划招生人数")
    tuition = Column(Integer, comment="学费(元/年)")
    batch = Column(String(20), default="本科批")
    created_at = Column(DateTime, server_default=func.now())


class AdmissionData(Base):
    __tablename__ = "admission_data"

    id = Column(Integer, primary_key=True)
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=False)
    major_id = Column(Integer, ForeignKey("majors.id"), nullable=False)
    year = Column(Integer, nullable=False, comment="录取年份")
    province = Column(String(20), default="山东")
    batch = Column(String(20), default="本科批")
    min_composite = Column(Float, comment="最低综合分")
    max_composite = Column(Float, comment="最高综合分")
    avg_composite = Column(Float, comment="平均综合分")
    min_rank = Column(Integer, comment="最低综合分位次")
    avg_rank = Column(Integer, comment="平均位次")
    enrollment_count = Column(Integer, comment="录取人数")
    score_line = Column(Integer, comment="当年美术本科合格线")
    source = Column(String(50), comment="数据来源")
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "school_id", "major_id", "year", "province", "batch",
            name="uq_admission",
        ),
    )
