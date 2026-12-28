import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import AuthLayout from '../layouts/AuthLayout.vue'
import AppLayout from '../layouts/AppLayout.vue'
import { getCurrentUser } from '../services/auth'

const routes: Array<RouteRecordRaw> = [
  {
    path: '/',
    component: AppLayout,
    redirect: { name: 'dashboard' },
    meta: { requiresAuth: true },
    children: [
      {
        name: 'dashboard',
        path: 'dashboard',
        component: () => import('../pages/admin/dashboard/Dashboard.vue'),
        meta: { title: 'menu.dashboard' },
      },
      {
        name: 'jobs',
        path: 'jobs',
        component: () => import('../pages/jobs/JobsPage.vue'),
        meta: { title: 'menu.jobs' },
      },
      {
        name: 'candidates',
        path: 'candidates',
        component: () => import('../pages/candidates/CandidatesPage.vue'),
        meta: { title: 'menu.candidates' },
      },
      {
        name: 'applications',
        path: 'applications',
        component: () => import('../pages/applications/ApplicationsPage.vue'),
        meta: { title: 'menu.applications' },
      },
      {
        name: 'interviews',
        path: 'interviews',
        component: () => import('../pages/interviews/InterviewsPage.vue'),
        meta: { title: 'menu.interviews' },
      },
      {
        name: 'evaluations',
        path: 'evaluations',
        component: () => import('../pages/evaluations/EvaluationsPage.vue'),
        meta: { title: 'menu.evaluations' },
      },
      {
        name: 'departments',
        path: 'departments',
        component: () => import('../pages/departments/DepartmentsPage.vue'),
        meta: { title: 'menu.departments' },
      },
      {
        name: 'reports',
        path: 'reports',
        component: () => import('../pages/reports/ReportsPage.vue'),
        meta: { title: 'menu.reports' },
      },
      {
        name: 'team',
        path: 'team',
        component: () => import('../pages/team/TeamPage.vue'),
        meta: { title: 'menu.team' },
      },
      {
        name: 'profile',
        path: 'profile',
        component: () => import('../pages/profile/ProfilePage.vue'),
        meta: { title: 'page.profile' },
      },
      {
        name: 'about',
        path: 'about',
        component: () => import('../pages/about/AboutPage.vue'),
        meta: { title: 'page.about' },
      },
      {
        name: 'settings',
        path: 'settings',
        component: () => import('../pages/settings/Settings.vue'),
        meta: { title: 'menu.settings' },
      },
    ],
  },
  {
    path: '/auth',
    component: AuthLayout,
    meta: { guestOnly: true },
    children: [
      {
        name: 'login',
        path: 'login',
        component: () => import('../pages/auth/Login.vue'),
      },
      {
        name: 'signup',
        path: 'signup',
        component: () => import('../pages/auth/Signup.vue'),
      },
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
    return { top: 0 }
  },
  routes,
})

router.beforeEach(async (to) => {
  const requiresAuth = to.meta.requiresAuth === true
  const guestOnly = to.meta.guestOnly === true

  if (requiresAuth) {
    const user = await getCurrentUser()

    if (!user) {
      return {
        name: 'login',
        query: { redirect: to.fullPath },
      }
    }
  }

  if (guestOnly) {
    const user = await getCurrentUser()

    if (user) {
      return { name: 'dashboard' }
    }
  }

  return true
})

export default router
