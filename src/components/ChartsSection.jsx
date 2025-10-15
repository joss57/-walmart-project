import React from 'react'
import { motion } from 'framer-motion'
import { 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  ScatterChart,
  Scatter,
  Area,
  AreaChart,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar
} from 'recharts'
import { TrendingUp, BarChart3, PieChart as PieChartIcon, ScatterChart as ScatterChartIcon } from 'lucide-react'

const ChartsSection = ({ data, type = 'overview' }) => {
  const formatNumber = (num) => {
    if (num >= 1e9) return (num / 1e9).toFixed(1) + 'B'
    if (num >= 1e6) return (num / 1e6).toFixed(1) + 'M'
    if (num >= 1e3) return (num / 1e3).toFixed(0) + 'K'
    return num.toFixed(0)
  }

  const colors = {
    primary: '#3b82f6',
    secondary: '#8b5cf6',
    accent: '#10b981',
    warning: '#f59e0b',
    danger: '#ef4444',
    info: '#06b6d4'
  }

  const chartData = data?.chart_data || {}
  const statistics = data?.statistics || {}

  const monthlyData = chartData.monthly_trend || []
  const temperatureData = chartData.temperature_scatter || []
  const categoryData = chartData.revenue_by_category || []
  const storeData = chartData.top_stores || []
  const productData = chartData.top_products || []

  const charts = [
    {
      title: 'Monthly Sales Trend',
      icon: TrendingUp,
      component: (
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={monthlyData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis 
              dataKey="Month_Str" 
              stroke="#9ca3af"
              fontSize={12}
            />
            <YAxis 
              stroke="#9ca3af"
              fontSize={12}
              tickFormatter={formatNumber}
            />
            <Tooltip 
              contentStyle={{
                backgroundColor: '#1f2937',
                border: '1px solid #374151',
                borderRadius: '8px',
                color: '#fff'
              }}
              formatter={(value) => [formatNumber(value), 'Sales']}
            />
            <Line 
              type="monotone" 
              dataKey="Total_Sales" 
              stroke={colors.primary}
              strokeWidth={3}
              dot={{ fill: colors.primary, strokeWidth: 2, r: 4 }}
              activeDot={{ r: 6, stroke: colors.primary, strokeWidth: 2 }}
            />
          </LineChart>
        </ResponsiveContainer>
      )
    },
    {
      title: 'Temperature vs Sales Correlation',
      icon: ScatterChartIcon,
      component: (
        <ResponsiveContainer width="100%" height={300}>
          <ScatterChart data={temperatureData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis 
              type="number" 
              dataKey="Temperature" 
              name="Temperature"
              stroke="#9ca3af"
              fontSize={12}
            />
            <YAxis 
              type="number" 
              dataKey="Weekly_Sales" 
              name="Weekly Sales"
              stroke="#9ca3af"
              fontSize={12}
              tickFormatter={formatNumber}
            />
            <Tooltip 
              contentStyle={{
                backgroundColor: '#1f2937',
                border: '1px solid #374151',
                borderRadius: '8px',
                color: '#fff'
              }}
              formatter={(value, name) => [formatNumber(value), name]}
            />
            <Scatter 
              dataKey="Weekly_Sales" 
              fill={colors.secondary}
              fillOpacity={0.6}
            />
          </ScatterChart>
        </ResponsiveContainer>
      )
    },
    {
      title: 'Revenue by Category',
      icon: PieChartIcon,
      component: (
        <ResponsiveContainer width="100%" height={300}>
          <PieChart>
            <Pie
              data={categoryData}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
              outerRadius={80}
              fill="#8884d8"
              dataKey="total_revenue"
            >
              {categoryData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={Object.values(colors)[index % Object.values(colors).length]} />
              ))}
            </Pie>
            <Tooltip 
              contentStyle={{
                backgroundColor: '#1f2937',
                border: '1px solid #374151',
                borderRadius: '8px',
                color: '#fff'
              }}
              formatter={(value) => [formatNumber(value), 'Revenue']}
            />
          </PieChart>
        </ResponsiveContainer>
      )
    },
    {
      title: 'Top Stores Performance',
      icon: BarChart3,
      component: (
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={storeData.slice(0, 10)}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis 
              dataKey="store_id" 
              stroke="#9ca3af"
              fontSize={12}
            />
            <YAxis 
              stroke="#9ca3af"
              fontSize={12}
              tickFormatter={formatNumber}
            />
            <Tooltip 
              contentStyle={{
                backgroundColor: '#1f2937',
                border: '1px solid #374151',
                borderRadius: '8px',
                color: '#fff'
              }}
              formatter={(value) => [formatNumber(value), 'Revenue']}
            />
            <Bar 
              dataKey="total_revenue" 
              fill={colors.accent}
              radius={[4, 4, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      )
    },
    {
      title: 'Statistical Summary',
      icon: BarChart3,
      component: (
        <ResponsiveContainer width="100%" height={300}>
          <RadarChart data={[
            { subject: 'Mean', A: statistics.monthly_sales?.mean || 0, fullMark: 300000000 },
            { subject: 'Std Dev', A: statistics.monthly_sales?.std || 0, fullMark: 50000000 },
            { subject: 'Correlation', A: Math.abs(statistics.correlation?.temperature_weekly_sales || 0) * 100000000, fullMark: 100000000 },
            { subject: 'Seasonal', A: statistics.seasonal?.seasonal_variation || 0, fullMark: 50 },
            { subject: 'Growth', A: Math.abs(statistics.yoy_growth || 0), fullMark: 20 },
            { subject: 'Range', A: statistics.monthly_sales?.range || 0, fullMark: 200000000 }
          ]}>
            <PolarGrid stroke="#374151" />
            <PolarAngleAxis dataKey="subject" stroke="#9ca3af" fontSize={12} />
            <PolarRadiusAxis stroke="#9ca3af" fontSize={12} />
            <Radar
              name="Metrics"
              dataKey="A"
              stroke={colors.primary}
              fill={colors.primary}
              fillOpacity={0.3}
              strokeWidth={2}
            />
          </RadarChart>
        </ResponsiveContainer>
      )
    },
    {
      title: 'Product Performance',
      icon: BarChart3,
      component: (
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={productData.slice(0, 10)} layout="horizontal">
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis 
              type="number"
              stroke="#9ca3af"
              fontSize={12}
            />
            <YAxis 
              type="category"
              dataKey="product_name" 
              stroke="#9ca3af"
              fontSize={12}
            />
            <Tooltip 
              contentStyle={{
                backgroundColor: '#1f2937',
                border: '1px solid #374151',
                borderRadius: '8px',
                color: '#fff'
              }}
              formatter={(value) => [value, 'Quantity']}
            />
            <Bar 
              dataKey="qty_sold" 
              fill={colors.warning}
              radius={[0, 4, 4, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      )
    }
  ]

  return (
    <div className="space-y-8">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <h2 className="text-3xl font-bold gradient-text mb-2">Advanced Analytics</h2>
        <p className="text-gray-400">Comprehensive data visualization with futuristic design</p>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {charts.map((chart, index) => (
          <motion.div
            key={chart.title}
            className="glass rounded-2xl p-6 border border-white/10 relative overflow-hidden"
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
            
            {/* Header */}
            <div className="relative z-10 flex items-center space-x-3 mb-6">
              <div className="p-2 rounded-lg bg-gradient-to-r from-primary-500/20 to-secondary-500/20">
                <chart.icon className="w-5 h-5 text-primary-400" />
              </div>
              <h3 className="text-xl font-semibold text-white">{chart.title}</h3>
            </div>

            {/* Chart */}
            <div className="relative z-10">
              {chart.component}
            </div>

            {/* Floating Elements */}
            <div className="absolute top-4 right-4 w-2 h-2 bg-primary-400/50 rounded-full animate-pulse" />
            <div className="absolute bottom-4 left-4 w-1 h-1 bg-secondary-400/50 rounded-full animate-pulse" style={{ animationDelay: '1s' }} />
          </motion.div>
        ))}
      </div>
    </div>
  )
}

export default ChartsSection

