import { useRun } from '../state/RunContext'
import { useTests } from '../state/TestContext'

export default function Testing() {
  const { project } = useRun().run
  const { testRun, runTests } = useTests()

  if (!project) {
    return (
      <section>
        <h1 className="text-2xl font-semibold">Testing &amp; Review</h1>
        <p className="mt-2 text-muted">No code to test yet. Start a project on the New Project page.</p>
      </section>
    )
  }

  const current = testRun.project === project ? testRun : {}
  const { result, stage } = current
  const output = result ? `${result.stdout}\n${result.stderr}`.trim() : ''
  const count = (word: string) => Number(result?.stdout.match(new RegExp(`(\\d+) ${word}`))?.[1] ?? 0)
  const passed = count('passed')
  const failed = count('failed')
  const errors = count('error')
  const hasSummary = passed + failed + errors > 0

  return (
    <section className="mx-auto max-w-4xl space-y-4">
      <h1 className="text-2xl font-semibold">Testing &amp; Review</h1>

      <button
        type="button"
        disabled={!!stage}
        onClick={() => runTests(project)}
        className="rounded-md bg-accent px-4 py-2 font-medium text-black disabled:opacity-50"
      >
        {stage === 'saving' ? 'Saving project…' : stage === 'testing' ? 'Running tests in Docker…' : 'Save and run tests'}
      </button>

      {current.path && <p className="break-all text-sm text-muted">Saved to {current.path}</p>}
      {current.error && <p className="text-failed">{current.error}</p>}

      {result && (
        <>
          <p className={`text-lg font-semibold ${result.success ? 'text-completed' : 'text-failed'}`}>
            {result.success ? 'Tests passed' : 'Test run failed'}
            <span className="ml-3 text-sm font-normal text-muted">exit code {result.exit_code ?? 'none'}</span>
          </p>

          {hasSummary && (
            <dl className="grid grid-cols-3 gap-3">
              {[['Passed', passed], ['Failed', failed], ['Errors', errors]].map(([label, value]) => (
                <div key={label} className="rounded-lg border border-line bg-panel p-3">
                  <dt className="text-sm text-muted">{label}</dt>
                  <dd className="text-2xl">{value}</dd>
                </div>
              ))}
            </dl>
          )}

          <pre className="max-h-[50vh] overflow-auto rounded-lg border border-line bg-panel p-4 text-sm">
            {output || 'No output was returned.'}
          </pre>
        </>
      )}
    </section>
  )
}