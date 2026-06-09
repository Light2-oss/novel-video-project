import { Outlet, NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'

function Layout() {
  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="glass sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Logo */}
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              className="flex items-center gap-3"
            >
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-secondary to-accent flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </div>
              <h1 className="text-xl font-bold gradient-text">小说转视频</h1>
            </motion.div>

            {/* Navigation */}
            <nav className="flex gap-2">
              <NavLink
                to="/generate"
                className={({ isActive }) =>
                  `px-5 py-2 rounded-full transition-all duration-300 ${
                    isActive
                      ? 'bg-gradient-to-r from-secondary to-accent text-white'
                      : 'text-gray-400 hover:text-white hover:bg-surface-light'
                  }`
                }
              >
                生成视频
              </NavLink>
              <NavLink
                to="/tasks"
                className={({ isActive }) =>
                  `px-5 py-2 rounded-full transition-all duration-300 ${
                    isActive
                      ? 'bg-gradient-to-r from-secondary to-accent text-white'
                      : 'text-gray-400 hover:text-white hover:bg-surface-light'
                  }`
                }
              >
                任务列表
              </NavLink>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        <Outlet />
      </main>
    </div>
  )
}

export default Layout
