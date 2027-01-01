import type { ReactNode } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import ReviewPanel from './components/ReviewPanel'
import { navigation } from './navigation'
import Architecture from './pages/Architecture'
import CodeExplorer from './pages/CodeExplorer'
import NewProject from './pages/NewProject'
import Overview from './pages/Overview'
import PlaceholderPage from './pages/PlaceholderPage'
import Testing from './pages/Testing'
import Workflow from './pages/Workflow'
import { RunProvider } from './state/RunContext'
import { TestProvider } from './state/TestContext'

const pages: Record<string, ReactNode> = {
  '/': <Overview />,
  '/new': <NewProject />,
  '/workflow': <Workflow />,
  '/architecture': <Architecture />,
  '/code': <CodeExplorer />,
  '/testing': (
    <>
      <Testing />
      <ReviewPanel />
    </>
  ),
}

export default function App() {
  return (
    <RunProvider>
      <TestProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<Layout />}>
              {navigation.map(({ path, label }) => (
                <Route
                  key={path}
                  path={path}
                  element={pages[path] ?? <PlaceholderPage title={label} />}
                />
              ))}
              <Route path="*" element={<Navigate to="/" replace />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </TestProvider>
    </RunProvider>
  )
}