export type Priority = 'high' | 'medium' | 'low'

export interface RequirementsDocument {
  project_name: string
  project_summary: string
  functional_requirements: { id: string; description: string; priority: Priority; acceptance_criteria: string[] }[]
  non_functional_requirements: { category: string; description: string; priority: Priority }[]
  user_roles: { name: string; description: string }[]
  assumptions: string[]
  open_questions: string[]
}

export interface ArchitectureDocument {
  architecture_style: string
  system_overview: string
  technologies: { name: string; purpose: string; justification: string }[]
  application_modules: { name: string; description: string; responsibilities: string[] }[]
  database_entities: {
    name: string
    description: string
    fields: { name: string; data_type: string; constraints: string[] }[]
    relationships: string[]
  }[]
  api_endpoints: {
    method: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
    path: string
    description: string
    authentication_required: boolean
  }[]
  frontend_architecture: {
    framework: string
    language: string
    styling: string
    pages: string[]
    components: string[]
    state_management: string
    api_integration: string
  }
  backend_architecture: {
    framework: string
    language: string
    database: string
    orm: string
    authentication: string
    api_style: string
  }
  security_considerations: string[]
  scalability_considerations: string[]
  technical_risks: string[]
}