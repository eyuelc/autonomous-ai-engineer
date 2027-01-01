import { useRun } from '../state/RunContext'
import { useTests } from '../state/TestContext'

const severity = { critical: 'text-failed', high: 'text-failed', medium: 'text-running', low: 'text-muted' }
const button = 'rounded-md border border-accent px-4 py-2 text-accent disabled:opacity-50'

export default function ReviewPanel() {
  const { project, requirements, architecture } = useRun().run
  const { testRun, runReview, runRepair } = useTests()
  const { result, review, repair, agent, agentError } = testRun

  if (!project || testRun.project !== project || !result) return null

  const input = { project, requirements, architecture, testResults: result }

  return (
    <section className="mx-auto mt-6 max-w-4xl space-y-4">
      <button type="button" disabled={!!agent} onClick={() => runReview(input)} className={button}>
        {agent === 'review' ? 'Review Agent working…' : 'Run code review'}
      </button>

      {agentError && <p className="text-failed">{agentError}</p>}

      {review && (
        <>
          <h2 className="text-xl font-semibold">Review score: {review.overall_score}/100</h2>
          <p className="text-muted">{review.summary}</p>

          {review.findings.map((finding, index) => (
            <details key={index} className="rounded-lg border border-line bg-panel p-3">
              <summary className="cursor-pointer">
                <span className={`mr-3 font-semibold capitalize ${severity[finding.severity]}`}>{finding.severity}</span>
                {finding.title}
              </summary>
              <div className="mt-2 space-y-2 text-sm">
                <p className="font-mono text-muted">{finding.file_path}</p>
                <p>{finding.description}</p>
                <p><strong>Suggested fix:</strong> {finding.recommendation}</p>
              </div>
            </details>
          ))}

          <button type="button" disabled={!!agent} onClick={() => runRepair(input, review)} className={button}>
            {agent === 'repair' ? 'Repair Agent working…' : 'Propose repairs'}
          </button>
        </>
      )}

      {repair && (
        <>
          <h2 className="text-xl font-semibold">Proposed repairs (not applied)</h2>
          <p className="text-muted">{repair.summary}</p>
          {repair.repaired_files.map((file) => (
            <details key={file.path} className="rounded-lg border border-line bg-panel p-3">
              <summary className="cursor-pointer font-mono">{file.path}</summary>
              <pre className="mt-2 max-h-96 overflow-auto text-sm">{file.content}</pre>
            </details>
          ))}
          {repair.unresolved_issues.length > 0 && (
            <ul className="list-disc pl-5 text-sm text-running">
              {repair.unresolved_issues.map((issue, index) => <li key={index}>{issue}</li>)}
            </ul>
          )}
        </>
      )}
    </section>
  )
}