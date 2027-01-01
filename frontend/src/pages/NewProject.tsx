import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { useRun } from '../state/RunContext'

const field = 'mt-1 w-full rounded-md border border-line bg-panel px-3 py-2 focus:border-accent focus:outline-none'

export default function NewProject() {
  const { isRunning, start } = useRun()
  const navigate = useNavigate()
  const [form, setForm] = useState({ name: '', description: '', framework: 'FastAPI', database: 'SQLite', extra: '' })
  const set = (key: keyof typeof form) => (event: { target: { value: string } }) =>
    setForm({ ...form, [key]: event.target.value })

  function submit(event: FormEvent) {
    event.preventDefault()
    start(
      [
        `Project name: ${form.name}`,
        `Requirements: ${form.description}`,
        `Backend framework: ${form.framework}`,
        `Database: ${form.database}`,
        form.extra && `Additional instructions: ${form.extra}`,
        'Scope: backend only.',
      ].filter(Boolean).join('\n'),
    )
    navigate('/workflow')
  }

  return (
    <section className="mx-auto max-w-2xl">
      <h1 className="text-2xl font-semibold">New Project</h1>

      <form onSubmit={submit} className="mt-6 space-y-4">
        <label className="block text-sm">
          Project name
          <input required value={form.name} onChange={set('name')} className={field} />
        </label>
        <label className="block text-sm">
          Description and requirements
          <textarea required rows={6} value={form.description} onChange={set('description')} className={field} />
        </label>
        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block text-sm">
            Backend framework
            <select value={form.framework} onChange={set('framework')} className={field}>
              <option>FastAPI</option>
              <option>Flask</option>
              <option>Django</option>
            </select>
          </label>
          <label className="block text-sm">
            Database
            <select value={form.database} onChange={set('database')} className={field}>
              <option>SQLite</option>
              <option>PostgreSQL</option>
              <option>MySQL</option>
            </select>
          </label>
        </div>
        <label className="block text-sm">
          Additional instructions (optional)
          <textarea rows={2} value={form.extra} onChange={set('extra')} className={field} />
        </label>
        <button
          type="submit"
          disabled={isRunning}
          className="rounded-md bg-accent px-4 py-2 font-medium text-black disabled:opacity-50"
        >
          {isRunning ? 'Agents working…' : 'Start AI Development'}
        </button>
      </form>
    </section>
  )
}