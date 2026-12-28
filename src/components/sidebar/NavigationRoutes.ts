export interface INavigationRoute {
  name: string
  displayName: string
  meta?: { icon?: string }
  children?: INavigationRoute[]
}

export default {
  root: {
    name: '/',
    displayName: 'HireFlow',
  },
  routes: [
    { name: 'dashboard', displayName: 'menu.dashboard', meta: { icon: 'dashboard' } },
    { name: 'jobs', displayName: 'menu.jobs', meta: { icon: 'work' } },
    { name: 'candidates', displayName: 'menu.candidates', meta: { icon: 'groups' } },
    { name: 'applications', displayName: 'menu.applications', meta: { icon: 'description' } },
    { name: 'interviews', displayName: 'menu.interviews', meta: { icon: 'event' } },
    { name: 'evaluations', displayName: 'menu.evaluations', meta: { icon: 'fact_check' } },
    { name: 'departments', displayName: 'menu.departments', meta: { icon: 'business' } },
    { name: 'reports', displayName: 'menu.reports', meta: { icon: 'bar_chart' } },
    { name: 'team', displayName: 'menu.team', meta: { icon: 'manage_accounts' } },
    { name: 'settings', displayName: 'menu.settings', meta: { icon: 'settings' } },
  ] as INavigationRoute[],
}
