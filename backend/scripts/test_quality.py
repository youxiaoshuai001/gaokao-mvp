"""
推荐系统质量测试脚本
- 生成 50 组考生数据
- 调用 /api/recommend
- 分析结果质量
- 输出测试报告
"""
import json
import os
import sys
import time
import urllib.request
import urllib.error

API = "http://localhost:8000"

# ─── 测试数据生成 ─────────────────────────────────

# 50 组考生: 高分段(10) + 中高段(10) + 中分段(10) + 中低段(10) + 低分段(10)
TEST_CASES = []

# 高分段 10 人 (rank 500~2000)
for i in range(10):
    rank = 500 + i * 150  # 500, 650, 800, ...
    major = 280 - i * 3
    culture = 520 - i * 10
    TEST_CASES.append({
        "name": f"高分{i+1}",
        "major_score": max(200, major),
        "culture_score": max(350, culture),
        "rank": rank,
        "preferred_majors": [1, 2, 5],
        "expected": "safe_dominant",
    })

# 中高段 10 人 (rank 2000~4500)
for i in range(10):
    rank = 2000 + i * 250
    major = 265 - i * 3
    culture = 470 - i * 10
    TEST_CASES.append({
        "name": f"中高{i+1}",
        "major_score": max(200, major),
        "culture_score": max(350, culture),
        "rank": rank,
        "preferred_majors": [1, 2],
        "expected": "mixed",
    })

# 中分段 10 人 (rank 4500~7500)
for i in range(10):
    rank = 4500 + i * 300
    major = 250 - i * 3
    culture = 430 - i * 8
    TEST_CASES.append({
        "name": f"中分{i+1}",
        "major_score": max(190, major),
        "culture_score": max(330, culture),
        "rank": rank,
        "preferred_majors": [1, 2, 7],
        "expected": "stable_dominant",
    })

# 中低段 10 人 (rank 7500~10500)
for i in range(10):
    rank = 7500 + i * 300
    major = 235 - i * 3
    culture = 400 - i * 6
    TEST_CASES.append({
        "name": f"中低{i+1}",
        "major_score": max(185, major),
        "culture_score": max(320, culture),
        "rank": rank,
        "preferred_majors": [1, 2, 7],
        "expected": "mixed",
    })

# 低分段 10 人 (rank 10500~15000)
for i in range(10):
    rank = 10500 + i * 450
    major = 220 - i * 3
    culture = 370 - i * 5
    TEST_CASES.append({
        "name": f"低分{i+1}",
        "major_score": max(180, major),
        "culture_score": max(300, culture),
        "rank": rank,
        "preferred_majors": [1, 2],
        "expected": "rush_dominant",
    })


# ─── 工具函数 ─────────────────────────────────────

def call_recommend(case):
    """调用推荐 API"""
    data = json.dumps({
        "major_score": case["major_score"],
        "culture_score": case["culture_score"],
        "rank": case["rank"],
        "preferred_majors": case["preferred_majors"],
    }).encode()
    req = urllib.request.Request(
        f"{API}/api/recommend",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        resp = urllib.request.urlopen(req, timeout=10)
        return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e)}


# ─── 质量检查函数 ─────────────────────────────────

def check_tier_distribution(result):
    """检查冲稳保分布是否合理"""
    total = len(result.get("rush", [])) + len(result.get("stable", [])) + len(result.get("safe", []))
    if total == 0:
        return "FAIL", "空推荐"
    rush_ratio = len(result.get("rush", [])) / total
    stable_ratio = len(result.get("stable", [])) / total
    safe_ratio = len(result.get("safe", [])) / total

    issues = []
    # 检查是否所有院校集中在某一档
    if rush_ratio > 0.85:
        issues.append(f"冲刺占比过高 ({rush_ratio:.0%})")
    if safe_ratio > 0.85:
        issues.append(f"保底占比过高 ({safe_ratio:.0%})")
    if stable_ratio > 0.85:
        issues.append(f"稳妥占比过高 ({stable_ratio:.0%})")
    # 检查是否某一档完全为空
    if len(result.get("rush", [])) == 0:
        issues.append("无冲刺推荐")
    if len(result.get("safe", [])) == 0:
        issues.append("无保底推荐")

    if issues:
        return "WARN", "; ".join(issues)
    return "PASS", f"冲{rush_ratio:.0%} 稳{stable_ratio:.0%} 保{safe_ratio:.0%}"


