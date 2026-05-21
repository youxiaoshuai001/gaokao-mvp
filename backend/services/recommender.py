"""推荐引擎 — 极简版，只基于位次匹配"""
from collections import defaultdict

from sqlalchemy.orm import Session

from models.admission import AdmissionData
from models.major import Major
from models.school import School

# 山东美术综合分公式
MAJOR_WEIGHT = 1.25   # 专业分 × 750/300 × 0.5
CULTURE_WEIGHT = 0.5  # 文化分 × 0.5


def calc_composite_score(major_score: int, culture_score: int) -> float:
    """计算综合分"""
    return round(major_score * MAJOR_WEIGHT + culture_score * CULTURE_WEIGHT, 1)


def calc_probability(diff: int, avg_min_rank: int) -> float:
    """根据位次差计算录取概率"""
    if avg_min_rank <= 0:
        return 50.0
    if diff < 0:
        # 位次高于最低位次 → 概率 85~99
        p = 85 + min(abs(diff) / avg_min_rank * 14, 14)
    else:
        # 位次低于最低位次 → 概率 5~85
        p = 85 - min(diff / avg_min_rank * 80, 80)
    return round(min(99, max(1, p)), 1)


def classify_tier(diff: int, avg_min_rank: int) -> str:
    """根据位次差分档（基于相对比例，适应不同层次院校）"""
    if avg_min_rank <= 0:
        return "稳妥"
    ratio = diff / avg_min_rank
    if ratio < -0.2:      # 位次高于平均20%以上 → 保底
        return "保底"
    if ratio <= 0.2:      # 位次在-20%~+20%之间 → 稳妥
        return "稳妥"
    return "冲刺"          # 位次低于平均20%以上 → 冲刺


def generate_reason(tier: str, school_name: str, major_name: str,
                    user_rank: int, avg_rank: int,
                    min_rank_range: str,
                    year_records: list = None) -> str:
    """生成推荐理由（专业版：含波动提示、扩招提示、风险提示）"""
    # 计算波动性和趋势
    volatility = 0
    trend_dir = "稳定"
    enrollment_trend = "稳定"
    if year_records and len(year_records) >= 2:
        ranks = sorted([(r.year, r.min_rank) for r in year_records if r.min_rank])
        if len(ranks) >= 2:
            rank_values = [r[1] for r in ranks]
            volatility = max(rank_values) - min(rank_values)

            # 波动等级
            if volatility > 1500:
                trend_dir = "波动较大"
            elif volatility > 500:
                trend_dir = "小幅波动"
            else:
                trend_dir = "相对稳定"

        # 招生人数趋势
        counts = sorted([(r.year, r.enrollment_count) for r in year_records if r.enrollment_count])
        if len(counts) >= 2:
            first, last = counts[0][1], counts[-1][1]
            if last > first:
                enrollment_trend = f"扩招{last - first}人"
            elif last < first:
                enrollment_trend = f"缩招{first - last}人"

    # 风险提示
    if tier == "冲刺":
        risk_warn = (
            f"风险提示：近3年最低位次区间为{min_rank_range}，"
            f"{trend_dir}，建议做好保底准备。"
        )
        core = (
            f"该专业近3年平均录取位次约{int(avg_rank)}名，"
            f"你当前位次{user_rank}名，存在一定差距，"
            f"建议作为冲刺志愿填报。"
        )
        if enrollment_trend != "稳定":
            core += f"该专业近3年招生{enrollment_trend}，可适当提升录取机会。"

    elif tier == "稳妥":
        risk_warn = (
            f"风险提示：近3年最低位次区间为{min_rank_range}，"
            f"近3年{trend_dir}，录取位次基本可控。"
        )
        core = (
            f"该专业近3年平均录取位次约{int(avg_rank)}名，"
            f"你当前位次约{user_rank}名，与往年录取位次较为接近，"
            f"录取机会相对较高，建议作为稳妥志愿。"
        )
        if enrollment_trend != "稳定":
            core += f"且近3年招生{enrollment_trend}，对录取有利。"

    else:  # 保底
        margin = int(avg_rank - user_rank)
        risk_warn = (
            f"风险提示：近3年最低位次区间为{min_rank_range}，"
            f"你的位次高出{margin}名，录取把握较大，"
            f"近3年{trend_dir}。"
        )
        core = (
            f"该专业近3年平均录取位次约{int(avg_rank)}名，"
            f"你当前位次{user_rank}名，位次优势明显，"
            f"建议作为保底志愿，录取概率较高。"
        )

    return f"{core}{risk_warn}"


