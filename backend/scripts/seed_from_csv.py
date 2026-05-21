"""从 CSV 导入数据到数据库"""
import csv
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal
from models.school import School
from models.major import Major
from models.admission import AdmissionData, EnrollmentPlan


def import_schools(csv_path):
    db = SessionLocal()
    count = 0
    try:
        with open(csv_path, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                school = School(
                    name=row["name"],
                    name_en=row.get("name_en", ""),
                    logo_url=row.get("logo_url", ""),
                    city=row.get("city", ""),
                    level=row.get("level", "本科"),
                    tier=row.get("tier", ""),
                    type=row.get("type", ""),
                    department=row.get("department", ""),
                    website=row.get("website", ""),
                    intro=row.get("intro", ""),
                )
                db.add(school)
                count += 1
        db.commit()
        print(f"导入 {count} 所院校")
    finally:
        db.close()


def import_majors(csv_path):
    db = SessionLocal()
    count = 0
    try:
        with open(csv_path, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                major = Major(
                    name=row["name"],
                    code=row.get("code", ""),
                    category=row.get("category", ""),
                    intro=row.get("intro", ""),
                    career_desc=row.get("career_desc", ""),
                )
                db.add(major)
                count += 1
        db.commit()
        print(f"导入 {count} 个专业")
    finally:
        db.close()


def import_admission(csv_path):
    db = SessionLocal()
    count = 0
    try:
        with open(csv_path, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                record = AdmissionData(
                    school_id=int(row["school_id"]),
                    major_id=int(row["major_id"]),
                    year=int(row["year"]),
                    province=row.get("province", "山东"),
                    batch=row.get("batch", "本科批"),
                    min_composite=float(row["min_composite"]) if row.get("min_composite") else None,
                    max_composite=float(row["max_composite"]) if row.get("max_composite") else None,
                    avg_composite=float(row["avg_composite"]) if row.get("avg_composite") else None,
                    min_rank=int(row["min_rank"]) if row.get("min_rank") else None,
                    avg_rank=int(row["avg_rank"]) if row.get("avg_rank") else None,
                    enrollment_count=int(row["enrollment_count"]) if row.get("enrollment_count") else None,
                    score_line=int(row["score_line"]) if row.get("score_line") else None,
                    source=row.get("source", ""),
                )
                db.add(record)
                count += 1
        db.commit()
        print(f"导入 {count} 条录取数据")
    finally:
        db.close()


def import_enrollment_plans(csv_path):
    db = SessionLocal()
    count = 0
    try:
        with open(csv_path, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                plan = EnrollmentPlan(
                    school_id=int(row["school_id"]),
                    major_id=int(row["major_id"]),
                    year=int(row["year"]),
                    subject_req=row.get("subject_req", ""),
                    plan_count=int(row["plan_count"]) if row.get("plan_count") else None,
                    tuition=int(row["tuition"]) if row.get("tuition") else None,
                    batch=row.get("batch", "本科批"),
                )
                db.add(plan)
                count += 1
        db.commit()
        print(f"导入 {count} 条招生计划")
    finally:
        db.close()


if __name__ == "__main__":
    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data")

    print("开始导入数据...")
    import_schools(os.path.join(data_dir, "schools.csv"))
    import_majors(os.path.join(data_dir, "majors.csv"))
    import_admission(os.path.join(data_dir, "admission_2024.csv"))
    import_admission(os.path.join(data_dir, "admission_2023.csv"))
    import_admission(os.path.join(data_dir, "admission_2022.csv"))

    plans_path = os.path.join(data_dir, "enrollment_plans.csv")
    if os.path.exists(plans_path):
        import_enrollment_plans(plans_path)

    print("数据导入完成！")
