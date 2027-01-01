import { Boxes, ClipboardList, Code2, FlaskConical, Plug, SearchCheck, Wrench } from 'lucide-react'
import { useRun, type AgentId } from '../state/RunContext'
import { useTests } from '../state/TestContext'

const agents: { id?: AgentId | 'testing' | 'review' | 'repair'; name: string; icon: typeof Boxes; text: string; note?: string }[] = [
  { id: 'requirements', name: 'Requirements Agent', icon: ClipboardList, text: 'Turns your description into structured requirements.' },
  { id: 'architecture', name: 'Architecture Agent', icon: Boxes, text: 'Designs the data model, API and modules.' },
  { id: 'developer', name: 'Backend Developer Agent', icon: Code2, text: 'Writes the backend source files.' },
  { name: 'Integration Agent', icon: Plug, text: 'Checks frontend and backend compatibility.', note: 'Not used in backend-only mode' },
  { id: 'testing', name: 'Test Run', icon: FlaskConical, text: 'Runs the generated tests in your Docker sandbox.' },
  { id: 'review', name: 'Review Agent', icon: SearchCheck, text: 'Reviews code quality and security.' },
  { id: 'repair', name: 'Repair Agent', icon: Wrench, text: 'Proposes fixes for reported issues.' },
]

const styles = {
  waiting: 'border-line text-waiting',
  running: 'border-running text-running shadow-[0_0_20px_-6px] shadow-running',
  completed: 'border-completed text-completed',
  failed: 'border-failed text-failed',
}

const time = (value?: number) => (value ? new Date(value).toLocaleTimeString() : 'Not yet')

export default function Workflow() {
  const { run } = useRun()
  const { testRun } = useTests()
  const current = testRun.project === run.project ? testRun : {}

  const output: Record<string, string | undefined> = {
    requirements: run.requirements &&
      `${run.requirements.project_name}: ${run.requirements.functional_requirements.length} functional requirements. ${run.requirements.project_summary}`,
    architecture: run.architecture &&
      `${run.architecture.architecture_style}: ${run.architecture.api_endpoints.length} endpoints, ${run.architecture.database_entities.length} entities.`,
    developer: run.project &&
      `${run.project.files.length} files: ${run.project.files.map((file) => file.path).join(', ')}`,
    testing: current.result && `Exit code ${current.result.exit_code ?? 'none'}`,
    review: current.review && `Score ${current.review.overall_score}/100, ${current.review.findings.length} findings.`,
    repair: current.repair && `${current.repair.repaired_files.length} files proposed, not applied.`,
  }

  return (
    <section className="mx-auto max-w-2xl">
      <h1 className="text-2xl font-semibold">Agent Workflow</h1>

      <ol className="mt-6">
        {agents.map(({ id, name, icon: Icon, text, note }, index) => {
          const agent =
            id === 'testing' || id === 'review' || id === 'repair'
              ? current.steps?.[id]
              : id && run.agents[id]
          const status = agent?.status ?? 'waiting'
          return (
            <li key={name}>
              {index > 0 && <div className={`ml-8 h-6 w-px ${status === 'waiting' ? 'bg-line' : 'bg-accent'}`} />}
              <details className={`rounded-lg border bg-panel transition-all duration-500 ${styles[status]} ${note ? 'opacity-60' : ''}`}>
                <summary className="flex cursor-pointer list-none items-center gap-3 p-4">
                  <Icon className={`size-5 shrink-0 ${status === 'running' ? 'animate-pulse' : ''}`} />
                  <span className="min-w-0 flex-1">
                    <span className="block font-medium text-ink">{name}</span>
                    <span className="block text-sm text-muted">{text}</span>
                  </span>
                  <span className="text-right text-sm capitalize">
                    {note ?? status}
                    {agent?.finishedAt && (
                      <span className="block text-muted">{((agent.finishedAt - agent.startedAt!) / 1000).toFixed(1)} s</span>
                    )}
                  </span>
                </summary>
                <div className="space-y-1 border-t border-line p-4 text-sm text-muted">
                  <p>Started: {time(agent?.startedAt)}</p>
                  <p>Finished: {time(agent?.finishedAt)}</p>
                  {agent?.error && <p className="text-failed">{agent.error}</p>}
                  {id && output[id] && <p className="break-words text-ink">{output[id]}</p>}
                </div>
              </details>
            </li>
          )
        })}
      </ol>
    </section>
  )
}