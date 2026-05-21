import json, sys

data = json.load(sys.stdin)
print(f"综合分: {data['composite_score']}, 位次: {data['rank_estimate']}")
print(f"冲刺: {len(data['rush'])}所  稳妥: {len(data['stable'])}所  保底: {len(data['safe'])}所")
for item in data['rush'][:3]:
    print(f"  [冲刺] {item['school_name']} {item['major_name']} 概率{item['probability']}%")
for item in data['stable'][:3]:
    print(f"  [稳妥] {item['school_name']} {item['major_name']} 概率{item['probability']}%")
for item in data['safe'][:3]:
    print(f"  [保底] {item['school_name']} {item['major_name']} 概率{item['probability']}%")
