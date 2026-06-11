import { Outlet, useLocation } from 'react-router-dom'
import { motion } from 'framer-motion'
import Sidebar from './Sidebar'
import { useState } from 'react'

const PAGE_TITLES = {
  '/generate': '生成视频',
  '/tasks': '任务列表',
  '/assets/novels': '小说库',
  '/assets/images': '图片素材',
  '/assets/music': '背景音乐',
  '/stats/overview': '数据概览',
  '/settings/general': '基本设置',
  '/settings/api': 'API 配置',
}

function Layout() {
  const [collapsed, setCollapsed] = useState(false)
  const location = useLocation()
  const pageTitle = PAGE_TITLES[location.pathname] || ''

  return (
    <div className="admin-layout">
      {/* Sidebar */}
      <Sidebar collapsed={collapsed} onToggle={() => setCollapsed(!collapsed)} />

      {/* Main Area */}
      <div className={`admin-main ${collapsed ? 'admin-main-expanded' : ''}`}>
        {/* Top Header */}
        <header className="admin-header">
          <div className="flex items-center gap-4">
            <h1 className="text-xl font-semibold text-white">{pageTitle}</h1>
          </div>
          <div className="flex items-center gap-4">
            {/* Breadcrumb */}
            <div className="hidden md:flex items-center gap-2 text-sm text-gray-400">
              <span>首页</span>
              <span>/</span>
              <span className="text-gray-200">{pageTitle}</span>
            </div>
            {/* User Avatar */}
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-secondary to-accent flex items-center justify-center text-white text-sm font-medium">
              A
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="admin-content">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.25 }}
          >
            <Outlet />
          </motion.div>
        </main>
      </div>
    </div>
  )
}

export default Layout
