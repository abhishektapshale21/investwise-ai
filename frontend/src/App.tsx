import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import ProtectedRoute from './components/ProtectedRoute'
import Landing from './pages/Landing'
import Login from './pages/Login'
import Signup from './pages/Signup'
import ProfileSetup from './pages/ProfileSetup'
import Dashboard from './pages/Dashboard'
import Goals from './pages/Goals'
import InvestmentPlan from './pages/InvestmentPlan'
import Simulator from './pages/Simulator'
import AIAdvisor from './pages/AIAdvisor'
import Settings from './pages/Settings'
import MarketIntelligence from './pages/MarketIntelligence'
import MarketNews from './pages/MarketNews'
import StockAnalyzer from './pages/StockAnalyzer'
import MutualFundAnalyzer from './pages/MutualFundAnalyzer'
import ModelPerformance from './pages/ModelPerformance'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />

      <Route path="/profile" element={<ProtectedRoute><ProfileSetup /></ProtectedRoute>} />
      <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="/stock-analyzer" element={<ProtectedRoute><StockAnalyzer /></ProtectedRoute>} />
      <Route path="/mutual-fund-analyzer" element={<ProtectedRoute><MutualFundAnalyzer /></ProtectedRoute>} />
      <Route path="/market-intelligence" element={<ProtectedRoute><MarketIntelligence /></ProtectedRoute>} />
      <Route path="/market-news" element={<ProtectedRoute><MarketNews /></ProtectedRoute>} />
      <Route path="/model-performance" element={<ProtectedRoute><ModelPerformance /></ProtectedRoute>} />
      <Route path="/goals" element={<ProtectedRoute><Goals /></ProtectedRoute>} />
      <Route path="/investment-plan" element={<ProtectedRoute><InvestmentPlan /></ProtectedRoute>} />
      <Route path="/simulator" element={<ProtectedRoute><Simulator /></ProtectedRoute>} />
      <Route path="/ai-advisor" element={<ProtectedRoute><AIAdvisor /></ProtectedRoute>} />
      <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