def recommend(db: Session, rank: int,
              major_score: int = 0, culture_score: int = 0,
              preferred_majors: list[int] | None = None) -> dict:
    """执行推荐：位次匹配 → 概率计算 → 冲稳保分类"""
    composite_score = calc_composite_score(major_score, culture_score)

    # 查询山东美术录取数据
    query = db.query(AdmissionData).filter(AdmissionData.province == "山东")
    if preferred_majors:
        query = query.filter(AdmissionData.major_id.in_(preferred_majors))
    records = query.all()

    if not records:
        return {
            "composite_score": composite_score,
            "rank_estimate": rank,
            "rush": [],
            "stable": [],
            "safe": [],
        }

    # 按 (school_id, major_id) 分组，聚合近3年数据
    groups = defaultdict(list)
    for r in records:
        groups[(r.school_id, r.major_id)].append(r)

    # 预加载院校和专业信息（避免循环内重复查询）
    school_cache: dict[int, School] = {}
    major_cache: dict[int, Major] = {}
    for sid, _ in groups:
        if sid not in school_cache:
            school_cache[sid] = db.query(School).filter(School.id == sid).first()
    for _, mid in groups:
        if mid not in major_cache:
            major_cache[mid] = db.query(Major).filter(Major.id == mid).first()

    rush, stable, safe = [], [], []

    for (school_id, major_id), year_records in groups.items():
        school = school_cache.get(school_id)
        major = major_cache.get(major_id)
        if not school or not major:
            continue

        # 近3年平均最低位次
        ranks = [r.min_rank for r in year_records if r.min_rank]
        if not ranks:
            continue
        avg_min_rank = sum(ranks) / len(ranks)
        min_rank_range = f"{min(ranks)}-{max(ranks)}"

        diff = rank - avg_min_rank
        probability = calc_probability(diff, avg_min_rank)
        tier = classify_tier(diff, avg_min_rank)
        reason = generate_reason(
            tier, school.name, major.name, rank, avg_min_rank, min_rank_range,
            year_records,
        )

        # 历年数据统计
        stats = {}
        for yr in year_records:
            stats[f"year_{yr.year}"] = {
                "min_composite": yr.min_composite,
                "min_rank": yr.min_rank,
                "enrollment_count": yr.enrollment_count,
            }

        item = {
            "school_id": school.id,
            "school_name": school.name,
            "city": school.city or "",
            "tier_tag": school.tier or "",
            "school_type": school.type or "",
            "major_id": major.id,
            "major_name": major.name,
            "recommend_tier": tier,
            "probability": probability,
            "match_score": round(probability / 100, 2),
            "reason": reason,
            "stats": stats,
        }

        if tier == "冲刺":
            rush.append(item)
        elif tier == "稳妥":
            stable.append(item)
        else:
            safe.append(item)

    # 每档按概率从高到低排序
    rush.sort(key=lambda x: x["probability"], reverse=True)
    stable.sort(key=lambda x: x["probability"], reverse=True)
    safe.sort(key=lambda x: x["probability"], reverse=True)

    return {
        "composite_score": composite_score,
        "rank_estimate": rank,
        "rush": rush[:15],
        "stable": stable[:20],
        "safe": safe[:15],
    }
