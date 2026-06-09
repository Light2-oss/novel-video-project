import { motion } from 'framer-motion'

const VIDEO_TYPES = [
  {
    id: 'short',
    label: '短视频',
    duration: '15-60秒',
    icon: (
      <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    )
  },
  {
    id: 'douyin',
    label: '抖音视频',
    duration: '15-30秒',
    icon: (
      <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    )
  },
  {
    id: 'long',
    label: '长视频',
    duration: '1-5分钟',
    icon: (
      <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 4v16M17 4v16M3.08 4.58a3.6 3.6 0 014.24 0l2.28 3.42a3.6 3.6 0 003.44 1.5h4.2a3.6 3.6 0 003.44-1.5l2.28-3.42a3.6 3.6 0 014.24 0M3 18h18M4 18h16v2H4v-2z" />
      </svg>
    )
  }
]

function VideoTypeSelector({ value, onChange }) {
  return (
    <div className="grid grid-cols-3 gap-4">
      {VIDEO_TYPES.map(type => (
        <motion.div
          key={type.id}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={() => onChange(type.id)}
          className={`video-type-card glass-card p-4 text-center ${
            value === type.id ? 'selected' : ''
          }`}
        >
          <div className={`w-14 h-14 rounded-xl mx-auto mb-3 flex items-center justify-center ${
            value === type.id
              ? 'bg-gradient-to-br from-secondary to-accent'
              : 'bg-surface'
          }`}>
            <div className={value === type.id ? 'text-white' : 'text-gray-400'}>
              {type.icon}
            </div>
          </div>
          <p className="font-medium mb-1">{type.label}</p>
          <p className="text-xs text-gray-500">{type.duration}</p>
        </motion.div>
      ))}
    </div>
  )
}

export default VideoTypeSelector
