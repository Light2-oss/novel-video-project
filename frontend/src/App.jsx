import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AnimatePresence } from 'framer-motion'
import GeneratePage from './pages/GeneratePage'
import TasksPage from './pages/TasksPage'
import Layout from './components/Layout'

function App() {
  return (
    <BrowserRouter>
      <AnimatePresence mode="wait">
        <Routes>
          <Route path="/" element={<Layout />}>
            <Route index element={<Navigate to="/generate" replace />} />
            <Route path="generate" element={<GeneratePage />} />
            <Route path="tasks" element={<TasksPage />} />
          </Route>
        </Routes>
      </AnimatePresence>
    </BrowserRouter>
  )
}

export default App
