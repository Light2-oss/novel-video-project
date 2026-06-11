import PlaceholderPage from './PlaceholderPage'

const icon = (
  <svg className="w-10 h-10 text-secondary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
  </svg>
)

function MusicPage() {
  return (
    <PlaceholderPage
      title="背景音乐"
      description="管理视频生成可用的背景音乐素材，支持上传、预览和分类管理。"
      icon={icon}
    />
  )
}

export default MusicPage
