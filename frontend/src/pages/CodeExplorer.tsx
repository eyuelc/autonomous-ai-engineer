import { File, Folder } from 'lucide-react'
import hljs from 'highlight.js/lib/common'
import 'highlight.js/styles/github-dark.css'
import { useState } from 'react'
import { useRun } from '../state/RunContext'

interface Node {
  name: string
  path: string
  children: Node[]
}

function buildTree(paths: string[]) {
  const root: Node = { name: '', path: '', children: [] }
  for (const path of paths) {
    let node = root
    const parts = path.split('/')
    parts.forEach((name, index) => {
      let child = node.children.find((item) => item.name === name)
      if (!child) {
        child = { name, path: parts.slice(0, index + 1).join('/'), children: [] }
        node.children.push(child)
      }
      node = child
    })
  }
  return root.children
}

function Tree({ nodes, selected, onSelect }: {
  nodes: Node[]
  selected: string
  onSelect: (path: string) => void
}) {
  return (
    <ul>
      {nodes.map((node) => (
        <li key={node.path}>
          {node.children.length > 0 ? (
            <details open>
              <summary className="flex cursor-pointer list-none items-center gap-2 py-1">
                <Folder className="size-4 text-muted" />
                {node.name}
              </summary>
              <div className="ml-3 border-l border-line pl-2">
                <Tree nodes={node.children} selected={selected} onSelect={onSelect} />
              </div>
            </details>
          ) : (
            <button
              type="button"
              onClick={() => onSelect(node.path)}
              className={`flex w-full items-center gap-2 rounded px-1 py-1 text-left ${
                node.path === selected ? 'bg-accent/15 text-accent' : 'hover:bg-line/50'
              }`}
            >
              <File className="size-4 shrink-0" />
              {node.name}
            </button>
          )}
        </li>
      ))}
    </ul>
  )
}

export default function CodeExplorer() {
  const { project, architecture } = useRun().run
  const [selected, setSelected] = useState('')

  if (!project) {
    return (
      <section>
        <h1 className="text-2xl font-semibold">Code Generation</h1>
        <p className="mt-2 text-muted">No code yet. Start a project on the New Project page.</p>
      </section>
    )
  }

  const file = project.files.find((item) => item.path === selected) ?? project.files[0]
  const extension = file?.path.split('.').pop() ?? ''
  const language = hljs.getLanguage(extension) ? extension : 'plaintext'
  const backend = architecture?.backend_architecture

  return (
    <section>
      <h1 className="text-2xl font-semibold">{project.project_name}</h1>
      <p className="mt-1 text-sm text-muted">
        {project.files.length} files generated, not yet saved to disk.
        {backend && ` ${backend.framework}, ${backend.language}, ${backend.database}.`}
      </p>

      {file && (
        <div className="mt-4 grid gap-3 lg:grid-cols-[16rem_minmax(0,1fr)]">
          <div className="overflow-x-auto rounded-lg border border-line bg-panel p-3 text-sm">
            <Tree nodes={buildTree(project.files.map((item) => item.path))} selected={file.path} onSelect={setSelected} />
          </div>
          <div className="min-w-0 rounded-lg border border-line bg-panel">
            <div className="border-b border-line px-4 py-2 text-sm">
              <div className="font-mono">{file.path}</div>
              <div className="text-muted">{file.description}</div>
            </div>
            <pre className="max-h-[65vh] overflow-auto p-4 text-sm">
              <code
                className="font-mono"
                dangerouslySetInnerHTML={{ __html: hljs.highlight(file.content, { language }).value }}
              />
            </pre>
          </div>
        </div>
      )}
    </section>
  )
}