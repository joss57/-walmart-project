import { useState, useEffect } from 'react'
// Resolve JSON as a build asset so Vite copies it to dist and returns a URL
// The relative path walks from src/hooks -> project root
import statsUrl from '../../walmart_statistics.json?url'
import statsRaw from '../../walmart_statistics.json?raw'

export function useData() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true)
        // Use base-aware path so it works when hosted under a subpath (e.g., GitHub Pages)
        const baseUrl = (import.meta && import.meta.env && import.meta.env.BASE_URL) ? import.meta.env.BASE_URL : '/'
        const resourcePath = `${baseUrl.replace(/\/$/, '')}/walmart_statistics.json`

        // First, try to use the bundled raw JSON (no network dependency)
        try {
          let bundled = statsRaw
          bundled = bundled
            .replace(/:\s*NaN(\s*[},])/g, ': null$1')
            .replace(/:\s*Infinity(\s*[},])/g, ': null$1')
            .replace(/:\s*-Infinity(\s*[},])/g, ': null$1')
          const parsed = JSON.parse(bundled)
          setData(parsed)
          setError(null)
          return
        } catch (_) {}

        // Prefer relative path so it works under subpaths and most static hosts
        let response = await fetch('walmart_statistics.json')
        // Fallback to build-resolved asset URL (Vite hashed path in dist)
        if (!response.ok) {
          response = await fetch(statsUrl)
        }
        // Fallback to base-aware path
        if (!response.ok) {
          response = await fetch(resourcePath)
        }
        // Final fallback to root
        if (!response.ok) {
          response = await fetch('/walmart_statistics.json')
        }
        
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`)
        }
        
        // Some generators may emit NaN/Infinity which is invalid JSON for browsers.
        // Parse as text first, sanitize, then JSON.parse.
        let raw = await response.text()
        // Replace bare NaN/Infinity/-Infinity with null to keep structure consistent.
        raw = raw
          .replace(/:\s*NaN(\s*[},])/g, ': null$1')
          .replace(/:\s*Infinity(\s*[},])/g, ': null$1')
          .replace(/:\s*-Infinity(\s*[},])/g, ': null$1')
        const jsonData = JSON.parse(raw)
        setData(jsonData)
        setError(null)
      } catch (err) {
        console.error('Error fetching data:', err)
        setError(
          `Failed to load walmart_statistics.json (${err && err.message ? err.message : 'unknown error'}). ` +
          'Ensure the file is deployed to the site root or the correct base path, and that the host serves static JSON. '
        )
        // Fallback data for development
        setData({
          statistics: {
            monthly_sales: {
              count: 35,
              mean: 200000000,
              median: 190000000,
              std: 30000000,
              min: 160000000,
              max: 290000000,
              range: 130000000,
              q1: 180000000,
              q2: 190000000,
              q3: 220000000,
              iqr: 40000000,
              sum: 7000000000
            },
            correlation: {
              temperature_weekly_sales: -0.234
            },
            seasonal: {
              peak_month: 'December',
              peak_value: 250000000,
              lowest_month: 'January',
              lowest_value: 170000000,
              seasonal_variation: 35.2
            },
            quarterly: {
              q1_sales: 600000000,
              q2_sales: 700000000,
              q3_sales: 650000000,
              q4_sales: 800000000,
              best_quarter: 4,
              worst_quarter: 1
            },
            yoy_growth: 12.5
          },
          chart_data: {
            monthly_trend: Array.from({ length: 35 }, (_, i) => ({
              Month_Str: `2020-${String(i + 1).padStart(2, '0')}`,
              Total_Sales: 180000000 + Math.random() * 100000000
            })),
            temperature_scatter: Array.from({ length: 100 }, () => ({
              Temperature: 20 + Math.random() * 60,
              Weekly_Sales: 1000000 + Math.random() * 1000000,
              Temp_Category: ['Very Cold', 'Cold', 'Moderate', 'Warm', 'Hot'][Math.floor(Math.random() * 5)]
            })),
            revenue_by_category: [
              { category: 'Electronics', total_revenue: 2568902000 },
              { category: 'Toys', total_revenue: 1450084000 },
              { category: 'Grocery', total_revenue: 1367503000 },
              { category: 'Clothing', total_revenue: 1082787000 },
              { category: 'Home', total_revenue: 267943800 }
            ],
            top_stores: Array.from({ length: 20 }, (_, i) => ({
              store_id: i + 1,
              total_revenue: 200000000 + Math.random() * 400000000
            })),
            top_products: Array.from({ length: 20 }, (_, i) => ({
              product_name: `Product_${i + 1}`,
              qty_sold: 100 + Math.random() * 900,
              revenue: 1000000 + Math.random() * 200000000
            }))
          }
        })
      } finally {
        setLoading(false)
      }
    }

    fetchData()
  }, [])

  return { data, loading, error }
}

