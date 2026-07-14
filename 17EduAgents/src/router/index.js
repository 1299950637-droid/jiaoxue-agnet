import { createRouter, createWebHistory } from 'vue-router'

// Route-level lazy loading keeps the large teaching modules out of the first-screen bundle.
const AgentsView = () => import('../views/AgentsView.vue')
const WorkflowView = () => import('../views/WorkflowView.vue')
const KnowledgeBaseView = () => import('../views/KnowledgeBaseView.vue')
const ToolView = () => import('../views/ToolView.vue')
const OutlineView = () => import('../views/OutlineView.vue')
const QAView = () => import('../views/QAView.vue')
const TutoringView = () => import('../views/TutoringView.vue')
const KnowledgeView = () => import('../views/KnowledgeView.vue')
const PPTView = () => import('../views/PPTView.vue')
const GradingView = () => import('../views/GradingView.vue')
const PrepView = () => import('../views/PrepView.vue')
const PaperView = () => import('../views/PaperView.vue')
const ClassroomView = () => import('../views/ClassroomView.vue')
const MistakeBookView = () => import('../views/MistakeBookView.vue')

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/agents.view' },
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
    { path: '/modules/paper-generator', name: 'paper', component: PaperView },
    { path: '/modules/classroom', name: 'classroom', component: ClassroomView },
    { path: '/modules/mistake-book', name: 'mistakeBook', component: MistakeBookView }
  ]
})

export default router
