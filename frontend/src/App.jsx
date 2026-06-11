import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import GeneratePage from './pages/GeneratePage'
import TasksPage from './pages/TasksPage'
import NovelsPage from './pages/NovelsPage'
import ImagesPage from './pages/ImagesPage'
import MusicPage from './pages/MusicPage'
import StatsOverviewPage from './pages/StatsOverviewPage'
import GeneralSettingsPage from './pages/GeneralSettingsPage'
import ApiSettingsPage from './pages/ApiSettingsPage'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/generate" replace />} />

          {/* 视频制作 */}
          <Route path="generate" element={<GeneratePage />} />
          <Route path="tasks" element={<TasksPage />} />

          {/* 素材管理 */}
          <Route path="assets/novels" element={<NovelsPage />} />
          <Route path="assets/images" element={<ImagesPage />} />
          <Route path="assets/music" element={<MusicPage />} />

          {/* 数据统计 */}
          <Route path="stats/overview" element={<StatsOverviewPage />} />

          {/* 系统设置 */}
          <Route path="settings/general" element={<GeneralSettingsPage />} />
          <Route path="settings/api" element={<ApiSettingsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
