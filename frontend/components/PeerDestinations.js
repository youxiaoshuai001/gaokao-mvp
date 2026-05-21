/** 同分去向模块：与你位次相近考生的常见录取院校 */
import { useState, useEffect } from 'react'
import axios from 'axios'

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function PeerDestinations({ rank }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!rank) return
    axios.get(`${API}/api/peer-destinations`, { params: { rank, range_pct: 0.2 } })
      .then(res => setData(res.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [rank])

  if (loading) {
    return (
      <div className="card p-4">
        <div className="skeleton h-4 w-32 mb-3" />
        <div className="space-y-2">
          {[1,2,3].map(i => <div key={i} className="skeleton h-8 w-full rounded-lg" />)}
        </div>
      </div>
    )
  }

  if (!data?.destinations?.length) return null

  return (
    <div className="card p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-sm font-bold text-white">与你位次相近考生去向</h3>
        <span className="text-[10px] text-slate-500">位次约{data.range}</span>
      </div>
      <div className="space-y-2">
        {data.destinations.slice(0, 6).map((d, i) => (
          <div key={d.school_id} className="flex items-center gap-3 bg-slate-800/50 rounded-lg px-3 py-2">
            <span className="text-xs text-slate-600 w-4 shrink-0">{i + 1}</span>
            <span className="text-sm text-slate-200 flex-1 truncate">{d.school_name}</span>
            <div className="flex items-center gap-2">
              <div className="w-16 h-1.5 bg-slate-700 rounded-full overflow-hidden">
                <div className="h-full bg-blue-500/60 rounded-full" style={{ width: `${Math.min(d.ratio * 3, 100)}%` }} />
              </div>
              <span className="text-xs text-slate-500 w-8 text-right">{d.ratio}%</span>
            </div>
          </div>
        ))}
      </div>
      <div className="mt-2 text-[10px] text-slate-600">*基于近3年录取数据统计，仅供参考</div>
    </div>
  )
}
