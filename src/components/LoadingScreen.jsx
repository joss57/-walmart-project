import React from 'react'
import { motion } from 'framer-motion'
import { BarChart3, TrendingUp, Database, Brain } from 'lucide-react'

const LoadingScreen = () => {
  const icons = [BarChart3, TrendingUp, Database, Brain]
  
  return (
    <div className="min-h-screen bg-dark-900 flex items-center justify-center matrix-bg">
      <div className="text-center">
        <motion.div
          className="mb-8"
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
        >
          <div className="w-20 h-20 mx-auto relative">
            {icons.map((Icon, index) => (
              <motion.div
                key={index}
                className="absolute inset-0"
                animate={{ rotate: 360 }}
                transition={{
                  duration: 2,
                  repeat: Infinity,
                  ease: "linear",
                  delay: index * 0.5
                }}
              >
                <Icon 
                  className="w-8 h-8 text-primary-400" 
                  style={{
                    position: 'absolute',
                    top: '50%',
                    left: '50%',
                    transform: 'translate(-50%, -50%)',
                    transformOrigin: '0 0'
                  }}
                />
              </motion.div>
            ))}
          </div>
        </motion.div>
        
        <motion.h1 
          className="text-4xl font-bold gradient-text mb-4"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          Walmart Analytics
        </motion.h1>
        
        <motion.p 
          className="text-gray-400 text-lg mb-8"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.7 }}
        >
          Loading futuristic dashboard...
        </motion.p>
        
        <div className="flex justify-center space-x-2">
          {[0, 1, 2].map((i) => (
            <motion.div
              key={i}
              className="w-3 h-3 bg-primary-400 rounded-full"
              animate={{
                scale: [1, 1.5, 1],
                opacity: [0.5, 1, 0.5]
              }}
              transition={{
                duration: 1,
                repeat: Infinity,
                delay: i * 0.2
              }}
            />
          ))}
        </div>
      </div>
    </div>
  )
}

export default LoadingScreen

