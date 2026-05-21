import { useState, useEffect, useRef } from 'react'
import { useRouter } from 'next/router'
import html2canvas from 'html2canvas'
import ProbabilityBar from '../components/ProbabilityBar'
import RankComparison from '../components/RankComparison'
import RiskBadge from '../components/RiskBadge'
import TrendChart from '../components/TrendChart'
import PeerDestinations from '../components/PeerDestinations'
import DataCredibility from '../components/DataCredibility'
import DisclaimerFooter from '../components/DisclaimerFooter'
import { ResultSkeleton } from '../components/LoadingSkeleton'

const TIERS = ['冲刺', '稳妥', '保底']
const TIER_META = {
  '冲刺': { label: '冲刺院校', desc: '有一定差距，可尝试填报', border: 'border-l-red-500/50', text: 'text-red-400', tab: 'text-red-400' },
  '稳妥': { label: '稳妥院校', desc: '位次匹配，录取概率较高', border: 'border-l-blue-500/50', text: 'text-blue-400', tab: 'text-blue-400' },
  '保底': { label: '保底院校', desc: '位次优势明显，录取把握大', border: 'border-l-emerald-500/50', text: 'text-emerald-400', tab: 'text-emerald-400' },
}

export default function Result() {
  const router = useRouter()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState('冲刺')
  const [showShareMenu, setShowShareMenu] = useState(false)
  const resultRef = useRef(null)

  useEffect(() => {
    const raw = localStorage.getItem('recommend_result')
    if (!raw) { router.replace('/'); return }
    setData(JSON.parse(raw))
    setLoading(false)
  }, [])

  const handleShare = async () => {
    if (navigator.share) {
      navigator.share({
        title: '山东美术高考志愿推荐',
        text: `综合分${data.composite_score}，位次${data.rank_estimate?.toLocaleString()}`,
        url: window.location.href,
      }).catch(() => {})
    } else {
      // 非移动端：复制文本
      const text = `山东美术高考志愿推荐\n综合分：${data.composite_score}  位次：${data.rank_estimate?.toLocaleString()}\n${TIERS.map(t => {
        const items = data[t === '冲刺' ? 'rush' : t === '稳妥' ? 'stable' : 'safe'] || []
        return `${t}(${items.length}所)：${items.slice(0, 3).map(i => i.school_name).join('、')}`
      }).join('\n')}\n\n数据来源：山东省教育招生考试院\n结果仅供参考`
      try {
        await navigator.clipboard.writeText(text)
        alert('推荐结果已复制，可分享给好友')
      } catch {
        alert('复制失败，请手动截图分享')
      }
    }
    setShowShareMenu(false)
  }

  const handleScreenshot = async () => {
    if (!resultRef.current) return
    try {
      const canvas = await html2canvas(resultRef.current, {
        backgroundColor: '#0f172a',
        scale: 2,
        useCORS: true,
        logging: false,
      })
      const link = document.createElement('a')
      link.download = `高考志愿推荐_${data.composite_score}分.png`
      link.href = canvas.toDataURL()
      link.click()
    } catch {
      alert('生成图片失败，请尝试截图')
    }
    setShowShareMenu(false)
  }

  if (loading) return <ResultSkeleton />
  if (!data) return null

  const currentKey = tab === '冲刺' ? 'rush' : tab === '稳妥' ? 'stable' : 'safe'
  const currentList = data[currentKey] || []
  const meta = TIER_META[tab]

  return (
    <div className="min-h-screen safe-top" ref={resultRef}>
      {/* 粘性顶栏 — 移动端紧凑版 */}
      <header className="border-b border-slate-800 bg-slate-900/95 sticky top-0 z-20 backdrop-blur-md safe-top">
        <div className="max-w-2xl mx-auto px-3 py-2 md:py-3 flex items-center justify-between">
          <button onClick={() => router.push('/')} className="text-xs text-slate-400 hover:text-white transition shrink-0">
            ← 重新填报
          </button>
          <div className="flex items-center gap-3 md:gap-5 text-[11px] md:text-xs overflow-x-auto scrollbar-thin">
            <div className="text-center shrink-0"><div className="text-slate-500">综合分</div><div className="font-bold text-white text-sm md:text-base">{data.composite_score}</div></div>
            <div className="w-px h-5 bg-slate-800 shrink-0" />
            <div className="text-center shrink-0"><div className="text-slate-500">位次</div><div className="font-bold text-white text-sm md:text-base">{data.rank_estimate?.toLocaleString()}</div></div>
          </div>
          {/* 分享按钮 */}
          <div className="relative shrink-0">
            <button onClick={() => setShowShareMenu(!showShareMenu)} className="touch-btn w-9 h-9 rounded-lg bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-400 hover:text-white text-sm">
              ↗
            </button>
            {showShareMenu && (
              <div className="absolute right-0 top-full mt-1 w-40 bg-slate-800 border border-slate-700 rounded-xl shadow-xl z-30 overflow-hidden">
                <button onClick={handleShare} className="w-full px-4 py-2.5 text-xs text-slate-300 hover:bg-slate-700 text-left">分享给好友</button>
                <button onClick={handleScreenshot} className="w-full px-4 py-2.5 text-xs text-slate-300 hover:bg-slate-700 text-left">保存为图片</button>
              </div>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-2xl mx-auto px-3 md:px-4 py-4 md:py-6">
        {/* Tab — 移动端可滑动 */}
        <div className="tab-scroll flex gap-2 mb-4 -mx-3 px-3">
          {TIERS.map(t => {
            const count = data[t === '冲刺' ? 'rush' : t === '稳妥' ? 'stable' : 'safe']?.length || 0
            const isActive = tab === t
            return (
              <button
                key={t}
                onClick={() => setTab(t)}
                className={`shrink-0 w-[30vw] min-w-[100px] py-2.5 md:py-3 rounded-xl text-xs md:text-sm font-medium transition text-center ${
                  isActive ? `bg-slate-800 border border-slate-600 ${TIER_META[t].tab}` : 'text-slate-500 border border-transparent'
                }`}
              >
                <div className="font-bold text-sm md:text-base">{t}</div>
                <div className={`text-lg md:text-xl font-bold ${isActive ? TIER_META[t].tab : 'text-slate-600'}`}>{count}</div>
                <div className="text-[10px] text-slate-500 mt-0.5">{TIER_META[t].desc}</div>
              </button>
            )
          })}
        </div>

        {/* 同分去向 — 只在当前有数据时展示 */}
        {tab === '稳妥' && <div className="mb-4"><PeerDestinations rank={data.rank_estimate} /></div>}

        {/* 推荐列表 */}
        <div className="space-y-3 md:space-y-4">
          {currentList.length === 0 && (
            <div className="card p-8 md:p-12 text-center">
              <div className="text-slate-500 mb-2 text-sm">暂无{tab}推荐</div>
              <div className="text-xs text-slate-600">
                {tab === '冲刺' ? '当前成绩与更高层次院校尚有差距，可切换其他档次查看' :
                 tab === '保底' ? '建议增加更低分段院校数据以获得保底推荐' :
                 '可调整输入条件获取更多推荐'}
              </div>
            </div>
          )}

          {currentList.map((item) => {
            const yearRanks = Object.values(item.stats || {}).map(s => s.min_rank).filter(Boolean)
            const avgRank = yearRanks.length > 0 ? Math.round(yearRanks.reduce((a, b) => a + b, 0) / yearRanks.length) : 0
            const counts = Object.values(item.stats || {}).map(s => s.enrollment_count).filter(Boolean)
            const enrollmentTrend = counts.length >= 2 ? (counts[counts.length - 1] - counts[0]) : 0
            const enrollmentTag = enrollmentTrend > 0
              ? { text: `扩招${enrollmentTrend}人`, color: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20' }
              : enrollmentTrend < 0
              ? { text: `缩招${Math.abs(enrollmentTrend)}人`, color: 'text-red-400 bg-red-500/10 border-red-500/20' }
              : null

            return (
              <div key={`${item.school_id}-${item.major_id}`} className={`card p-4 md:p-5 border-l-4 ${meta.border}`}>
                {/* 头部 */}
                <div className="flex items-start justify-between mb-3 gap-2">
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-1.5 flex-wrap mb-1">
                      <h3 className="text-sm md:text-base font-bold text-white truncate">{item.school_name}</h3>
                      {item.tier_tag?.split(',').map(t => t.trim()).filter(Boolean).slice(0, 2).map(t => (
                        <span key={t} className="badge bg-blue-500/10 text-blue-400 border border-blue-500/20 text-[10px]">{t}</span>
                      ))}
                    </div>
                    <div className="flex items-center gap-1.5 flex-wrap text-[10px] md:text-xs text-slate-500">
                      <span>{item.city}</span>
                      <span className="badge bg-slate-800 text-slate-400 border border-slate-700">{item.major_name}</span>
                      <RiskBadge probability={item.probability} tier={tab} />
                      {enrollmentTag && <span className={`badge ${enrollmentTag.color}`}>{enrollmentTag.text}</span>}
                    </div>
                  </div>
                  <div className="text-right shrink-0">
                    <div className={`text-lg md:text-xl font-bold ${meta.text}`}>{item.probability}%</div>
                    <div className="text-[10px] text-slate-600">录取概率</div>
                  </div>
                </div>

                {/* 概率条 */}
                <div className="mb-3"><ProbabilityBar value={item.probability} /></div>

                {/* 移动端：位次对比 + 趋势图垂直堆叠；桌面端：并排 */}
                <div className="space-y-3 md:space-y-0 md:grid md:grid-cols-2 md:gap-4 mb-3">
                  <RankComparison userRank={data.rank_estimate} avgRank={avgRank} tier={tab} />
                  <TrendChart stats={item.stats} />
                </div>

                {/* 推荐理由 */}
                <div className="bg-slate-800/50 rounded-xl p-3 md:p-4">
                  <div className="text-[10px] md:text-xs text-slate-500 mb-1">志愿老师分析</div>
                  <p className="text-xs md:text-sm text-slate-300 leading-relaxed">{item.reason}</p>
                </div>

                {/* 历年数据脚注 */}
                <div className="mt-2 flex gap-2 text-[10px] text-slate-600 overflow-x-auto scrollbar-thin">
                  {Object.entries(item.stats || {}).map(([year, s]) => (
                    <span key={year} className="shrink-0 bg-slate-800/50 rounded px-2 py-1">
                      {year.replace('year_', '')}年 {s.min_composite}分 {s.min_rank}位 招{s.enrollment_count}人
                    </span>
                  ))}
                </div>
              </div>
            )
          })}
        </div>

        {/* 可信度模块 */}
        <div className="mt-6">
          <DataCredibility />
        </div>

        <DisclaimerFooter compact />
      </main>
    </div>
  )
}
