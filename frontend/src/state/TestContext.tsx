import { createContext, useContext, useState, type ReactNode } from 'react'
import { getErrorMessage } from '../api/client'
import { repairCode, reviewCode, type RepairResult, type ReviewInput, type ReviewResult } from '../api/review'
import { executeProject, saveProject, type ExecutionResult } from '../api/testing'
import type { CodeGenerationResult } from '../types/code'
import type { AgentState } from './RunContext'

type Step = 'testing' | 'review' | 'repair'
type Steps = Partial<Record<Step, AgentState>>

const begin = () => ({ status: 'running' as const, startedAt: Date.now() })
const end = (startedAt: number, error?: string): AgentState => ({
  status: error ? 'failed' : 'completed',
  startedAt,
  finishedAt: Date.now(),
  error,
})

interface TestRun {
  project?: CodeGenerationResult
  stage?: 'saving' | 'testing'
  path?: string
  result?: ExecutionResult
  error?: string
  agent?: 'review' | 'repair'
  review?: ReviewResult
  repair?: RepairResult
  agentError?: string
  steps?: Steps
}

const TestContext = createContext<{
  testRun: TestRun
  runTests: (project: CodeGenerationResult) => Promise<void>
  runReview: (input: ReviewInput) => Promise<void>
  runRepair: (input: ReviewInput, review: ReviewResult) => Promise<void>
} | null>(null)

export function TestProvider({ children }: { children: ReactNode }) {
  const [testRun, setTestRun] = useState<TestRun>({})

  async function runTests(project: CodeGenerationResult) {
    // Reuse the saved folder if this project was already saved.
    let path = testRun.project === project ? testRun.path : undefined
    const testing = begin()
    try {
      if (!path) {
        setTestRun({ project, stage: 'saving', steps: { testing } })
        // A unique name, because the backend never overwrites a project.
        path = await saveProject({ ...project, project_name: `${project.project_name}_${Date.now()}` })
      }
      setTestRun({ project, path, stage: 'testing', steps: { testing } })
      const result = await executeProject(path)
      const failure = result.success ? undefined : 'Tests did not pass. See Testing & Review.'
      setTestRun({ project, path, result, steps: { testing: end(testing.startedAt, failure) } })
    } catch (error) {
      const message = getErrorMessage(error)
      setTestRun({ project, path, error: message, steps: { testing: end(testing.startedAt, message) } })
    }
  }

  // Applies an update only if the tests haven't been re-run in the meantime.
  const update = (input: ReviewInput, changes: Partial<TestRun>, steps: Steps) =>
    setTestRun((current) =>
      current.result === input.testResults
        ? { ...current, ...changes, steps: { ...current.steps, ...steps } }
        : current,
    )

  async function runReview(input: ReviewInput) {
    const step = begin()
    update(
      input,
      { agent: 'review', agentError: undefined, review: undefined, repair: undefined },
      { review: step, repair: undefined },
    )
    try {
      const review = await reviewCode(input)
      update(input, { review, agent: undefined }, { review: end(step.startedAt) })
    } catch (error) {
      const message = getErrorMessage(error)
      update(input, { agentError: message, agent: undefined }, { review: end(step.startedAt, message) })
    }
  }

  async function runRepair(input: ReviewInput, review: ReviewResult) {
    const step = begin()
    update(input, { agent: 'repair', agentError: undefined }, { repair: step })
    try {
      const repair = await repairCode(input, review)
      update(input, { repair, agent: undefined }, { repair: end(step.startedAt) })
    } catch (error) {
      const message = getErrorMessage(error)
      update(input, { agentError: message, agent: undefined }, { repair: end(step.startedAt, message) })
    }
  }

  return (
    <TestContext.Provider value={{ testRun, runTests, runReview, runRepair }}>
      {children}
    </TestContext.Provider>
  )
}

export function useTests() {
  const context = useContext(TestContext)
  if (!context) throw new Error('useTests must be used inside TestProvider')
  return context
}