def check_probability_anomaly(result):
    """检查概率是否异常"""
    issues = []
    all_items = result.get("rush", []) + result.get("stable", []) + result.get("safe", [])
    for item in all_items:
        p = item.get("probability", 0)
        tier = item.get("recommend_tier", "")
        # 冲刺院校概率不应过高
        if tier == "冲刺" and p > 80:
            issues.append(f"{item['school_name']}{item['major_name']}: 冲刺概率{p}%异常高")
        # 保底院校概率不应过低
        if tier == "保底" and p < 50:
            issues.append(f"{item['school_name']}{item['major_name']}: 保底概率{p}%异常低")
        # 概率超出范围
        if p < 1 or p > 99:
            issues.append(f"{item['school_name']}{item['major_name']}: 概率{p}%越界")
    return issues


def check_duplicates(result):
    """检查是否重复推荐"""
    seen = set()
    duplicates = []
    all_items = result.get("rush", []) + result.get("stable", []) + result.get("safe", [])
    for item in all_items:
        key = (item["school_id"], item["major_id"])
        if key in seen:
            duplicates.append(f"{item['school_name']} {item['major_name']}")
        seen.add(key)
    return duplicates


def check_reason_quality(result):
    """检查推荐理由是否合理"""
    issues = []
    all_items = result.get("rush", []) + result.get("stable", []) + result.get("safe", [])
    for item in all_items:
        reason = item.get("reason", "")
        # 理由不能为空
        if not reason:
            issues.append(f"{item['school_name']}{item['major_name']}: 推荐理由为空")
        # 理由长度合理
        if len(reason) < 10:
            issues.append(f"{item['school_name']}{item['major_name']}: 推荐理由过短")
        # 理由应包含关键信息
        if "位次" not in reason:
            issues.append(f"{item['school_name']}{item['major_name']}: 推荐理由缺少位次信息")
    return issues


# ─── 运行测试 ─────────────────────────────────────

def run_tests():
    results = []
    errors = []
    all_issues = []
    total_prob_issues = 0
    total_dup_issues = 0
    total_reason_issues = 0

    for i, case in enumerate(TEST_CASES):
        sys.stdout.write(f"\r测试 {i+1}/{len(TEST_CASES)}: {case['name']} (rank={case['rank']})...")
        sys.stdout.flush()

        result = call_recommend(case)
        if "error" in result:
            errors.append((case["name"], result["error"]))
            continue

        # 检查
        tier_status, tier_msg = check_tier_distribution(result)
        prob_issues = check_probability_anomaly(result)
        duplicates = check_duplicates(result)
        reason_issues = check_reason_quality(result)

        total_prob_issues += len(prob_issues)
        total_dup_issues += len(duplicates)
        total_reason_issues += len(reason_issues)

        issues = []
        if tier_status != "PASS":
            issues.append(f"[分档]{tier_msg}")
        for pi in prob_issues:
            issues.append(f"[概率]{pi}")
        for d in duplicates:
            issues.append(f"[重复]{d}")
        for ri in reason_issues:
            issues.append(f"[理由]{ri}")

        if issues:
            all_issues.append((case["name"], case["rank"], issues))

        total = len(result.get("rush", [])) + len(result.get("stable", [])) + len(result.get("safe", []))
        results.append({
            "name": case["name"],
            "rank": case["rank"],
            "composite": result.get("composite_score", 0),
            "rush": len(result.get("rush", [])),
            "stable": len(result.get("stable", [])),
            "safe": len(result.get("safe", [])),
            "total": total,
            "tier_check": (tier_status, tier_msg),
            "has_prob_issues": len(prob_issues) > 0,
            "has_duplicates": len(duplicates) > 0,
            "has_reason_issues": len(reason_issues) > 0,
        })

    print("\n")
    return results, errors, all_issues, total_prob_issues, total_dup_issues, total_reason_issues


# ─── 报告生成 ─────────────────────────────────────

