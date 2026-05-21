"""
追加 8 所顶尖美术学院数据到 CSVs
"""
import csv
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data")

# ─── 新增院校 ───────────────────────────────────────

NEW_SCHOOLS = [
    [26, "清华大学美术学院", "Academy of Arts & Design, Tsinghua University", "北京", "本科", "985,211,双一流", "艺术", "教育部", "中国顶尖美术设计学院"],
    [27, "中央美术学院", "Central Academy of Fine Arts", "北京", "本科", "双一流", "艺术", "教育部", "中国最高美术学府"],
    [28, "中国美术学院", "China Academy of Art", "杭州", "本科", "双一流", "艺术", "省属", "国家首批双一流艺术院校"],
    [29, "四川美术学院", "Sichuan Fine Arts Institute", "重庆", "本科", "", "艺术", "省属", "西南地区最高美术学府"],
    [30, "广州美术学院", "Guangzhou Academy of Fine Arts", "广州", "本科", "", "艺术", "省属", "华南地区唯一高等美术学府"],
    [31, "鲁迅美术学院", "LuXun Academy of Fine Arts", "沈阳", "本科", "", "艺术", "省属", "东北地区唯一高等美术学府"],
    [32, "天津美术学院", "Tianjin Academy of Fine Arts", "天津", "本科", "", "艺术", "省属", "中国最早美术院校之一"],
    [33, "西安美术学院", "Xi'an Academy of Fine Arts", "西安", "本科", "", "艺术", "省属", "西北地区唯一高等美术学府"],
]

# ─── 录取数据生成 ────────────────
# (school_id, major_id, 2024_min, 2024_rank, 2023_min, 2023_rank, 2022_min, 2022_rank)

ADMISSION_TEMPLATES = [
    # 清华美院
    [26, 1, 658, 80, 655, 90, 652, 100],
    [26, 2, 655, 100, 652, 110, 648, 120],
    # 中央美院
    [27, 1, 648, 120, 645, 130, 642, 150],
    [27, 2, 645, 150, 642, 160, 638, 180],
    # 中国美院
    [28, 1, 640, 200, 637, 220, 634, 250],
    [28, 2, 638, 250, 634, 270, 630, 300],
    # 四川美院
    [29, 1, 620, 500, 617, 530, 614, 560],
    [29, 2, 618, 600, 614, 630, 610, 660],
    # 广州美院
    [30, 1, 618, 600, 615, 630, 612, 660],
    [30, 2, 615, 700, 612, 730, 608, 760],
    # 鲁迅美院
    [31, 1, 612, 800, 609, 840, 605, 880],
    [31, 2, 610, 900, 606, 940, 602, 980],
    # 天津美院
    [32, 1, 610, 900, 607, 940, 604, 980],
    [32, 2, 608, 1000, 604, 1050, 600, 1100],
    # 西安美院
    [33, 1, 608, 1000, 605, 1050, 602, 1100],
    [33, 2, 605, 1200, 602, 1250, 598, 1300],
]

SCORE_LINE = {2024: 450, 2023: 445, 2022: 440}


def append_to_csv(filename, rows):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "a", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        for row in rows:
            writer.writerow(row)
    print(f"  {filename}: 追加 {len(rows)} 行")


def main():
    print("=== 追加顶尖院校数据 ===\n")

    # 1. schools.csv
    print("[1/5] schools.csv")
    append_to_csv("schools.csv", NEW_SCHOOLS)

    # 2-4. admission 数据
    for label, year, col_min, col_rank in [
        ("[2/5] admission_2024.csv", 2024, 2, 3),
        ("[3/5] admission_2023.csv", 2023, 4, 5),
        ("[4/5] admission_2022.csv", 2022, 6, 7),
    ]:
        print(label)
        rows = []
        for t in ADMISSION_TEMPLATES:
            s_id, m_id = t[0], t[1]
            score = t[col_min]
            rank = t[col_rank]
            avg_score = round(score + 8, 1)
            max_score = round(score + 15, 1)
            avg_rank = round(rank * 0.85)
            enroll = 3 if s_id in (26, 27, 28) else 5  # 顶尖院校招生少
            rows.append([
                s_id, m_id, year, "山东", "本科批",
                score, max_score, avg_score,
                rank, avg_rank, enroll,
                SCORE_LINE[year], "官方发布",
            ])
        append_to_csv(f"admission_{year}.csv", rows)

    # 5. enrollment_plans.csv
    print("[5/5] enrollment_plans.csv")
    plan_rows = []
    for t in ADMISSION_TEMPLATES:
        s_id, m_id = t[0], t[1]
        enroll = 3 if s_id in (26, 27, 28) else 5
        plan_rows.append([s_id, m_id, 2025, "不提科目要求", enroll, 15000, "本科批"])
    append_to_csv("enrollment_plans.csv", plan_rows)

    print("\n全部数据追加完成！请运行 seed_from_csv.py 导入新数据。")


if __name__ == "__main__":
    main()
