import PlaceholderPage from './PlaceholderPage'

const icon = (
  <svg className="w-10 h-10 text-secondary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
  </svg>
)

function ApiSettingsPage() {
  return (
    <PlaceholderPage
      title="API 配置"
      description="配置第三方 API 密钥，包括 TTS 语音合成、AI 图片生成、视频合成等服务的接口配置。"
      icon={icon}
    />
  )
}

export default ApiSettingsPage
