import { createContext, useContext, useState, type ReactNode } from 'react'
import { analyzeRequirements, designArchitecture, generateBackend } from '../api/agents'
import { getErrorMessage } from '../api/client'
import type { ArchitectureDocument, RequirementsDocument } from '../types/api'
import type { CodeGenerationResult } from '../types/code'

export type AgentId = 'requirements' | 'architecture' | 'developer'

export interface AgentState {
  status: 'waiting' | 'running' | 'completed' | 'failed'
  startedAt?: number
  finishedAt?: number
  error?: string
}

interface Run {
  agents: Record<AgentId, AgentState>
  requirements?: RequirementsDocument
  architecture?: ArchitectureDocument
  project?: CodeGenerationResult
}

const emptyRun: Run = {
  agents: {
    requirements: { status: 'waiting' },
    architecture: { status: 'waiting' },
    developer: { status: 'waiting' },
  },
}

const RunContext = createContext<{
  run: Run
  isRunning: boolean
  start: (description: string) => Promise<void>
} | null>(null)

export function RunProvider({ children }: { children: ReactNode }) {
  const [run, setRun] = useState<Run>(emptyRun)
  const [isRunning, setIsRunning] = useState(false)

  const setAgent = (id: AgentId, state: AgentState) =>
    setRun((current) => ({ ...current, agents: { ...current.agents, [id]: state } }))

  // Runs one real request and records what actually happened.
  async function runAgent<T>(id: AgentId, request: () => Promise<T>) {
    const startedAt = Date.now()
    setAgent(id, { status: 'running', startedAt })
    try {
      const result = await request()
      setAgent(id, { status: 'completed', startedAt, finishedAt: Date.now() })
      return result
    } catch (error) {
      setAgent(id, { status: 'failed', startedAt, finishedAt: Date.now(), error: getErrorMessage(error) })
      throw error
    }
  }

  async function start(description: string) {
    setRun(emptyRun)
    setIsRunning(true)
    try {
      const requirements = await runAgent('requirements', () => analyzeRequirements(description))
      setRun((current) => ({ ...current, requirements }))
      const architecture = await runAgent('architecture', () => designArchitecture(requirements))
      setRun((current) => ({ ...current, architecture }))
      const project = await runAgent('developer', () => generateBackend(architecture))
      setRun((current) => ({ ...current, project }))
    } catch {
      // The failed agent already holds the error message.
    } finally {
      setIsRunning(false)
    }
  }

  return <RunContext.Provider value={{ run, isRunning, start }}>{children}</RunContext.Provider>
}

export function useRun() {
  const context = useContext(RunContext)
  if (!context) throw new Error('useRun must be used inside RunProvider')
  return context
}