def generate_report(results, errors, all_issues,
                    total_prob_issues, total_dup_issues, total_reason_issues):
    lines = []

    def w(s=""):
        lines.append(s)

    w("# 推荐系统质量测试报告")
    w()
    w(f"- **测试时间**: {time.strftime('%Y-%m-%d %H:%M')}")
    w(f"- **API地址**: {API}")
    w(f"- **测试用例**: {len(results) + len(errors)} 组")
    w(f"- **成功**: {len(results)} 组")
    w(f"- **失败**: {len(errors)} 组")
    w()

    # ── 概览统计 ──
    w("## 一、总体统计")
    w()
    w("| 指标 | 值 |")
    w("|------|-----|")
    w(f"| 平均推荐总数 | {sum(r['total'] for r in results)/len(results):.0f} |")
    w(f"| 平均冲刺数 | {sum(r['rush'] for r in results)/len(results):.1f} |")
    w(f"| 平均稳妥数 | {sum(r['stable'] for r in results)/len(results):.1f} |")
    w(f"| 平均保底数 | {sum(r['safe'] for r in results)/len(results):.1f} |")
    w(f"| 概率异常数 | {total_prob_issues} |")
    w(f"| 重复推荐数 | {total_dup_issues} |")
    w(f"| 推荐理由异常 | {total_reason_issues} |")
    w(f"| 有问题的用例 | {len(all_issues)} |")
    w()

    # ── 分档检查 ──
    w("## 二、分档合理性检查")
    w()
    tier_results = {"PASS": 0, "WARN": 0, "FAIL": 0}
    for r in results:
        tier_results[r["tier_check"][0]] += 1
    w(f"- PASS: {tier_results['PASS']} 组")
    w(f"- WARN: {tier_results['WARN']} 组")
    w(f"- FAIL: {tier_results['FAIL']} 组")
    w()

    # 异常分档详情
    warn_cases = [r for r in results if r["tier_check"][0] != "PASS"]
    if warn_cases:
        w("### 分档异常详情")
        w()
        w("| 用例 | 位次 | 综合分 | 冲刺 | 稳妥 | 保底 | 总计 | 问题 |")
        w("|------|------|--------|------|------|------|------|------|")
        for r in warn_cases:
            w(f"| {r['name']} | {r['rank']} | {r['composite']} | {r['rush']} | {r['stable']} | {r['safe']} | {r['total']} | {r['tier_check'][1]} |")
        w()

    # ── 各分数段分布 ──
    w("## 三、各分数段推荐分布")
    w()
    segments = [
        ("高分段 (rank<2000)", [r for r in results if r["rank"] < 2000]),
        ("中高段 (2000≤rank<4500)", [r for r in results if 2000 <= r["rank"] < 4500]),
        ("中分段 (4500≤rank<7500)", [r for r in results if 4500 <= r["rank"] < 7500]),
        ("中低段 (7500≤rank<10500)", [r for r in results if 7500 <= r["rank"] < 10500]),
        ("低分段 (rank≥10500)", [r for r in results if r["rank"] >= 10500]),
    ]

    for seg_name, seg_data in segments:
        if not seg_data:
            continue
        avg_rush = sum(r["rush"] for r in seg_data) / len(seg_data)
        avg_stable = sum(r["stable"] for r in seg_data) / len(seg_data)
        avg_safe = sum(r["safe"] for r in seg_data) / len(seg_data)
        avg_total = avg_rush + avg_stable + avg_safe
        w(f"**{seg_name}** ({len(seg_data)}人)")
        w(f"  - 平均: 冲刺 {avg_rush:.1f} / 稳妥 {avg_stable:.1f} / 保底 {avg_safe:.1f}")
        if avg_total > 0:
            w(f"  - 占比: 冲刺 {avg_rush/avg_total:.0%} / 稳妥 {avg_stable/avg_total:.0%} / 保底 {avg_safe/avg_total:.0%}")
        w()

    # ── 概率异常详情 ──
    if total_prob_issues > 0:
        w("## 四、概率异常详情")
        w()
        for name, rank, issues in all_issues:
            prob_issues = [i for i in issues if i.startswith("[概率]")]
            if prob_issues:
                w(f"**{name}** (rank={rank})")
                for pi in prob_issues:
                    w(f"  - {pi}")
                w()
    else:
        w("## 四、概率检查")
        w("- ✅ 无概率异常")
        w()

    # ── 重复推荐 ──
    if total_dup_issues > 0:
        w("## 五、重复推荐检查")
        w()
        for name, rank, issues in all_issues:
            dup_issues = [i for i in issues if i.startswith("[重复]")]
            if dup_issues:
                w(f"**{name}** (rank={rank})")
                for di in dup_issues:
                    w(f"  - {di}")
                w()
    else:
        w("## 五、重复推荐检查")
        w("- ✅ 无重复推荐")
        w()

    # ── 推荐理由 ──
    if total_reason_issues > 0:
        w("## 六、推荐理由检查")
        w()
        for name, rank, issues in all_issues:
            reason_issues = [i for i in issues if i.startswith("[理由]")]
            if reason_issues:
                w(f"**{name}** (rank={rank})")
                for ri in reason_issues:
                    w(f"  - {ri}")
                w()
    else:
        w("## 六、推荐理由检查")
        w("- ✅ 推荐理由均正常")
        w()

    # ── 错误 ──
    if errors:
        w("## 七、API 调用错误")
        w()
        w("| 用例 | 错误信息 |")
        w("|------|----------|")
        for name, err in errors:
            w(f"| {name} | {err} |")
        w()

    # ── 问题清单与优化建议 ──
    w("## 八、问题清单与优化建议")
    w()

    all_warnings = []
    for r in results:
        if r["tier_check"][0] != "PASS":
            all_warnings.append(r["tier_check"][1])

    if not all_warnings and not total_prob_issues and not total_dup_issues and not total_reason_issues and not errors:
        w("✅ **未发现明显问题，推荐系统运行正常**")
    else:
        if all_warnings:
            w("### 分档问题")
            for w_msg in set(all_warnings):
                w(f"- ⚠️ {w_msg}")

        if total_prob_issues > 0:
            w("### 概率问题")
            w(f"- ⚠️ 发现 {total_prob_issues} 处概率异常，需检查概率计算公式")

        if total_dup_issues > 0:
            w("### 重复推荐")
            w(f"- ❌ 发现 {total_dup_issues} 处重复推荐，需修复去重逻辑")

        if total_reason_issues > 0:
            w("### 推荐理由")
            w(f"- ⚠️ 发现 {total_reason_issues} 处推荐理由异常")

        if errors:
            w("### API 错误")
            w(f"- ❌ 有 {len(errors)} 组请求失败，需检查API可用性")

        w()
        w("### 优化建议")
        w()
        suggestions = []

        # 检查是否需要补充数据
        total = sum(r["total"] for r in results)
        if total < 20:
            suggestions.append("推荐总数偏少，建议补充更多院校数据")

        # 检查是否某一段出现异常
        for seg_name, seg_data in segments:
            if not seg_data:
                continue
            avg_rush = sum(r["rush"] for r in seg_data) / len(seg_data)
            avg_safe = sum(r["safe"] for r in seg_data) / len(seg_data)
            total_avg = avg_rush + sum(r["stable"] for r in seg_data) / len(seg_data) + avg_safe
            if total_avg > 0:
                rush_pct = avg_rush / total_avg
                safe_pct = avg_safe / total_avg
                if rush_pct > 0.8:
                    suggestions.append(f"{seg_name} 冲刺占比 {rush_pct:.0%}，建议检查是否有更匹配的院校数据")
                if safe_pct > 0.8:
                    suggestions.append(f"{seg_name} 保底占比 {safe_pct:.0%}，建议补充更多高分段院校数据")

        if not suggestions:
            suggestions.append("当前推荐系统质量良好，可以投入MVP使用")

        for i, s in enumerate(suggestions, 1):
            w(f"{i}. {s}")

    w()
    w("---")
    w(f"*报告由自动化测试脚本生成 | {time.strftime('%Y-%m-%d %H:%M')}*")

    return "\n".join(lines)


