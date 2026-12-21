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
    { name: 'dashboard', displayName: 'Genel Bakış', meta: { icon: 'dashboard' } },
    { name: 'jobs', displayName: 'İş İlanları', meta: { icon: 'work' } },
    { name: 'candidates', displayName: 'Adaylar', meta: { icon: 'groups' } },
    { name: 'applications', displayName: 'Başvurular', meta: { icon: 'description' } },
    { name: 'interviews', displayName: 'Mülakat Takvimi', meta: { icon: 'event' } },
    { name: 'evaluations', displayName: 'Değerlendirmeler', meta: { icon: 'fact_check' } },
    { name: 'departments', displayName: 'Departmanlar', meta: { icon: 'business' } },
    { name: 'reports', displayName: 'Raporlar', meta: { icon: 'bar_chart' } },
    { name: 'team', displayName: 'Kullanıcılar ve Yetkiler', meta: { icon: 'manage_accounts' } },
    { name: 'settings', displayName: 'Ayarlar', meta: { icon: 'settings' } },
  ] as INavigationRoute[],
}
