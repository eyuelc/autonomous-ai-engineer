export interface CodeGenerationResult {
  project_name: string
  project_structure: string[]
  files: { path: string; content: string; description: string }[]
  dependencies: string[]
  generation_notes: string[]
}