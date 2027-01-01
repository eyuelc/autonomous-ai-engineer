import type { CodeGenerationResult } from '../types/code'
import { api } from './client'

export interface ExecutionResult {
  success: boolean
  exit_code: number | null
  stdout: string
  stderr: string
}

export async function saveProject(project: CodeGenerationResult) {
  const { data } = await api.post<{ project_path: string }>('/api/v1/projects/save', project)
  return data.project_path
}

export async function executeProject(projectPath: string) {
  const { data } = await api.post<{ execution_result: ExecutionResult }>(
    '/api/v1/projects/execute',
    { project_path: projectPath },
  )
  return data.execution_result
}