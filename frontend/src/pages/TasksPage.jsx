import { useState, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { getTasks, deleteTask, getVideoUrl } from '../api'
import TaskCard from '../components/TaskCard'
import VideoModal from '../components/VideoModal'
import TaskLogModal from '../components/TaskLogModal'

function TasksPage() {
  const [tasks, setTasks] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedVideo, setSelectedVideo] = useState(null)
  const [selectedLogTask, setSelectedLogTask] = useState(null)
  const [filter, setFilter] = useState('all')

  const fetchTasks = useCallback(async () => {
    try {
      const data = await getTasks()
      setTasks(data.tasks)
    } catch (error) {
      console.error('Failed to fetch tasks:', error)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchTasks()
    const interval = setInterval(fetchTasks, 3000)
    return () => clearInterval(interval)
  }, [fetchTasks])

  const handleDelete = async (taskId) => {
    try {
      await deleteTask(taskId)
      setTasks(prev => prev.filter(t => t.id !== taskId))
    } catch (error) {
      console.error('Failed to delete task:', error)
    }
  }

  const handlePreview = (task) => {
    if (task.status === 'completed' && task.outputFilename) {
      setSelectedVideo(getVideoUrl(task.outputFilename))
    }
  }

  const handleShowLog = (task) => {
    setSelectedLogTask(task)
  }

  const filteredTasks = tasks.filter(task => {
    if (filter === 'all') return true
    if (filter === 'completed') return task.status === 'completed'
    if (filter === 'processing') return task.status === 'processing' || task.status === 'pending'
    if (filter === 'failed') return task.status === 'failed'
    return true
  })

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
          className="w-12 h-12 border-4 border-secondary border-t-transparent rounded-full"
        />
      </div>
    )
  }

  return (
    <div>
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center justify-between mb-8"
      >
        <div>
          <p className="text-gray-400 mt-1">共 {tasks.length} 个任务</p>
        </div>

        {/* Filter */}
        <div className="flex gap-2">
          {[
            { key: 'all', label: '全部' },
            { key: 'completed', label: '已完成' },
            { key: 'processing', label: '处理中' },
            { key: 'failed', label: '失败' },
          ].map(f => (
            <button
              key={f.key}
              onClick={() => setFilter(f.key)}
              className={`px-4 py-2 rounded-full text-sm transition-all ${
                filter === f.key
                  ? 'bg-gradient-to-r from-secondary to-accent text-white'
                  : 'bg-surface text-gray-400 hover:text-white'
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>
      </motion.div>

      {/* Tasks Grid */}
      {filteredTasks.length === 0 ? (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="glass-card p-12 text-center"
        >
          <svg className="w-16 h-16 mx-auto text-gray-600 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
          </svg>
          <p className="text-gray-400">暂无任务</p>
          <p className="text-gray-500 text-sm mt-2">去生成页面创建你的第一个视频吧</p>
        </motion.div>
      ) : (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          <AnimatePresence mode="popLayout">
            {filteredTasks.map((task, index) => (
              <motion.div
                key={task.id}
                layout
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.9 }}
                transition={{ delay: index * 0.05 }}
              >
                <TaskCard
                  task={task}
                  onDelete={() => handleDelete(task.id)}
                  onPreview={() => handlePreview(task)}
                  onShowLog={() => handleShowLog(task)}
                />
              </motion.div>
            ))}
          </AnimatePresence>
        </motion.div>
      )}

      {/* Video Modal */}
      <AnimatePresence>
        {selectedVideo && (
          <VideoModal
            url={selectedVideo}
            onClose={() => setSelectedVideo(null)}
          />
        )}
      </AnimatePresence>

      {/* Log Modal */}
      <AnimatePresence>
        {selectedLogTask && (
          <TaskLogModal
            task={selectedLogTask}
            onClose={() => setSelectedLogTask(null)}
          />
        )}
      </AnimatePresence>
    </div>
  )
}

export default TasksPage
