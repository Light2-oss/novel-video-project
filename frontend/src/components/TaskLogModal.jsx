import { motion, AnimatePresence } from 'framer-motion'

function formatDuration(seconds) {
  if (!seconds && seconds !== 0) return null
  if (seconds < 60) return `${seconds}秒`
  const min = Math.floor(seconds / 60)
  const sec = seconds % 60
  if (min < 60) return `${min}分${sec}秒`
  const hr = Math.floor(min / 60)
  const rm = min % 60
  return `${hr}时${rm}分${sec}秒`
}

function TaskLogModal({ task, onClose }) {
  if (!task) return null

  const logs = task.logs || '暂无日志'
  const logLines = logs.split('\n').filter(l => l.trim())

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
      onClick={onClose}
    >
      {/* Backdrop */}
      <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" />

      {/* Modal */}
      <motion.div
        initial={{ opacity: 0, scale: 0.95, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.95, y: 20 }}
        onClick={(e) => e.stopPropagation()}
        className="relative w-full max-w-3xl max-h-[80vh] glass-card overflow-hidden flex flex-col"
      >
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-white/10">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-secondary to-accent flex items-center justify-center">
              <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <div>
              <h3 className="text-white font-semibold">生成日志</h3>
              <p className="text-sm text-gray-400">{task.filename}</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {/* Duration Badge */}
            {task.duration != null && (
              <span className="px-3 py-1 rounded-full text-xs font-medium bg-secondary/20 text-secondary">
                耗时: {formatDuration(task.duration)}
              </span>
            )}
            {/* Status Badge */}
            <span className={`px-3 py-1 rounded-full text-xs font-medium ${
              task.status === 'completed' ? 'bg-green-500/20 text-green-400' :
              task.status === 'failed' ? 'bg-red-500/20 text-red-400' :
              task.status === 'processing' ? 'bg-blue-500/20 text-blue-400' :
              'bg-yellow-500/20 text-yellow-400'
            }`}>
              {task.status === 'completed' ? '已完成' :
               task.status === 'failed' ? '失败' :
               task.status === 'processing' ? '生成中' : '等待中'}
            </span>
            {/* Close Button */}
            <button
              onClick={onClose}
              className="w-8 h-8 rounded-lg bg-white/5 hover:bg-white/10 flex items-center justify-center transition-colors"
            >
              <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>

        {/* Log Content */}
        <div className="flex-1 overflow-auto p-6">
          {logLines.length === 0 ? (
            <div className="flex items-center justify-center h-full text-gray-500">
              暂无日志记录
            </div>
          ) : (
            <div className="space-y-1 font-mono text-sm">
              {logLines.map((line, index) => {
                let lineColor = 'text-gray-400'
                if (line.includes('[ERROR]') || line.includes('[STDERR]')) {
                  lineColor = 'text-red-400'
                } else if (line.includes('[INFO]')) {
                  lineColor = 'text-gray-300'
                } else if (line.includes('[STDOUT]')) {
                  lineColor = 'text-blue-300'
                }

                return (
                  <div
                    key={index}
                    className={`py-0.5 px-2 rounded hover:bg-white/5 ${lineColor}`}
                  >
                    {line}
                  </div>
                )
              })}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-3 border-t border-white/10 flex items-center justify-between">
          <span className="text-xs text-gray-500">
            共 {logLines.length} 条日志
          </span>
          <button
            onClick={() => {
              const text = logLines.join('\n')
              navigator.clipboard.writeText(text).then(() => {
                // Simple feedback - could add toast notification
              })
            }}
            className="px-3 py-1.5 rounded-lg text-xs text-gray-400 bg-white/5 hover:bg-white/10 transition-colors flex items-center gap-1.5"
          >
            <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
            </svg>
            复制日志
          </button>
        </div>
      </motion.div>
    </motion.div>
  )
}

export { formatDuration }
export default TaskLogModal
