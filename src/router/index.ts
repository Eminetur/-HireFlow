import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import AuthLayout from '../layouts/AuthLayout.vue'
import AppLayout from '../layouts/AppLayout.vue'

const routes: Array<RouteRecordRaw> = [
  {
    path: '/',
    component: AppLayout,
    redirect: { name: 'dashboard' },
    children: [
      {
        name: 'dashboard',
        path: 'dashboard',
        component: () => import('../pages/admin/dashboard/Dashboard.vue'),
        meta: { title: 'Genel Bakış' },
      },
      {
        name: 'jobs',
        path: 'jobs',
        component: () => import('../pages/jobs/JobsPage.vue'),
        meta: { title: 'İş İlanları' },
      },
      {
        name: 'candidates',
        path: 'candidates',
        component: () => import('../pages/candidates/CandidatesPage.vue'),
        meta: { title: 'Adaylar' },
      },
      {
        name: 'applications',
        path: 'applications',
        component: () => import('../pages/applications/ApplicationsPage.vue'),
        meta: { title: 'Başvurular' },
      },
      {
        name: 'interviews',
        path: 'interviews',
        component: () => import('../pages/interviews/InterviewsPage.vue'),
        meta: { title: 'Mülakat Takvimi' },
      },
      {
        name: 'evaluations',
        path: 'evaluations',
        component: () => import('../pages/evaluations/EvaluationsPage.vue'),
        meta: { title: 'Değerlendirmeler' },
      },
      {
        name: 'departments',
        path: 'departments',
        component: () => import('../pages/departments/DepartmentsPage.vue'),
        meta: { title: 'Departmanlar' },
      },
      {
        name: 'reports',
        path: 'reports',
        component: () => import('../pages/reports/ReportsPage.vue'),
        meta: { title: 'Raporlar' },
      },
      {
        name: 'team',
        path: 'team',
        component: () => import('../pages/team/TeamPage.vue'),
        meta: { title: 'Kullanıcılar ve Yetkiler' },
      },
      {
        name: 'profile',
        path: 'profile',
        component: () => import('../pages/profile/ProfilePage.vue'),
        meta: { title: 'Profilim' },
      },
      {
        name: 'about',
        path: 'about',
        component: () => import('../pages/about/AboutPage.vue'),
        meta: { title: 'HireFlow Hakkında' },
      },
      {
        name: 'settings',
        path: 'settings',
        component: () => import('../pages/settings/Settings.vue'),
        meta: { title: 'Ayarlar' },
      },
    ],
  },
  {
    path: '/auth',
    component: AuthLayout,
    children: [
      { name: 'login', path: 'login', component: () => import('../pages/auth/Login.vue') },
      { name: 'signup', path: 'signup', component: () => import('../pages/auth/Signup.vue') },
      {
        name: 'recover-password',
        path: 'recover-password',
        component: () => import('../pages/auth/RecoverPassword.vue'),
      },
      {
        name: 'recover-password-email',
        path: 'recover-password-email',
        component: () => import('../pages/auth/CheckTheEmail.vue'),
      },
      { path: '', redirect: { name: 'login' } },
    ],
  },
  { name: '404', path: '/404', component: () => import('../pages/404.vue') },
  { path: '/:pathMatch(.*)*', redirect: { name: 'dashboard' } },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    window.scrollTo(0, 0)
  },
  routes,
})

export default router
