export default function ProbabilityBar({ value }) {
  const getColor = () => {
    if (value >= 80) return { bg: 'bg-emerald-500/20', bar: 'bg-emerald-500', text: 'text-emerald-400' }
    if (value >= 50) return { bg: 'bg-blue-500/20', bar: 'bg-blue-500', text: 'text-blue-400' }
    if (value >= 30) return { bg: 'bg-amber-500/20', bar: 'bg-amber-500', text: 'text-amber-400' }
    return { bg: 'bg-red-500/20', bar: 'bg-red-500', text: 'text-red-400' }
  }
  const c = getColor()

  return (
    <div className="w-full">
      <div className="flex justify-between items-center mb-1.5">
        <span className="text-xs text-slate-400">录取概率</span>
        <span className={`text-sm font-bold ${c.text}`}>{value}%</span>
      </div>
      <div className={`h-2 ${c.bg} rounded-full overflow-hidden`}>
        <div
          className={`h-full rounded-full ${c.bar} transition-all duration-700 ease-out`}
          style={{ width: `${Math.min(value, 100)}%` }}
        />
      </div>
    </div>
  )
}
