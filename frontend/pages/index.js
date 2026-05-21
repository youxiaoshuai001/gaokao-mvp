import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import axios from 'axios'
import DisclaimerFooter from '../components/DisclaimerFooter'

const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function Home() {
  const router = useRouter()
  const [majors, setMajors] = useState([])
  const [majorsLoading, setMajorsLoading] = useState(true)
  const [form, setForm] = useState({
    major_score: '',
    culture_score: '',
    rank: '',
    preferred_majors: [],
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [fieldErrors, setFieldErrors] = useState({})

  useEffect(() => {
    axios.get(`${API}/api/majors`)
      .then(res => setMajors(res.data))
      .catch(() => {})
      .finally(() => setMajorsLoading(false))
  }, [])

  const compositeScore = (Number(form.major_score) && Number(form.culture_score))
    ? (Number(form.major_score) * 1.25 + Number(form.culture_score) * 0.5).toFixed(1)
    : null

  const toggleMajor = (id) => {
    setForm(prev => ({
      ...prev,
      preferred_majors: prev.preferred_majors.includes(id)
        ? prev.preferred_majors.filter(m => m !== id)
        : [...prev.preferred_majors, id],
    }))
  }

  const validate = () => {
    const errors = {}
    if (!form.major_score || Number(form.major_score) < 0 || Number(form.major_score) > 300)
      errors.major_score = '请输入 0-300 之间的分数'
    if (!form.culture_score || Number(form.culture_score) < 0 || Number(form.culture_score) > 750)
      errors.culture_score = '请输入 0-750 之间的分数'
    if (!form.rank || Number(form.rank) < 1)
      errors.rank = '请输入有效位次'
    setFieldErrors(errors)
    return Object.keys(errors).length === 0
  }

  const handleSubmit = async () => {
    setError('')
    if (!validate()) return
    setLoading(true)
    try {
      const res = await axios.post(`${API}/api/recommend`, {
        major_score: Number(form.major_score),
        culture_score: Number(form.culture_score),
        rank: Number(form.rank),
        preferred_majors: form.preferred_majors.length > 0 ? form.preferred_majors : null,
      })
      localStorage.setItem('recommend_result', JSON.stringify(res.data))
      router.push('/result')
    } catch (e) {
      setError(e.response?.data?.detail || '推荐服务异常，请稍后重试')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen safe-top">
      {/* 精简顶栏 — 移动端更紧凑 */}
      <header className="border-b border-slate-800 safe-top">
        <div className="max-w-2xl mx-auto px-4 py-2.5 md:py-3 flex items-center gap-2.5">
          <div className="w-7 h-7 md:w-8 md:h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white text-xs md:text-sm font-bold shrink-0">
            G
          </div>
          <div className="min-w-0">
            <h1 className="text-sm md:text-base font-bold text-white truncate">山东美术高考志愿推荐</h1>
            <p className="text-[10px] md:text-xs text-slate-500">艺术类 · 综合分 · 智能分析</p>
          </div>
        </div>
      </header>

      <main className="max-w-2xl mx-auto px-3 md:px-4 py-4 md:py-6">
        {/* 表单卡片 */}
        <div className="card p-4 md:p-6">
          <div className="mb-5">
            <h2 className="text-base md:text-lg font-bold text-white">填写高考信息</h2>
            <p className="text-xs text-slate-500 mt-0.5">输入成绩，获取专属志愿推荐方案</p>
          </div>

          <div className="space-y-4 md:space-y-5">
            {/* 专业分 */}
            <div>
              <label className="block text-xs md:text-sm text-slate-300 mb-1.5 font-medium">
                美术专业统考成绩
                <span className="text-slate-500 ml-1.5 font-normal">满分 300</span>
              </label>
              <input
                type="number" min={0} max={300}
                inputMode="numeric"
                placeholder="输入专业统考分数"
                value={form.major_score}
                onChange={e => setForm({ ...form, major_score: e.target.value })}
                className="touch-btn w-full bg-slate-800 border border-slate-700 rounded-xl px-4 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500/50 transition text-sm"
              />
              {fieldErrors.major_score && <p className="text-xs text-red-400 mt-1">{fieldErrors.major_score}</p>}
            </div>

            {/* 文化分 */}
            <div>
              <label className="block text-xs md:text-sm text-slate-300 mb-1.5 font-medium">
                高考文化成绩
                <span className="text-slate-500 ml-1.5 font-normal">满分 750</span>
              </label>
              <input
                type="number" min={0} max={750}
                inputMode="numeric"
                placeholder="输入高考文化分数"
                value={form.culture_score}
                onChange={e => setForm({ ...form, culture_score: e.target.value })}
                className="touch-btn w-full bg-slate-800 border border-slate-700 rounded-xl px-4 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500/50 transition text-sm"
              />
              {fieldErrors.culture_score && <p className="text-xs text-red-400 mt-1">{fieldErrors.culture_score}</p>}
            </div>

            {/* 位次 */}
            <div>
              <label className="block text-xs md:text-sm text-slate-300 mb-1.5 font-medium">
                综合分位次
                <span className="text-slate-500 ml-1.5 font-normal">全省排名</span>
              </label>
              <input
                type="number" min={1}
                inputMode="numeric"
                placeholder="输入综合分全省排名"
                value={form.rank}
                onChange={e => setForm({ ...form, rank: e.target.value })}
                className="touch-btn w-full bg-slate-800 border border-slate-700 rounded-xl px-4 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500/50 transition text-sm"
              />
              {fieldErrors.rank && <p className="text-xs text-red-400 mt-1">{fieldErrors.rank}</p>}
            </div>

            {/* 专业选择 */}
            <div>
              <label className="block text-xs md:text-sm text-slate-300 mb-2 font-medium">
                意向专业
                <span className="text-slate-500 ml-1.5 font-normal">可选，多选</span>
              </label>
              {majorsLoading ? (
                <div className="flex flex-wrap gap-1.5">
                  {[1,2,3,4,5].map(i => <div key={i} className="skeleton h-8 w-20 rounded-lg" />)}
                </div>
              ) : (
                <div className="flex flex-wrap gap-1.5">
                  {majors.map(m => (
                    <button
                      key={m.id}
                      onClick={() => toggleMajor(m.id)}
                      className={`touch-btn px-3 py-1.5 rounded-lg text-xs md:text-sm transition ${
                        form.preferred_majors.includes(m.id)
                          ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30'
                          : 'bg-slate-800 text-slate-400 border border-slate-700'
                      }`}
                    >
                      {m.name}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* 实时综合分 — 移动端简洁展示 */}
            {compositeScore && (
              <div className="bg-slate-800/50 rounded-xl px-4 py-3 flex items-center justify-between">
                <span className="text-xs text-slate-400">预估综合分</span>
                <span className="text-lg font-bold text-blue-400">{compositeScore}</span>
              </div>
            )}

            {/* 错误提示 */}
            {error && (
              <div className="bg-red-500/10 border border-red-500/20 rounded-xl px-4 py-2.5 text-red-400 text-xs md:text-sm">
                {error}
              </div>
            )}

            {/* 提交按钮 */}
            <button
              onClick={handleSubmit}
              disabled={loading}
              className="touch-btn w-full py-3 md:py-3.5 rounded-xl font-semibold text-white bg-blue-600 hover:bg-blue-500 active:bg-blue-700 transition disabled:opacity-50 text-sm"
            >
              {loading ? '正在分析数据...' : '开始智能推荐'}
            </button>
          </div>
        </div>

        {/* 底部信息 — 移动端简化版 */}
        <div className="mt-4 card p-3 md:p-4">
          <div className="text-xs text-slate-400 space-y-1">
            <div className="flex justify-between"><span className="text-slate-500">省份</span><span>山东省</span></div>
            <div className="flex justify-between"><span className="text-slate-500">类别</span><span>美术类（统考）</span></div>
            <div className="flex justify-between"><span className="text-slate-500">院校</span><span>33 所</span></div>
            <div className="flex justify-between"><span className="text-slate-500">数据年份</span><span>2022-2024</span></div>
          </div>
        </div>

        <DisclaimerFooter compact />
      </main>
    </div>
  )
}
