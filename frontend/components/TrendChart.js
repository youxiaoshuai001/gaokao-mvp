/** 近3年位次趋势图（纯CSS柱状图） */
export default function TrendChart({ stats }) {
  const entries = Object.entries(stats || {})
    .map(([key, val]) => ({ year: key.replace('year_', ''), rank: val.min_rank }))
    .sort((a, b) => a.year - b.year)

  if (entries.length === 0) return null

  const maxRank = Math.max(...entries.map(e => e.rank))
  const minRank = Math.min(...entries.map(e => e.rank))
  const range = Math.max(maxRank - minRank, 1)

  // 计算趋势方向
  const first = entries[0].rank
  const last = entries[entries.length - 1].rank
  const trendDir = last < first ? 'up' : last > first ? 'down' : 'stable'
  const trendText = trendDir === 'up' ? '位次上升' : trendDir === 'down' ? '位次下降' : '保持稳定'
  const trendColor = trendDir === 'up' ? 'text-emerald-400' : trendDir === 'down' ? 'text-red-400' : 'text-slate-400'

  // 波动幅度
  const volatility = maxRank - minRank
  let volatilityText = '稳定'
  let volatilityColor = 'text-emerald-400'
  if (volatility > 1500) {
    volatilityText = '波动大'
    volatilityColor = 'text-red-400'
  } else if (volatility > 500) {
    volatilityText = '小幅波动'
    volatilityColor = 'text-amber-400'
  }

  return (
    <div className="bg-slate-800/50 rounded-xl p-4">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs text-slate-500">近3年录取位次趋势</span>
        <div className="flex gap-3 text-xs">
          <span className={trendColor}>{trendText}</span>
          <span className={volatilityColor}>{volatilityText}</span>
        </div>
      </div>

      <div className="flex items-end justify-around h-20 gap-3">
        {entries.map(e => {
          const height = ((e.rank - minRank) / range) * 100
          return (
            <div key={e.year} className="flex flex-col items-center gap-1 flex-1">
              <span className="text-[10px] text-slate-500">{e.rank}</span>
              <div
                className="w-full rounded-t bg-blue-500/60 transition-all"
                style={{ height: `${Math.max(100 - height, 5)}%` }}
              />
              <span className="text-[10px] text-slate-500">{e.year}年</span>
            </div>
          )
        })}
      </div>
    </div>
  )
}
