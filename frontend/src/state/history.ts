import { useEffect, useSyncExternalStore } from 'react'
import { useRun, type AgentState } from './RunContext'
import { useTests } from './TestContext'

interface History {
  projects: { id: number; name: string; success: boolean }[]
  activity: { id: string; agent: string; success: boolean; finishedAt: number }[]
}

const KEY = 'ai-engineer-history'
const listeners = new Set<() => void>()
let history = load()

function load(): History {
  try {
    return JSON.parse(localStorage.getItem(KEY) ?? '') as History
  } catch {
    return { projects: [], activity: [] }
  }
}

function save(next: History) {
  history = next
  try {
    localStorage.setItem(KEY, JSON.stringify(next))
  } catch {
    // Storage is unavailable, so history lasts only until refresh.
  }
  listeners.forEach((listener) => listener())
}

const subscribe = (listener: () => void) => {
  listeners.add(listener)
  return () => {
    listeners.delete(listener)
  }
}

export const useHistory = () => useSyncExternalStore(subscribe, () => history)

// Records each finished agent request and each finished generation once.
export function useRecordHistory() {
  const { run } = useRun()
  const { testRun } = useTests()

  useEffect(() => {
    const steps: [string, AgentState | undefined][] = Object.entries({ ...run.agents, ...testRun.steps })
    for (const [agent, state] of steps) {
      if (!state?.finishedAt) continue
      const id = `${agent}-${state.startedAt}`
      if (history.activity.some((item) => item.id === id)) continue
      const entry = { id, agent, success: state.status === 'completed', finishedAt: state.finishedAt }
      save({ ...history, activity: [entry, ...history.activity] })
    }

    const { requirements, architecture, developer } = run.agents
    const failed = [requirements, architecture, developer].some((agent) => agent.status === 'failed')
    const id = requirements.startedAt
    if (id && (failed || developer.status === 'completed') && !history.projects.some((p) => p.id === id)) {
      const name = run.requirements?.project_name ?? 'Unnamed project'
      save({ ...history, projects: [{ id, name, success: !failed }, ...history.projects] })
    }
  }, [run, testRun])
}