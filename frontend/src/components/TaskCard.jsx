import { motion } from 'framer-motion'

const STATUS_CONFIG = {
  pending: { color: 'bg-yellow-500', label: '等待中' },
  processing: { color: 'bg-blue-500', label: '生成中' },
  completed: { color: 'bg-green-500', label: '已完成' },
  failed: { color: 'bg-red-500', label: '失败' }
}

const VIDEO_TYPE_LABELS = {
  short: '短视频',
  douyin: '抖音视频',
  long: '长视频'
}

function TaskCard({ task, onDelete, onPreview }) {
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
        <p className="text-sm text-gray-400 mb-3">
          {VIDEO_TYPE_LABELS[task.videoType]} · {formatDate(task.createdAt)}
        </p>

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
            onClick={onDelete}
            className="py-2 px-4 rounded-lg bg-red-500/20 text-red-400 text-sm hover:bg-red-500/30"
          >
            删除
          </motion.button>
        </div>
      </div>
    </div>
  )
}

export default TaskCard
