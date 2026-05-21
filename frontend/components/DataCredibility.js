/** 数据可信度模块：来源、更新时间、说明、风险等级解释 */
export default function DataCredibility() {
  return (
    <div className="card p-4 space-y-4">
      {/* 数据来源 */}
      <div>
        <h3 className="text-sm font-bold text-white mb-2">数据来源</h3>
        <div className="text-xs text-slate-400 leading-relaxed space-y-1">
          <p>山东省教育招生考试院公开发布的历年普通高等学校招生录取数据。</p>
          <p>系统已收录山东省 33 所招收美术类考生的本科院校、15 个美术类专业方向，
          覆盖 2022-2024 年共 3 个年份的录取数据。</p>
        </div>
      </div>

      <div className="border-t border-slate-800" />

      {/* 数据更新时间 */}
      <div className="flex items-center gap-2">
        <div className="w-2 h-2 rounded-full bg-emerald-500" />
        <span className="text-xs text-slate-400">数据更新：2025 年 5 月</span>
      </div>

      <div className="border-t border-slate-800" />

      {/* 风险等级说明 */}
      <div>
        <h3 className="text-sm font-bold text-white mb-2">风险等级说明</h3>
        <div className="space-y-1.5 text-xs">
          <div className="flex items-center gap-2">
            <span className="badge bg-emerald-500/15 text-emerald-400 border border-emerald-500/20 shrink-0">低风险</span>
            <span className="text-slate-400">位次显著高于录取线，录取把握较大</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="badge bg-blue-500/15 text-blue-400 border border-blue-500/20 shrink-0">中风险</span>
            <span className="text-slate-400">位次与录取线匹配，有一定波动空间</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="badge bg-amber-500/15 text-amber-400 border border-amber-500/20 shrink-0">较高风险</span>
            <span className="text-slate-400">位次略低于录取线，需结合其他因素判断</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="badge bg-red-500/15 text-red-400 border border-red-500/20 shrink-0">高风险</span>
            <span className="text-slate-400">位次与录取线差距较大，需谨慎填报</span>
          </div>
        </div>
      </div>

      <div className="border-t border-slate-800" />

      {/* 推荐说明 */}
      <div className="bg-slate-800/50 rounded-lg p-3">
        <div className="text-xs text-slate-500 leading-relaxed">
          <p className="font-medium text-slate-400 mb-1">关于推荐结果</p>
          <p>本系统推荐基于历史数据的统计分析生成，实际录取结果受以下因素影响：</p>
          <ul className="list-disc list-inside mt-1 space-y-0.5">
            <li>当年考生人数与整体水平变化</li>
            <li>院校招生计划的调整</li>
            <li>试题难度导致的分数波动</li>
            <li>志愿填报时的博弈因素</li>
          </ul>
        </div>
      </div>

      <div className="border-t border-slate-800" />

      {/* 官方提醒 */}
      <div className="bg-amber-500/10 border border-amber-500/20 rounded-lg p-3">
        <div className="text-xs text-amber-400/90 leading-relaxed">
          <p className="font-medium mb-1">⚠️ 重要提醒</p>
          <p>本系统所有推荐结果仅供参考，不构成正式填报建议。</p>
          <p className="mt-1">正式志愿填报请以山东省教育招生考试院官方公布的招生计划、章程及录取数据为准，建议结合多方信息综合决策。</p>
        </div>
      </div>
    </div>
  )
}
