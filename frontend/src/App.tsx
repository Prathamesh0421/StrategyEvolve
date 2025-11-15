import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Strategies from './pages/Strategies'
import Trades from './pages/Trades'
import Evolution from './pages/Evolution'

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/strategies" element={<Strategies />} />
          <Route path="/trades" element={<Trades />} />
          <Route path="/evolution" element={<Evolution />} />
        </Routes>
      </Layout>
    </Router>
  )
}

export default App
