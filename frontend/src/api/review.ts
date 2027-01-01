import type { ArchitectureDocument, RequirementsDocument } from '../types/api'
import type { CodeGenerationResult } from '../types/code'
import { api } from './client'
import type { ExecutionResult } from './testing'

export interface ReviewResult {
  overall_status: string
  overall_score: number
  summary: string
  findings: {
    title: string
    description: string
    severity: 'critical' | 'high' | 'medium' | 'low'
    file_path: string
    recommendation: string
  }[]
}

export interface RepairResult {
  repair_status: string
  summary: string
  repaired_files: { path: string; content: string }[]
  unresolved_issues: string[]
}

export interface ReviewInput {
  project: CodeGenerationResult
  requirements?: RequirementsDocument
  architecture?: ArchitectureDocument
  testResults: ExecutionResult
}

const body = ({ project, requirements, architecture, testResults }: ReviewInput) => ({
  project_name: project.project_name,
  project_files: project.files,
  requirements,
  architecture,
  test_results: testResults,
})

export async function reviewCode(input: ReviewInput) {
  const { data } = await api.post<{ review_result: ReviewResult }>('/api/v1/agents/review', body(input))
  return data.review_result
}

export async function repairCode(input: ReviewInput, review: ReviewResult) {
  const { data } = await api.post<{ repair_result: RepairResult }>('/api/v1/agents/repair', {
    ...body(input),
    review_results: review,
  })
  return data.repair_result
}