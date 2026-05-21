/** 加载骨架屏 */
export function ResultSkeleton() {
  return (
    <div className="min-h-screen p-4">
      {/* 顶部概览 */}
      <div className="card p-5 mb-6 max-w-3xl mx-auto">
        <div className="flex justify-center gap-8">
          <div className="text-center">
            <div className="skeleton h-3 w-12 mx-auto mb-2" />
            <div className="skeleton h-8 w-20 mx-auto" />
          </div>
          <div className="w-px bg-slate-800" />
          <div className="text-center">
            <div className="skeleton h-3 w-12 mx-auto mb-2" />
            <div className="skeleton h-8 w-20 mx-auto" />
          </div>
        </div>
      </div>

      {/* Tab */}
      <div className="flex justify-center gap-2 mb-6 max-w-3xl mx-auto">
        {[1, 2, 3].map(i => (
          <div key={i} className="skeleton h-10 w-24 rounded-xl" />
        ))}
      </div>

      {/* 卡片列表 */}
      <div className="max-w-3xl mx-auto space-y-4">
        {[1, 2, 3].map(i => (
          <div key={i} className="card p-5">
            <div className="flex justify-between mb-4">
              <div>
                <div className="skeleton h-6 w-36 mb-2" />
                <div className="skeleton h-4 w-48" />
              </div>
              <div className="skeleton h-6 w-20 rounded-full" />
            </div>
            <div className="skeleton h-4 w-full mb-2" />
            <div className="skeleton h-4 w-3/4 mb-4" />
            <div className="skeleton h-2 w-full rounded-full mb-4" />
            <div className="flex gap-3">
              {[1, 2, 3].map(j => (
                <div key={j} className="skeleton h-16 w-20 rounded-lg" />
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export function HomeSkeleton() {
  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="card p-8 w-full max-w-lg">
        <div className="text-center mb-8">
          <div className="skeleton h-8 w-52 mx-auto mb-2" />
          <div className="skeleton h-4 w-36 mx-auto" />
        </div>
        <div className="space-y-5">
          {[1, 2, 3].map(i => (
            <div key={i}>
              <div className="skeleton h-4 w-20 mb-2" />
              <div className="skeleton h-12 w-full rounded-xl" />
            </div>
          ))}
          <div className="skeleton h-12 w-full rounded-xl" />
        </div>
      </div>
    </div>
  )
}
