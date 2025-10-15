import React from 'react'
import { motion } from 'framer-motion'
import { Menu, BarChart3, Settings, Bell, User } from 'lucide-react'

const Header = ({ onMenuClick, activeTab }) => {
  const tabs = [
    { id: 'overview', label: 'Overview', icon: BarChart3 },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
    { id: 'data', label: 'Data', icon: BarChart3 },
    { id: 'insights', label: 'Insights', icon: BarChart3 }
  ]

  return (
    <motion.header 
      className="glass border-b border-white/10 px-6 py-4"
      initial={{ y: -100, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5 }}
    >
      <div className="flex items-center justify-between">
        {/* Left Side */}
        <div className="flex items-center space-x-4">
          <button
            onClick={onMenuClick}
            className="p-2 rounded-lg glass hover:bg-white/20 transition-all duration-200"
          >
            <Menu className="w-6 h-6 text-white" />
          </button>
          
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-gradient-to-r from-primary-500 to-secondary-500 rounded-lg flex items-center justify-center">
              <BarChart3 className="w-5 h-5 text-white" />
            </div>
            <h1 className="text-xl font-bold gradient-text">Walmart Analytics</h1>
          </div>
        </div>

        {/* Center - Tab Navigation */}
        <div className="hidden md:flex items-center space-x-1 glass rounded-lg p-1">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-all duration-200 ${
                activeTab === tab.id
                  ? 'bg-primary-500 text-white shadow-glow'
                  : 'text-gray-400 hover:text-white hover:bg-white/10'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Right Side */}
        <div className="flex items-center space-x-3">
          <button className="p-2 rounded-lg glass hover:bg-white/20 transition-all duration-200 relative">
            <Bell className="w-5 h-5 text-white" />
            <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full animate-pulse" />
          </button>
          
          <button className="p-2 rounded-lg glass hover:bg-white/20 transition-all duration-200">
            <Settings className="w-5 h-5 text-white" />
          </button>
          
          <div className="w-8 h-8 bg-gradient-to-r from-accent-500 to-primary-500 rounded-full flex items-center justify-center">
            <User className="w-5 h-5 text-white" />
          </div>
        </div>
      </div>
    </motion.header>
  )
}

export default Header

