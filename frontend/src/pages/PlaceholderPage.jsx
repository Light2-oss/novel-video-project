import { motion } from 'framer-motion'

function PlaceholderPage({ title, description, icon }) {
  return (
    <div className="flex items-center justify-center min-h-[60vh]">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass-card p-12 text-center max-w-md"
      >
        <div className="w-20 h-20 mx-auto mb-6 rounded-2xl bg-gradient-to-br from-secondary/20 to-accent/20 flex items-center justify-center">
          {icon}
        </div>
        <h2 className="text-xl font-semibold text-white mb-3">{title}</h2>
        <p className="text-gray-400 text-sm leading-relaxed">{description}</p>
        <div className="mt-6 px-4 py-2 rounded-lg bg-secondary/10 text-secondary text-sm inline-block">
          功能开发中...
        </div>
      </motion.div>
    </div>
  )
}

export default PlaceholderPage
