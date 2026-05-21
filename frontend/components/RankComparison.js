/** 位次对比组件：你的位次 vs 院校平均位次 */
export default function RankComparison({ userRank, avgRank, tier }) {
  // 计算色差标尺的比例
  const minRank = Math.min(userRank, avgRank)
  const maxRank = Math.max(userRank, avgRank)
  const range = Math.max(maxRank - minRank, 1)
  const userPos = ((userRank - minRank) / range) * 100
  const schoolPos = ((avgRank - minRank) / range) * 100

  // 用户位次更小（更好）时标注为优势
  const isAdvantage = userRank < avgRank
  const diff = Math.abs(userRank - Math.round(avgRank))

  const tierColor = tier === '冲刺' ? 'text-red-400' : tier === '稳妥' ? 'text-blue-400' : 'text-emerald-400'
  const barColor = tier === '冲刺' ? 'bg-red-500/30' : tier === '稳妥' ? 'bg-blue-500/30' : 'bg-emerald-500/30'
  const dotColor = tier === '冲刺' ? 'bg-red-400' : tier === '稳妥' ? 'bg-blue-400' : 'bg-emerald-400'

  return (
    <div className="bg-slate-800/50 rounded-xl p-4">
      <div className="text-xs text-slate-500 mb-3">位次对比</div>

      {/* 用户位次 */}
      <div className="flex items-center gap-3 mb-2">
        <span className="text-xs text-slate-400 w-16 shrink-0">你的位次</span>
        <div className="flex-1 relative h-5">
          <div className={`absolute top-1 w-full h-1.5 rounded-full ${barColor}`} />
          <div
            className={`absolute top-0 w-3 h-3 rounded-full ${dotColor} border-2 border-slate-900 -translate-x-1/2`}
            style={{ left: `${Math.min(Math.max(userPos, 0), 100)}%` }}
          />
        </div>
        <span className={`text-sm font-bold ${tierColor} w-20 text-right`}>{userRank}</span>
      </div>

      {/* 院校位次 */}
      <div className="flex items-center gap-3">
        <span className="text-xs text-slate-400 w-16 shrink-0">院校平均</span>
        <div className="flex-1 relative h-5">
          <div className={`absolute top-1 w-full h-1.5 rounded-full ${barColor}`} />
          <div
            className={`absolute top-0 w-3 h-3 rounded-full bg-slate-400 border-2 border-slate-900 -translate-x-1/2`}
            style={{ left: `${Math.min(Math.max(schoolPos, 0), 100)}%` }}
          />
        </div>
        <span className="text-sm text-slate-300 w-20 text-right">{Math.round(avgRank)}</span>
      </div>

      {/* 差异说明 */}
      <div className={`mt-2 text-xs ${isAdvantage ? 'text-emerald-400' : 'text-amber-400'}`}>
        {isAdvantage
          ? `▲ 你的位次领先 ${diff} 名`
          : `▼ 你的位次落后 ${diff} 名`
        }
      </div>
    </div>
  )
}
