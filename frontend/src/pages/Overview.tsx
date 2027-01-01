import { Link } from 'react-router-dom'
import BackendStatus from '../components/BackendStatus'
import { useHistory } from '../state/history'

const pipeline = ['Requirements', 'Architecture', 'Developer', 'Test run', 'Review', 'Repair']
const panel = 'rounded-lg border border-line bg-panel p-4'

export default function Overview() {
  const { projects, activity } = useHistory()
  const successful = projects.filter((project) => project.success).length
  const stats = [
    ['Projects run', projects.length],
    ['Code generated', successful],
    ['Generation failed', projects.length - successful],
    ['Agent and test runs', activity.length],
  ]

  return (
    <section className="mx-auto max-w-5xl space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold">Overview</h1>
        <BackendStatus />
      </div>
      <p className="text-sm text-muted">History from this browser only.</p>

      <dl className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {stats.map(([label, value]) => (
          <div key={label} className={panel}>
            <dt className="text-sm text-muted">{label}</dt>
            <dd className="mt-1 text-3xl">{value}</dd>
          </div>
        ))}
      </dl>

      <Link to="/workflow" className={`${panel} flex flex-wrap items-center gap-2 text-sm hover:border-accent`}>
        {pipeline.map((name, index) => (
          <span key={name} className="flex items-center gap-2">
            {index > 0 && <span className="h-px w-4 bg-accent" />}
            <span className="rounded-md border border-line px-2 py-1">{name}</span>
          </span>
        ))}
      </Link>

      <div className="grid gap-3 lg:grid-cols-2">
        <div className={panel}>
          <h2 className="mb-2 font-medium">Recent projects</h2>
          {projects.length === 0 && (
            <p className="text-sm text-muted">
              No projects yet. <Link to="/new" className="text-accent">Start one</Link>.
            </p>
          )}
          {projects.slice(0, 5).map((project) => (
            <div key={project.id} className="flex justify-between gap-3 border-t border-line py-2 text-sm">
              <span>{project.name}</span>
              <span className={project.success ? 'text-completed' : 'text-failed'}>
                {project.success ? 'Generated' : 'Failed'}
              </span>
            </div>
          ))}
        </div>

        <div className={panel}>
          <h2 className="mb-2 font-medium">Recent activity</h2>
          {activity.length === 0 && <p className="text-sm text-muted">Nothing has run yet.</p>}
          {activity.slice(0, 8).map((item) => (
            <div key={item.id} className="flex justify-between gap-3 border-t border-line py-2 text-sm">
              <span className="capitalize">{item.agent}</span>
              <span className={item.success ? 'text-completed' : 'text-failed'}>
                {item.success ? 'Completed' : 'Failed'} at {new Date(item.finishedAt).toLocaleTimeString()}
              </span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}