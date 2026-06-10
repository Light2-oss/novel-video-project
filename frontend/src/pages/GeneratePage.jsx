import { useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import { uploadFile, createTask } from '../api'
import FileUpload from '../components/FileUpload'
import ParameterForm from '../components/ParameterForm'
import VideoTypeSelector from '../components/VideoTypeSelector'
import ProgressRing from '../components/ProgressRing'

function GeneratePage() {
  const [file, setFile] = useState(null)
  const [uploadedFilename, setUploadedFilename] = useState('')
  const [videoType, setVideoType] = useState('douyin')
  const [params, setParams] = useState({
    segmentLength: 150,
    imageStyle: '唯美插画',
    voiceType: '女声温柔',
    speed: 1.0,
    bgMusic: '轻音乐',
    volume: 80,
    resolution: '1080p'
  })
  const [isGenerating, setIsGenerating] = useState(false)
  const [currentTaskId, setCurrentTaskId] = useState(null)
  const [progress, setProgress] = useState(0)
  const [message, setMessage] = useState({ type: '', text: '' })

  const handleFileSelect = useCallback(async (selectedFile) => {
    try {
      setMessage({ type: '', text: '' })
      const result = await uploadFile(selectedFile)
      setFile(selectedFile)
      setUploadedFilename(result.filename)
      setMessage({ type: 'success', text: `已上传: ${result.originalName}` })
    } catch (error) {
      setMessage({ type: 'error', text: error.message })
    }
  }, [])

  const handleGenerate = useCallback(async () => {
    if (!uploadedFilename) {
      setMessage({ type: 'error', text: '请先上传小说文件' })
      return
    }

    try {
      setIsGenerating(true)
      setProgress(0)
      setMessage({ type: '', text: '' })

      const result = await createTask(uploadedFilename, videoType, params)
      setCurrentTaskId(result.taskId)

      // Poll for progress
      const pollInterval = setInterval(async () => {
        try {
          const statusRes = await fetch(`/api/tasks/${result.taskId}/status`)
          const status = await statusRes.json()

          if (status.status === 'completed') {
            setProgress(100)
            clearInterval(pollInterval)
            setIsGenerating(false)
            setMessage({ type: 'success', text: '生成完成！请到任务列表查看' })
          } else if (status.status === 'failed') {
            clearInterval(pollInterval)
            setIsGenerating(false)
            setMessage({ type: 'error', text: '生成失败' })
          } else {
            setProgress(status.progress || 0)
          }
        } catch (e) {
          clearInterval(pollInterval)
          setIsGenerating(false)
        }
      }, 2000)

    } catch (error) {
      setIsGenerating(false)
      setMessage({ type: 'error', text: error.message })
    }
  }, [uploadedFilename, videoType, params])

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      {/* Left Column - Upload & Config */}
      <motion.div
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.5 }}
        className="space-y-6"
      >
        {/* File Upload */}
        <div className="glass-card p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <span className="w-8 h-8 rounded-lg bg-gradient-to-br from-secondary to-accent flex items-center justify-center text-sm">1</span>
            上传小说
          </h2>
          <FileUpload onFileSelect={handleFileSelect} selectedFile={file} />
        </div>

        {/* Video Type */}
        <div className="glass-card p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <span className="w-8 h-8 rounded-lg bg-gradient-to-br from-secondary to-accent flex items-center justify-center text-sm">2</span>
            选择视频类型
          </h2>
          <VideoTypeSelector value={videoType} onChange={setVideoType} />
        </div>

        {/* Parameters */}
        <div className="glass-card p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <span className="w-8 h-8 rounded-lg bg-gradient-to-br from-secondary to-accent flex items-center justify-center text-sm">3</span>
            配置参数
          </h2>
          <ParameterForm value={params} onChange={setParams} />
        </div>
      </motion.div>

      {/* Right Column - Preview & Generate */}
      <motion.div
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.5 }}
        className="space-y-6"
      >
        {/* Preview Card */}
        <div className="glass-card p-6">
          <h2 className="text-lg font-semibold mb-4">生成预览</h2>

          <div className="bg-primary/50 rounded-xl p-4 mb-6">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-3 h-3 rounded-full bg-green-500"></div>
              <span className="text-sm text-gray-400">
                {uploadedFilename || '等待上传小说...'}
              </span>
            </div>
            <div className="flex items-center gap-3 mb-3">
              <div className="w-3 h-3 rounded-full bg-purple-500"></div>
              <span className="text-sm text-gray-400">
                视频类型: {videoType === 'douyin' ? '抖音短视频 (15-30秒)' : videoType === 'fanqie_ai' ? '番茄AI仿真人 (15-60秒)' : '动漫 (1-5分钟)'}
              </span>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-3 h-3 rounded-full bg-pink-500"></div>
              <span className="text-sm text-gray-400">
                分辨率: {params.resolution}
              </span>
            </div>
          </div>

          {/* Generate Button with Progress */}
          <div className="flex flex-col items-center">
            {isGenerating ? (
              <div className="flex flex-col items-center">
                <ProgressRing progress={progress} size={120} strokeWidth={8} />
                <p className="mt-4 text-gray-400">生成中... {progress}%</p>
              </div>
            ) : (
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleGenerate}
                disabled={!uploadedFilename}
                className="btn-gradient px-12 py-4 rounded-full text-lg font-semibold text-white w-full max-w-xs"
              >
                开始生成
              </motion.button>
            )}
          </div>
        </div>

        {/* Message */}
        {message.text && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className={`glass-card p-4 ${
              message.type === 'error' ? 'border-red-500/50' : 'border-green-500/50'
            }`}
          >
            <p className={message.type === 'error' ? 'text-red-400' : 'text-green-400'}>
              {message.text}
            </p>
          </motion.div>
        )}

        {/* Tips */}
        <div className="glass-card p-6">
          <h3 className="font-semibold mb-3 flex items-center gap-2">
            <svg className="w-5 h-5 text-secondary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            温馨提示
          </h3>
          <ul className="text-sm text-gray-400 space-y-2">
            <li>• 支持上传 TXT 格式的小说文件</li>
            <li>• 建议单文件大小不超过 10MB</li>
            <li>• 生成时间取决于小说长度和服务器性能</li>
            <li>• 生成完成后可在任务列表中预览和下载</li>
          </ul>
        </div>
      </motion.div>
    </div>
  )
}

export default GeneratePage
