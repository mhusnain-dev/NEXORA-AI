import { useEffect } from 'react'
import { BrowserRouter, Navigate, Route, Routes, useLocation } from 'react-router-dom'
import { brand, navigation } from './config/brand'
import { AppProvider } from './lib/AppContext'
import { AppShell } from './components/AppShell'
import { OrchestratorPage } from './pages/Orchestrator'
import { CommandCenterPage } from './pages/CommandCenter'
import { AgentNetworkPage } from './pages/AgentNetwork'
import { TradingIntelligencePage } from './pages/TradingIntelligence'
import { LossGuardPage } from './pages/LossGuard'
import { IntegrationsPage } from './pages/Integrations'
import { SettingsPage } from './pages/Settings'

function DocumentTitle() {
  const { pathname } = useLocation()
  useEffect(() => {
    const current = navigation.find((item) => item.route === pathname)
    document.title = current ? `${current.label} — ${brand.name}` : `${brand.name} — ${brand.subtitle}`
  }, [pathname])
  return null
}

export function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <DocumentTitle />
        <Routes>
          <Route element={<AppShell />}>
            <Route path="/" element={<OrchestratorPage />} />
            <Route path="/command-center" element={<CommandCenterPage />} />
            <Route path="/agent-network" element={<AgentNetworkPage />} />
            <Route path="/trading-intelligence" element={<TradingIntelligencePage />} />
            <Route path="/loss-guard" element={<LossGuardPage />} />
            <Route path="/integrations" element={<IntegrationsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AppProvider>
  )
}
