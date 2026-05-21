"""FastAPI 应用入口"""
import sys
import os
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base, get_db
from models import School, Major, AdmissionData, EnrollmentPlan  # noqa
from schemas.recommend import RecommendRequest, RecommendResponse
from services.recommender import recommend

app = FastAPI(title="Gaokao MVP API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok", "message": "Gaokao MVP API is running"}


# ─── 同分去向接口 ──────────────────────────────────

@app.get("/api/peer-destinations")
def peer_destinations(rank: int, range_pct: float = 0.2, db: Session = Depends(get_db)):
    """查询与给定位次相近的考生常见去向"""
    rank_min = int(rank * (1 - range_pct))
    rank_max = int(rank * (1 + range_pct))
    records = (
        db.query(AdmissionData)
        .filter(
            AdmissionData.province == "山东",
            AdmissionData.min_rank.between(rank_min, rank_max),
        )
        .all()
    )
    school_counts = Counter(r.school_id for r in records)
    total = sum(school_counts.values()) or 1
    result = []
    for school_id, count in school_counts.most_common(10):
        school = db.query(School).filter(School.id == school_id).first()
        if school:
            result.append({
                "school_id": school_id,
                "school_name": school.name,
                "count": count,
                "ratio": round(count / total * 100, 1),
            })
    return {"rank": rank, "range": f"{rank_min}-{rank_max}", "destinations": result}


# ─── 推荐接口 ──────────────────────────────────────

@app.post("/api/recommend", response_model=RecommendResponse)
def api_recommend(req: RecommendRequest, db: Session = Depends(get_db)):
    return recommend(
        db=db,
        rank=req.rank,
        major_score=req.major_score,
        culture_score=req.culture_score,
        preferred_majors=req.preferred_majors,
    )


# ─── 辅助查询接口 ─────────────────────────────────

@app.get("/api/majors")
def list_majors(db: Session = Depends(get_db)):
    majors = db.query(Major).order_by(Major.id).all()
    return [
        {"id": m.id, "name": m.name, "category": m.category}
        for m in majors
    ]


@app.get("/api/schools")
def list_schools(keyword: str = "", db: Session = Depends(get_db)):
    query = db.query(School).order_by(School.id)
    if keyword:
        query = query.filter(School.name.ilike(f"%{keyword}%"))
    schools = query.all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "city": s.city,
            "tier": s.tier,
            "type": s.type,
        }
        for s in schools
    ]


@app.get("/api/schools/{school_id}")
def get_school(school_id: int, db: Session = Depends(get_db)):
    school = db.query(School).filter(School.id == school_id).first()
    if not school:
        return {"error": "not found"}, 404
    return {
        "id": school.id,
        "name": school.name,
        "name_en": school.name_en,
        "city": school.city,
        "level": school.level,
        "tier": school.tier,
        "type": school.type,
        "department": school.department,
        "website": school.website,
        "intro": school.intro,
    }


@app.get("/api/schools/{school_id}/scores")
def get_school_scores(school_id: int, db: Session = Depends(get_db)):
    records = (
        db.query(AdmissionData)
        .filter(AdmissionData.school_id == school_id)
        .order_by(AdmissionData.year.desc(), AdmissionData.major_id)
        .all()
    )
    return [
        {
            "year": r.year,
            "major_id": r.major_id,
            "min_composite": r.min_composite,
            "avg_composite": r.avg_composite,
            "max_composite": r.max_composite,
            "min_rank": r.min_rank,
            "avg_rank": r.avg_rank,
            "enrollment_count": r.enrollment_count,
        }
        for r in records
    ]
