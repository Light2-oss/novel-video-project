import { motion } from 'framer-motion'
import { formatDuration } from './TaskLogModal'

const STATUS_CONFIG = {
  pending: { color: 'bg-yellow-500', label: '等待中' },
  processing: { color: 'bg-blue-500', label: '生成中' },
  completed: { color: 'bg-green-500', label: '已完成' },
  failed: { color: 'bg-red-500', label: '失败' }
}

const VIDEO_TYPE_LABELS = {
  short: '短视频',
  douyin: '抖音视频',
  long: '长视频',
  fanqie_ai: '番茄AI',
  anime: '动漫'
}

function TaskCard({ task, onDelete, onPreview, onShowLog }) {
  const statusConfig = STATUS_CONFIG[task.status] || STATUS_CONFIG.pending

  const formatDate = (dateStr) => {
    const date = new Date(dateStr)
    return date.toLocaleString('zh-CN', {
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const durationText = formatDuration(task.duration)

  return (
    <div className="glass-card overflow-hidden group">
      {/* Thumbnail / Preview Area */}
      <div className="relative aspect-video bg-gradient-to-br from-surface to-primary flex items-center justify-center">
        {task.status === 'completed' ? (
          <motion.button
            whileHover={{ scale: 1.05 }}
            onClick={onPreview}
            className="absolute inset-0 flex items-center justify-center bg-black/30 opacity-0 group-hover:opacity-100 transition-opacity"
          >
            <div className="w-16 h-16 rounded-full bg-white/20 backdrop-blur flex items-center justify-center">
              <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 24 24">
                <path d="M8 5v14l11-7z" />
              </svg>
            </div>
          </motion.button>
        ) : task.status === 'processing' ? (
          <div className="flex flex-col items-center">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
              className="w-12 h-12 border-4 border-secondary border-t-transparent rounded-full mb-3"
            />
            <span className="text-sm text-gray-400">生成中 {task.progress}%</span>
          </div>
        ) : task.status === 'failed' ? (
          <div className="flex flex-col items-center text-red-400/60">
            <svg className="w-14 h-14 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
            <span className="text-xs">生成失败</span>
          </div>
        ) : (
          <div className="text-gray-600">
            <svg className="w-16 h-16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
            </svg>
          </div>
        )}

        {/* Status Badge */}
        <div className="absolute top-3 right-3">
          <span className={`px-2 py-1 rounded-full text-xs font-medium ${statusConfig.color} text-white`}>
            {statusConfig.label}
          </span>
        </div>

        {/* Progress Bar */}
        {task.status === 'processing' && (
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gray-700">
            <motion.div
              className="h-full bg-gradient-to-r from-secondary to-accent"
              initial={{ width: 0 }}
              animate={{ width: `${task.progress}%` }}
              transition={{ duration: 0.5 }}
            />
          </div>
        )}
      </div>

      {/* Info */}
      <div className="p-4">
        <h3 className="font-medium text-white truncate mb-1" title={task.filename}>
          {task.filename}
        </h3>
        <div className="flex items-center gap-2 text-sm text-gray-400 mb-3">
          <span>{VIDEO_TYPE_LABELS[task.videoType] || task.videoType}</span>
          <span className="text-gray-600">·</span>
          <span>{formatDate(task.createdAt)}</span>
          {durationText && (
            <>
              <span className="text-gray-600">·</span>
              <span className={`flex items-center gap-1 ${task.status === 'failed' ? 'text-red-400' : 'text-secondary'}`}>
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                {durationText}
              </span>
            </>
          )}
        </div>

        {/* Actions */}
        <div className="flex gap-2">
          {task.status === 'completed' && (
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={onPreview}
              className="flex-1 py-2 rounded-lg bg-gradient-to-r from-secondary to-accent text-white text-sm font-medium"
            >
              预览
            </motion.button>
          )}
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={onShowLog}
            className="py-2 px-3 rounded-lg bg-white/5 text-gray-400 text-sm hover:bg-white/10 hover:text-white transition-colors"
            title="查看日志"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={onDelete}
            className="py-2 px-3 rounded-lg bg-red-500/20 text-red-400 text-sm hover:bg-red-500/30"
            title="删除"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
          </motion.button>
        </div>
      </div>
    </div>
  )
}

export default TaskCard
