import {
  Bot, Boxes, FileCode2, FlaskConical, FolderKanban,
  LayoutDashboard, PlusCircle, Settings,
} from 'lucide-react'

export const navigation = [
  { path: '/', label: 'Overview', icon: LayoutDashboard },
  { path: '/new', label: 'New Project', icon: PlusCircle },
  { path: '/projects', label: 'Projects', icon: FolderKanban },
  { path: '/workflow', label: 'Agent Workflow', icon: Bot },
  { path: '/architecture', label: 'Architecture', icon: Boxes },
  { path: '/code', label: 'Code Generation', icon: FileCode2 },
  { path: '/testing', label: 'Testing & Review', icon: FlaskConical },
  { path: '/settings', label: 'Settings', icon: Settings },
]