import type { ArchitectureDocument, RequirementsDocument } from '../types/api'
import type { CodeGenerationResult } from '../types/code'
import { api } from './client'

export async function analyzeRequirements(description: string) {
  const { data } = await api.post<{ requirements: RequirementsDocument }>(
    '/api/v1/agents/requirements',
    { project_description: description },
  )
  return data.requirements
}

export async function designArchitecture(requirements: RequirementsDocument) {
  const { data } = await api.post<{ architecture: ArchitectureDocument }>(
    '/api/v1/agents/architecture',
    { requirements },
  )
  return data.architecture
}

export async function generateBackend(architecture: ArchitectureDocument) {
  const { data } = await api.post<{ generated_project: CodeGenerationResult }>(
    '/api/v1/agents/developer',
    { architecture },
  )
  return data.generated_project
}