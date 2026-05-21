from typing import Optional

from pydantic import BaseModel


class RecommendRequest(BaseModel):
    major_score: int = 0
    culture_score: int = 0
    rank: int = 0
    preferred_majors: Optional[list[int]] = None


class SchoolMajorStat(BaseModel):
    min_composite: Optional[float] = None
    min_rank: Optional[int] = None
    enrollment_count: Optional[int] = None


class RecommendItem(BaseModel):
    school_id: int
    school_name: str
    city: str
    tier_tag: str
    school_type: str
    major_id: int
    major_name: str
    recommend_tier: str
    probability: float
    match_score: float
    reason: str
    stats: dict[str, SchoolMajorStat]


class RecommendResponse(BaseModel):
    composite_score: float
    rank_estimate: int
    rush: list[RecommendItem]
    stable: list[RecommendItem]
    safe: list[RecommendItem]
