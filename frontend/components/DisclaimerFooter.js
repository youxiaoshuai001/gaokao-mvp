export default function DisclaimerFooter({ compact = false }) {
  if (compact) {
    return (
      <div className="mt-6 mb-4 px-2">
        <div className="text-[10px] text-slate-600 leading-relaxed text-center">
          数据来源：山东省教育招生考试院 ｜ 数据更新：2025年5月 ｜ 结果仅供参考
        </div>
      </div>
    )
  }
  return (
    <div className="mt-8 mb-6 max-w-3xl mx-auto px-2">
      <div className="border-t border-slate-800 pt-5 space-y-2">
        <div className="text-xs text-slate-500 leading-relaxed">
          数据来源：山东省教育招生考试院公开发布的历年普通高等学校招生录取数据。
          系统覆盖山东省 33 所招收美术类考生的本科院校、15 个美术专业方向，
          数据年份为 2022-2024 年。
        </div>
        <div className="bg-slate-800/30 rounded-lg px-3 py-2.5 text-xs text-slate-500 leading-relaxed">
          <span className="text-amber-400/80">⚠️ 免责声明：</span>
          本系统推荐结果基于历史数据和算法模型生成，实际录取受当年考生人数、
          试题难度、招生计划变化等多重因素影响。志愿填报请以山东省教育招生考试院
          官方公布的招生计划为准，建议结合多方信息综合决策。
        </div>
        <div className="text-[10px] text-slate-600 pt-1 text-center">
          © Gaokao MVP · 数据仅供参考
        </div>
      </div>
    </div>
  )
}
