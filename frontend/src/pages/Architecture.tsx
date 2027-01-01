import { Lock } from 'lucide-react'
import Section from '../components/Section'
import { useRun } from '../state/RunContext'

const methodColors = {
  GET: 'text-completed', POST: 'text-accent', PUT: 'text-running',
  PATCH: 'text-running', DELETE: 'text-failed',
}

function List({ items }: { items: string[] }) {
  return (
    <ul className="list-disc space-y-1 pl-5">
      {items.map((item, index) => <li key={index}>{item}</li>)}
    </ul>
  )
}

function Table({ head, rows }: { head: string[]; rows: string[][] }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left">
        <thead className="text-muted">
          <tr>{head.map((cell) => <th key={cell} className="pb-2 pr-4 font-medium">{cell}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} className="border-t border-line align-top">
              {row.map((cell, j) => <td key={j} className="py-2 pr-4">{cell}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default function Architecture() {
  const { architecture: doc } = useRun().run

  if (!doc) {
    return (
      <section>
        <h1 className="text-2xl font-semibold">Architecture</h1>
        <p className="mt-2 text-muted">No architecture yet. Start a project on the New Project page.</p>
      </section>
    )
  }

  const backend = doc.backend_architecture
  const frontend = doc.frontend_architecture
  const stack = [
    ['API', backend.api_style],
    ['Framework', `${backend.framework} (${backend.language})`],
    ['ORM', backend.orm],
    ['Database', backend.database],
  ]

  return (
    <section className="mx-auto max-w-5xl space-y-3">
      <h1 className="text-2xl font-semibold">{doc.architecture_style}</h1>
      <p className="max-w-3xl text-muted">{doc.system_overview}</p>

      <ol className="grid gap-3 py-3 sm:grid-cols-4">
        {stack.map(([label, value]) => (
          <li key={label} className="rounded-lg border border-accent/40 bg-accent/10 p-3">
            <div className="text-xs text-muted">{label}</div>
            <div className="mt-1 text-sm">{value}</div>
          </li>
        ))}
      </ol>
      <p className="text-sm text-muted">Authentication: {backend.authentication}</p>

      <Section title="API endpoints" count={doc.api_endpoints.length} open>
        <ul className="divide-y divide-line">
          {doc.api_endpoints.map((endpoint) => (
            <li key={endpoint.method + endpoint.path} className="py-2">
              <div className="flex items-center gap-3 font-mono">
                <span className={`w-16 shrink-0 font-semibold ${methodColors[endpoint.method]}`}>{endpoint.method}</span>
                <span className="break-all">{endpoint.path}</span>
                {endpoint.authentication_required && <Lock className="size-3.5 text-muted" aria-label="Requires authentication" />}
              </div>
              <p className="mt-1 text-muted">{endpoint.description}</p>
            </li>
          ))}
        </ul>
      </Section>

      <Section title="Database entities" count={doc.database_entities.length} open>
        <div className="grid gap-4 lg:grid-cols-2">
          {doc.database_entities.map((entity) => (
            <article key={entity.name} className="rounded-md border border-line p-3">
              <h3 className="font-semibold">{entity.name}</h3>
              <p className="mb-3 text-muted">{entity.description}</p>
              <Table
                head={['Field', 'Type', 'Constraints']}
                rows={entity.fields.map((f) => [f.name, f.data_type, f.constraints.join(', ')])}
              />
              {entity.relationships.length > 0 && (
                <div className="mt-3 border-t border-line pt-3">
                  <h4 className="mb-1 font-medium">Relationships</h4>
                  <List items={entity.relationships} />
                </div>
              )}
            </article>
          ))}
        </div>
      </Section>

      <Section title="Application modules" count={doc.application_modules.length}>
        <div className="space-y-4">
          {doc.application_modules.map((module) => (
            <div key={module.name}>
              <h3 className="font-semibold">{module.name}</h3>
              <p className="mb-1 text-muted">{module.description}</p>
              <List items={module.responsibilities} />
            </div>
          ))}
        </div>
      </Section>

      <Section title="Technologies" count={doc.technologies.length}>
        <Table
          head={['Name', 'Purpose', 'Justification']}
          rows={doc.technologies.map((t) => [t.name, t.purpose, t.justification])}
        />
      </Section>

      <Section title="Security considerations" count={doc.security_considerations.length}>
        <List items={doc.security_considerations} />
      </Section>
      <Section title="Scalability considerations" count={doc.scalability_considerations.length}>
        <List items={doc.scalability_considerations} />
      </Section>
      <Section title="Technical risks" count={doc.technical_risks.length}>
        <List items={doc.technical_risks} />
      </Section>

      <Section title="Frontend architecture (for reference, not generated)">
        <p className="mb-2">
          {frontend.framework}, {frontend.language}, {frontend.styling}
        </p>
        <p>State management: {frontend.state_management}</p>
        <p className="mb-3">API integration: {frontend.api_integration}</p>
        <h3 className="font-medium">Pages</h3>
        <List items={frontend.pages} />
        <h3 className="mt-3 font-medium">Components</h3>
        <List items={frontend.components} />
      </Section>
    </section>
  )
}