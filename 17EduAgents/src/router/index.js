import { createRouter, createWebHistory } from 'vue-router'
import AgentsView from '../views/AgentsView.vue'
import WorkflowView from '../views/WorkflowView.vue'
import KnowledgeBaseView from '../views/KnowledgeBaseView.vue'
import ToolView from '../views/ToolView.vue'
import OutlineView from '../views/OutlineView.vue'
import QAView from '../views/QAView.vue'
import TutoringView from '../views/TutoringView.vue'
import KnowledgeView from '../views/KnowledgeView.vue'
import PPTView from '../views/PPTView.vue'
import GradingView from '../views/GradingView.vue'
import PrepView from '../views/PrepView.vue'
import PaperView from '../views/PaperView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/agents.view', name: 'agents', component: AgentsView },
    { path: '/workflow.view', name: 'workflow', component: WorkflowView },
    { path: '/knowledgebase.view', name: 'knowledgebase', component: KnowledgeBaseView },
    { path: '/tool.view', name: 'tool', component: ToolView },
    { path: '/modules/course-outline', name: 'courseOutline', component: OutlineView },
    { path: '/modules/qa', name: 'qa', component: QAView },
    { path: '/modules/tutoring', name: 'tutoring', component: TutoringView },
    { path: '/modules/knowledge-point', name: 'knowledge', component: KnowledgeView },
    { path: '/modules/ppt-assistant', name: 'ppt', component: PPTView },
    { path: '/modules/grading', name: 'grading', component: GradingView },
    { path: '/modules/prep', name: 'prep', component: PrepView },
    { path: '/modules/paper-generator', name: 'paper', component: PaperView }
  ]
})

export default router