# ─── 主流程 ───────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  推荐系统质量测试")
    print(f"  测试用例: {len(TEST_CASES)} 组")
    print("=" * 60)
    print()

    # 检查API连通性
    try:
        urllib.request.urlopen(f"{API}/health", timeout=5)
        print("✅ API 连接正常\n")
    except Exception as e:
        print(f"❌ API 连接失败: {e}")
        print("请确保后端已启动: uvicorn main:app --host 0.0.0.0 --port 8000")
        sys.exit(1)

    results, errors, all_issues, prob_count, dup_count, reason_count = run_tests()

    print("\n" + "=" * 60)
    print("  测试完成，生成报告...")
    print("=" * 60)

    report = generate_report(results, errors, all_issues, prob_count, dup_count, reason_count)

    # 保存报告
    report_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "test_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"\n✅ 报告已保存: {report_path}")
    print()
    print("=" * 60)
    print("  测试摘要")
    print("=" * 60)
    print(f"  成功: {len(results)} 组")
    print(f"  失败: {len(errors)} 组")
    print(f"  分档异常: {len([r for r in results if r['tier_check'][0] != 'PASS'])} 组")
    print(f"  概率异常: {prob_count} 处")
    print(f"  重复推荐: {dup_count} 处")
    print(f"  理由异常: {reason_count} 处")
    print()
    print(f"  完整报告请查看: test_report.md")
