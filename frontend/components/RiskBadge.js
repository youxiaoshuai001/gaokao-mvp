/** 风险等级标签 */
export default function RiskBadge({ probability, tier }) {
  if (tier === '保底') {
    return <span className="badge bg-emerald-500/15 text-emerald-400 border border-emerald-500/20">低风险</span>
  }
  if (tier === '稳妥') {
    return <span className="badge bg-blue-500/15 text-blue-400 border border-blue-500/20">中风险</span>
  }
  // 冲刺
  if (probability < 20) {
    return <span className="badge bg-red-500/15 text-red-400 border border-red-500/20">高风险</span>
  }
  return <span className="badge bg-amber-500/15 text-amber-400 border border-amber-500/20">较高风险</span>
}
