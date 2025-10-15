import React from 'react'
import { motion } from 'framer-motion'
import { TrendingUp, DollarSign, Thermometer, Calendar, BarChart3, Target } from 'lucide-react'

const StatsGrid = ({ data }) => {
  const formatNumber = (num, decimals = 0) => {
    if (num >= 1e9) return (num / 1e9).toFixed(decimals) + 'B'
    if (num >= 1e6) return (num / 1e6).toFixed(decimals) + 'M'
    if (num >= 1e3) return (num / 1e3).toFixed(decimals) + 'K'
    return num.toFixed(decimals)
  }

  const stats = [
    {
      title: 'Total Revenue',
      value: formatNumber(data?.statistics?.monthly_sales?.sum || 0, 1),
      change: '+12.5%',
      icon: DollarSign,
      color: 'from-green-400 to-emerald-500',
      bgColor: 'bg-green-500/10',
      borderColor: 'border-green-500/30'
    },
    {
      title: 'Avg Monthly Sales',
      value: formatNumber(data?.statistics?.monthly_sales?.mean || 0, 0),
      change: '+8.3%',
      icon: BarChart3,
      color: 'from-blue-400 to-cyan-500',
      bgColor: 'bg-blue-500/10',
      borderColor: 'border-blue-500/30'
    },
    {
      title: 'Temperature Correlation',
      value: data?.statistics?.correlation?.temperature_weekly_sales?.toFixed(3) || '0.000',
      change: 'Moderate',
      icon: Thermometer,
      color: 'from-orange-400 to-red-500',
      bgColor: 'bg-orange-500/10',
      borderColor: 'border-orange-500/30'
    },
    {
      title: 'Peak Month',
      value: data?.statistics?.seasonal?.peak_month || 'N/A',
      change: formatNumber(data?.statistics?.seasonal?.peak_value || 0, 0),
      icon: Calendar,
      color: 'from-purple-400 to-pink-500',
      bgColor: 'bg-purple-500/10',
      borderColor: 'border-purple-500/30'
    },
    {
      title: 'Year-over-Year Growth',
      value: data?.statistics?.yoy_growth ? `${data.statistics.yoy_growth.toFixed(1)}%` : 'N/A',
      change: 'Strong',
      icon: TrendingUp,
      color: 'from-indigo-400 to-purple-500',
      bgColor: 'bg-indigo-500/10',
      borderColor: 'border-indigo-500/30'
    },
    {
      title: 'Seasonal Variation',
      value: data?.statistics?.seasonal?.seasonal_variation ? `${data.statistics.seasonal.seasonal_variation.toFixed(1)}%` : 'N/A',
      change: 'High',
      icon: Target,
      color: 'from-teal-400 to-cyan-500',
      bgColor: 'bg-teal-500/10',
      borderColor: 'border-teal-500/30'
    }
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {stats.map((stat, index) => (
        <motion.div
          key={stat.title}
          className={`glass rounded-2xl p-6 border ${stat.borderColor} ${stat.bgColor} relative overflow-hidden`}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: index * 0.1, duration: 0.5 }}
          whileHover={{ 
            scale: 1.02,
            boxShadow: '0 20px 40px rgba(0,0,0,0.1)'
          }}
        >
          {/* Animated Background */}
          <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-transparent" />
          
          {/* Hologram Effect */}
          <div className="hologram absolute inset-0" />
          
          {/* Content */}
          <div className="relative z-10">
            <div className="flex items-center justify-between mb-4">
              <div className={`p-3 rounded-xl bg-gradient-to-r ${stat.color} bg-opacity-20`}>
                <stat.icon className="w-6 h-6 text-white" />
              </div>
              <motion.span 
                className="text-sm font-medium text-green-400"
                animate={{ opacity: [0.5, 1, 0.5] }}
                transition={{ duration: 2, repeat: Infinity }}
              >
                {stat.change}
              </motion.span>
            </div>
            
            <h3 className="text-sm font-medium text-gray-400 mb-2">{stat.title}</h3>
            <motion.p 
              className="text-3xl font-bold text-white"
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
              transition={{ delay: index * 0.1 + 0.2 }}
            >
              {stat.value}
            </motion.p>
          </div>
          
          {/* Floating Elements */}
          <div className="absolute top-4 right-4 w-2 h-2 bg-white/20 rounded-full animate-pulse" />
          <div className="absolute bottom-4 left-4 w-1 h-1 bg-white/30 rounded-full animate-pulse" style={{ animationDelay: '1s' }} />
        </motion.div>
      ))}
    </div>
  )
}

export default StatsGrid

