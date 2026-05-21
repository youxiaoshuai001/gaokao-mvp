"""深入分析报告: 问题1和问题2"""
import json
import urllib.request

API = "http://localhost:8000"

def call(data):
    body = json.dumps(data).encode()
    req = urllib.request.Request(f"{API}/api/recommend", data=body,
                                 headers={"Content-Type":"application/json"})
    return json.loads(urllib.request.urlopen(req).read())

print("=" * 60)
print("问题1诊断: 高分段考生保底过多")
print("=" * 60)
r = call({"major_score":280,"culture_score":520,"rank":500,"preferred_majors":[1,2]})
print(f"考生: rank=500, 综合分={r['composite_score']}")
print()

for tier, items in [("冲刺",r["rush"]),("稳妥",r["stable"]),("保底",r["safe"])]:
    print(f"[{tier}] {len(items)}所")
    for i in items:
        s = i["stats"].get("year_2024",{})
        print(f"  {i['school_name']} {i['major_name']}  {i['probability']}%  (2024位次:{s.get('min_rank','?')})")
    print()

print("=" * 60)
print("问题2诊断: 低分段考生无保底")
print("=" * 60)
r2 = call({"major_score":220,"culture_score":380,"rank":10500,"preferred_majors":[1,2]})
print(f"考生: rank=10500, 综合分={r2['composite_score']}")
print()
for tier, items in [("冲刺",r2["rush"]),("稳妥",r2["stable"]),("保底",r2["safe"])]:
    print(f"[{tier}] {len(items)}所")
    for i in items[:3]:
        s = i["stats"].get("year_2024",{})
        print(f"  {i['school_name']} {i['major_name']}  {i['probability']}%  (2024位次:{s.get('min_rank','?')})")
    if len(items) > 3:
        print(f"  ... 还有 {len(items)-3} 所")
    print()
