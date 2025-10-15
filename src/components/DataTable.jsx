import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { Search, Filter, Download, Eye, EyeOff } from 'lucide-react'

const DataTable = ({ data }) => {
  const [searchTerm, setSearchTerm] = useState('')
  const [visibleColumns, setVisibleColumns] = useState({
    monthly: true,
    temperature: true,
    categories: true,
    stores: true,
    products: true
  })

  const formatNumber = (num) => {
    if (num >= 1e9) return (num / 1e9).toFixed(1) + 'B'
    if (num >= 1e6) return (num / 1e6).toFixed(1) + 'M'
    if (num >= 1e3) return (num / 1e3).toFixed(0) + 'K'
    return num.toFixed(0)
  }

  const monthlyData = data?.chart_data?.monthly_trend || []
  const temperatureData = data?.chart_data?.temperature_scatter || []
  const categoryData = data?.chart_data?.revenue_by_category || []
  const storeData = data?.chart_data?.top_stores || []
  const productData = data?.chart_data?.top_products || []

  const toggleColumn = (column) => {
    setVisibleColumns(prev => ({
      ...prev,
      [column]: !prev[column]
    }))
  }

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <h2 className="text-3xl font-bold gradient-text mb-2">Data Explorer</h2>
        <p className="text-gray-400">Interactive data tables with advanced filtering</p>
      </motion.div>

      {/* Controls */}
      <motion.div
        className="glass rounded-2xl p-6 border border-white/10"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1, duration: 0.5 }}
      >
        <div className="flex flex-col md:flex-row gap-4 items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search data..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10 pr-4 py-2 bg-dark-800 border border-white/20 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
            <button className="flex items-center space-x-2 px-4 py-2 bg-primary-500/20 border border-primary-500/30 rounded-lg text-primary-400 hover:bg-primary-500/30 transition-colors">
              <Filter className="w-4 h-4" />
              <span>Filter</span>
            </button>
          </div>
          
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <span className="text-sm text-gray-400">Columns:</span>
              {Object.entries(visibleColumns).map(([key, value]) => (
                <button
                  key={key}
                  onClick={() => toggleColumn(key)}
                  className={`flex items-center space-x-1 px-3 py-1 rounded-lg text-xs transition-colors ${
                    value 
                      ? 'bg-accent-500/20 text-accent-400 border border-accent-500/30' 
                      : 'bg-gray-500/20 text-gray-400 border border-gray-500/30'
                  }`}
                >
                  {value ? <Eye className="w-3 h-3" /> : <EyeOff className="w-3 h-3" />}
                  <span className="capitalize">{key}</span>
                </button>
              ))}
            </div>
            <button className="flex items-center space-x-2 px-4 py-2 bg-secondary-500/20 border border-secondary-500/30 rounded-lg text-secondary-400 hover:bg-secondary-500/30 transition-colors">
              <Download className="w-4 h-4" />
              <span>Export</span>
            </button>
          </div>
        </div>
      </motion.div>

      {/* Monthly Sales Data */}
      {visibleColumns.monthly && (
        <motion.div
          className="glass rounded-2xl p-6 border border-white/10"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2, duration: 0.5 }}
        >
          <h3 className="text-xl font-semibold text-white mb-4 flex items-center space-x-2">
            <div className="w-2 h-2 bg-primary-400 rounded-full animate-pulse" />
            <span>Monthly Sales Data</span>
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-white/10">
                  <th className="text-left py-3 px-4 text-sm font-medium text-gray-400">Month</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-400">Total Sales</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-400">Growth</th>
                </tr>
              </thead>
              <tbody>
                {monthlyData.slice(0, 10).map((row, index) => (
                  <motion.tr
                    key={row.Month_Str}
                    className="border-b border-white/5 hover:bg-white/5 transition-colors"
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                  >
                    <td className="py-3 px-4 text-white">{row.Month_Str}</td>
                    <td className="py-3 px-4 text-right text-white font-mono">
                      ${formatNumber(row.Total_Sales)}
                    </td>
                    <td className="py-3 px-4 text-right">
                      <span className={`text-sm ${index > 0 && row.Total_Sales > monthlyData[index - 1]?.Total_Sales ? 'text-green-400' : 'text-red-400'}`}>
                        {index > 0 ? 
                          `${((row.Total_Sales - monthlyData[index - 1].Total_Sales) / monthlyData[index - 1].Total_Sales * 100).toFixed(1)}%` 
                          : '-'
                        }
                      </span>
                    </td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>
        </motion.div>
      )}

      {/* Temperature Data */}
      {visibleColumns.temperature && (
        <motion.div
          className="glass rounded-2xl p-6 border border-white/10"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3, duration: 0.5 }}
        >
          <h3 className="text-xl font-semibold text-white mb-4 flex items-center space-x-2">
            <div className="w-2 h-2 bg-orange-400 rounded-full animate-pulse" />
            <span>Temperature vs Sales</span>
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-white/10">
                  <th className="text-left py-3 px-4 text-sm font-medium text-gray-400">Temperature (°F)</th>
                  <th className="text-right py-3 px-4 text-sm font-medium text-gray-400">Weekly Sales</th>
                  <th className="text-left py-3 px-4 text-sm font-medium text-gray-400">Category</th>
                </tr>
              </thead>
              <tbody>
                {temperatureData.slice(0, 10).map((row, index) => (
                  <motion.tr
                    key={index}
                    className="border-b border-white/5 hover:bg-white/5 transition-colors"
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                  >
                    <td className="py-3 px-4 text-white">{row.Temperature.toFixed(1)}</td>
                    <td className="py-3 px-4 text-right text-white font-mono">
                      ${formatNumber(row.Weekly_Sales)}
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-1 rounded-full text-xs ${
                        row.Temp_Category === 'Hot' ? 'bg-red-500/20 text-red-400' :
                        row.Temp_Category === 'Warm' ? 'bg-orange-500/20 text-orange-400' :
                        row.Temp_Category === 'Moderate' ? 'bg-yellow-500/20 text-yellow-400' :
                        row.Temp_Category === 'Cold' ? 'bg-blue-500/20 text-blue-400' :
                        'bg-purple-500/20 text-purple-400'
                      }`}>
                        {row.Temp_Category}
                      </span>
                    </td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>
        </motion.div>
      )}

      {/* Category Data */}
      {visibleColumns.categories && (
        <motion.div
          className="glass rounded-2xl p-6 border border-white/10"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4, duration: 0.5 }}
        >
          <h3 className="text-xl font-semibold text-white mb-4 flex items-center space-x-2">
            <div className="w-2 h-2 bg-purple-400 rounded-full animate-pulse" />
            <span>Revenue by Category</span>
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {categoryData.map((category, index) => (
              <motion.div
                key={category.category}
                className="glass rounded-lg p-4 border border-white/10"
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: index * 0.1 }}
                whileHover={{ scale: 1.05 }}
              >
                <h4 className="text-white font-medium mb-2">{category.category}</h4>
                <p className="text-2xl font-bold text-primary-400 font-mono">
                  ${formatNumber(category.total_revenue)}
                </p>
                <div className="mt-2 w-full bg-gray-700 rounded-full h-2">
                  <div 
                    className="bg-gradient-to-r from-primary-500 to-secondary-500 h-2 rounded-full transition-all duration-1000"
                    style={{ 
                      width: `${(category.total_revenue / Math.max(...categoryData.map(c => c.total_revenue))) * 100}%` 
                    }}
                  />
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>
      )}
    </div>
  )
}

export default DataTable

