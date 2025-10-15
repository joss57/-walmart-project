import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Brain, TrendingUp, AlertTriangle, Lightbulb, Target, Zap } from 'lucide-react'

const InsightsPanel = ({ data }) => {
  const [activeInsight, setActiveInsight] = useState(0)

  const formatNumber = (num) => {
    if (num >= 1e9) return (num / 1e9).toFixed(1) + 'B'
    if (num >= 1e6) return (num / 1e6).toFixed(1) + 'M'
    if (num >= 1e3) return (num / 1e3).toFixed(0) + 'K'
    return num.toFixed(0)
  }

  const insights = [
    {
      id: 'temperature',
      title: 'Temperature Impact Analysis',
      icon: TrendingUp,
      type: 'success',
      description: 'Temperature shows a moderate correlation with weekly sales performance.',
      details: `The correlation coefficient of ${data?.statistics?.correlation?.temperature_weekly_sales?.toFixed(3) || '0.000'} indicates a ${Math.abs(data?.statistics?.correlation?.temperature_weekly_sales || 0) > 0.3 ? 'significant' : 'weak'} relationship between weather and sales.`,
      recommendations: [
        'Implement weather-based inventory management',
        'Adjust marketing campaigns based on temperature forecasts',
        'Optimize store operations for seasonal patterns'
      ],
      metrics: {
        'Correlation': data?.statistics?.correlation?.temperature_weekly_sales?.toFixed(3) || '0.000',
        'Significance': Math.abs(data?.statistics?.correlation?.temperature_weekly_sales || 0) > 0.3 ? 'High' : 'Low',
        'Impact': 'Moderate'
      }
    },
    {
      id: 'seasonal',
      title: 'Seasonal Performance Insights',
      icon: Target,
      type: 'info',
      description: 'Clear seasonal patterns identified in sales data with significant variation.',
      details: `Peak sales occur in ${data?.statistics?.seasonal?.peak_month || 'N/A'} with ${formatNumber(data?.statistics?.seasonal?.peak_value || 0)} average sales, while the lowest month is ${data?.statistics?.seasonal?.lowest_month || 'N/A'} with ${formatNumber(data?.statistics?.seasonal?.lowest_value || 0)}. The seasonal variation is ${data?.statistics?.seasonal?.seasonal_variation?.toFixed(1) || '0'}%.`,
      recommendations: [
        'Plan inventory for peak season demand',
        'Develop off-season marketing strategies',
        'Implement seasonal staffing adjustments'
      ],
      metrics: {
        'Peak Month': data?.statistics?.seasonal?.peak_month || 'N/A',
        'Peak Value': `$${formatNumber(data?.statistics?.seasonal?.peak_value || 0)}`,
        'Variation': `${data?.statistics?.seasonal?.seasonal_variation?.toFixed(1) || '0'}%`
      }
    },
    {
      id: 'growth',
      title: 'Growth Trend Analysis',
      icon: Zap,
      type: 'warning',
      description: 'Year-over-year growth shows positive trends with room for optimization.',
      details: `The year-over-year growth rate is ${data?.statistics?.yoy_growth?.toFixed(1) || 'N/A'}%, indicating ${data?.statistics?.yoy_growth > 10 ? 'strong' : 'moderate'} performance. The best performing quarter is Q${data?.statistics?.quarterly?.best_quarter || 'N/A'} with ${formatNumber(data?.statistics?.quarterly?.[`q${data?.statistics?.quarterly?.best_quarter}_sales`] || 0)} in sales.`,
      recommendations: [
        'Focus on underperforming quarters',
        'Replicate successful quarter strategies',
        'Set realistic growth targets'
      ],
      metrics: {
        'YoY Growth': `${data?.statistics?.yoy_growth?.toFixed(1) || 'N/A'}%`,
        'Best Quarter': `Q${data?.statistics?.quarterly?.best_quarter || 'N/A'}`,
        'Performance': data?.statistics?.yoy_growth > 10 ? 'Strong' : 'Moderate'
      }
    },
    {
      id: 'volatility',
      title: 'Sales Volatility Assessment',
      icon: AlertTriangle,
      type: 'danger',
      description: 'Monthly sales show significant variability requiring attention.',
      details: `The standard deviation of ${formatNumber(data?.statistics?.monthly_sales?.std || 0)} indicates ${data?.statistics?.monthly_sales?.std > data?.statistics?.monthly_sales?.mean * 0.2 ? 'high' : 'low'} volatility. The range between minimum and maximum sales is ${formatNumber(data?.statistics?.monthly_sales?.range || 0)}.`,
      recommendations: [
        'Implement demand forecasting systems',
        'Diversify revenue streams',
        'Create buffer inventory for volatility'
      ],
      metrics: {
        'Std Deviation': `$${formatNumber(data?.statistics?.monthly_sales?.std || 0)}`,
        'Range': `$${formatNumber(data?.statistics?.monthly_sales?.range || 0)}`,
        'Volatility': data?.statistics?.monthly_sales?.std > data?.statistics?.monthly_sales?.mean * 0.2 ? 'High' : 'Low'
      }
    },
    {
      id: 'optimization',
      title: 'Performance Optimization',
      icon: Lightbulb,
      type: 'success',
      description: 'Multiple optimization opportunities identified across different metrics.',
      details: `The data reveals several areas for improvement including temperature-based strategies, seasonal planning, and volatility management. The correlation analysis provides actionable insights for weather-dependent operations.`,
      recommendations: [
        'Implement AI-powered demand forecasting',
        'Create dynamic pricing strategies',
        'Develop weather-responsive marketing campaigns',
        'Optimize inventory management systems'
      ],
      metrics: {
        'Opportunities': 'Multiple',
        'Priority': 'High',
        'Impact': 'Significant'
      }
    }
  ]

  const getTypeColor = (type) => {
    switch (type) {
      case 'success': return 'from-green-500 to-emerald-500'
      case 'info': return 'from-blue-500 to-cyan-500'
      case 'warning': return 'from-yellow-500 to-orange-500'
      case 'danger': return 'from-red-500 to-pink-500'
      default: return 'from-gray-500 to-slate-500'
    }
  }

  const getTypeBgColor = (type) => {
    switch (type) {
      case 'success': return 'bg-green-500/10 border-green-500/30'
      case 'info': return 'bg-blue-500/10 border-blue-500/30'
      case 'warning': return 'bg-yellow-500/10 border-yellow-500/30'
      case 'danger': return 'bg-red-500/10 border-red-500/30'
      default: return 'bg-gray-500/10 border-gray-500/30'
    }
  }

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <h2 className="text-3xl font-bold gradient-text mb-2">AI-Powered Insights</h2>
        <p className="text-gray-400">Advanced analytics and intelligent recommendations</p>
      </motion.div>

      {/* Insight Navigation */}
      <motion.div
        className="glass rounded-2xl p-6 border border-white/10"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1, duration: 0.5 }}
      >
        <div className="flex flex-wrap gap-3">
          {insights.map((insight, index) => (
            <motion.button
              key={insight.id}
              onClick={() => setActiveInsight(index)}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all duration-200 ${
                activeInsight === index
                  ? `${getTypeBgColor(insight.type)} text-white`
                  : 'hover:bg-white/10 text-gray-400 hover:text-white'
              }`}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <insight.icon className="w-4 h-4" />
              <span className="text-sm font-medium">{insight.title}</span>
            </motion.button>
          ))}
        </div>
      </motion.div>

      {/* Active Insight */}
      <AnimatePresence mode="wait">
        <motion.div
          key={activeInsight}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -20 }}
          transition={{ duration: 0.3 }}
          className="space-y-6"
        >
          {insights[activeInsight] && (
            <>
              {/* Main Insight Card */}
              <motion.div
                className={`glass rounded-2xl p-8 border ${getTypeBgColor(insights[activeInsight].type)} relative overflow-hidden`}
                initial={{ scale: 0.95 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.1 }}
              >
                <div className="absolute inset-0 bg-gradient-to-br from-white/5 to-transparent" />
                <div className="hologram absolute inset-0" />
                
                <div className="relative z-10">
                  {(() => { /* resolve dynamic icon safely for JSX */
                    const ActiveIcon = insights[activeInsight]?.icon
                    return null
                  })()}
                  <div className="flex items-start space-x-4 mb-6">
                    <div className={`p-3 rounded-xl bg-gradient-to-r ${getTypeColor(insights[activeInsight].type)} bg-opacity-20`}>
                      {(() => { const ActiveIcon = insights[activeInsight]?.icon; return ActiveIcon ? <ActiveIcon className="w-6 h-6 text-white" /> : null })()}
                    </div>
                    <div className="flex-1">
                      <h3 className="text-2xl font-bold text-white mb-2">
                        {insights[activeInsight].title}
                      </h3>
                      <p className="text-gray-300 text-lg">
                        {insights[activeInsight].description}
                      </p>
                    </div>
                  </div>

                  <div className="mb-6">
                    <p className="text-gray-400 leading-relaxed">
                      {insights[activeInsight].details}
                    </p>
                  </div>

                  {/* Metrics */}
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                    {Object.entries(insights[activeInsight].metrics).map(([key, value]) => (
                      <motion.div
                        key={key}
                        className="glass rounded-lg p-4 text-center"
                        whileHover={{ scale: 1.05 }}
                      >
                        <p className="text-sm text-gray-400 mb-1">{key}</p>
                        <p className="text-lg font-bold text-white">{value}</p>
                      </motion.div>
                    ))}
                  </div>
                </div>
              </motion.div>

              {/* Recommendations */}
              <motion.div
                className="glass rounded-2xl p-6 border border-white/10"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 }}
              >
                <h4 className="text-xl font-semibold text-white mb-4 flex items-center space-x-2">
                  <Brain className="w-5 h-5 text-primary-400" />
                  <span>Recommendations</span>
                </h4>
                <div className="space-y-3">
                  {insights[activeInsight].recommendations.map((recommendation, index) => (
                    <motion.div
                      key={index}
                      className="flex items-start space-x-3 p-3 rounded-lg bg-white/5 hover:bg-white/10 transition-colors"
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.3 + index * 0.1 }}
                    >
                      <div className="w-2 h-2 bg-primary-400 rounded-full mt-2 flex-shrink-0" />
                      <p className="text-gray-300">{recommendation}</p>
                    </motion.div>
                  ))}
                </div>
              </motion.div>
            </>
          )}
        </motion.div>
      </AnimatePresence>
    </div>
  )
}

export default InsightsPanel

