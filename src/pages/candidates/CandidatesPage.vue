<script setup lang="ts">
import { computed, ref } from 'vue'

type Candidate = {
  id: number
  name: string
  initials: string
  role: string
  email: string
  experience: string
  date: string
  status: string
  color: string
}

const search = ref('')
const statusFilter = ref('Tümü')

const candidates = ref<Candidate[]>([
  { id: 1, name: 'Ayşe Yılmaz', initials: 'AY', role: 'Senior Frontend Developer', email: 'ayse.yilmaz@example.com', experience: '5 yıl', date: '21 Ara 2026', status: 'Yeni', color: 'purple' },
  { id: 2, name: 'Mehmet Demir', initials: 'MD', role: 'Backend Developer', email: 'mehmet.demir@example.com', experience: '3 yıl', date: '20 Ara 2026', status: 'Değerlendiriliyor', color: 'blue' },
  { id: 3, name: 'Zeynep Kaya', initials: 'ZK', role: 'UI/UX Designer', email: 'zeynep.kaya@example.com', experience: '4 yıl', date: '19 Ara 2026', status: 'Mülakat', color: 'pink' },
  { id: 4, name: 'Can Arslan', initials: 'CA', role: 'Product Manager', email: 'can.arslan@example.com', experience: '6 yıl', date: '18 Ara 2026', status: 'Teklif', color: 'orange' },
  { id: 5, name: 'Elif Şahin', initials: 'EŞ', role: 'Data Analyst', email: 'elif.sahin@example.com', experience: '2 yıl', date: '17 Ara 2026', status: 'Yeni', color: 'green' },
  { id: 6, name: 'Burak Çelik', initials: 'BÇ', role: 'DevOps Engineer', email: 'burak.celik@example.com', experience: '4 yıl', date: '16 Ara 2026', status: 'Olumsuz', color: 'blue' },
])

const filters = ['Tümü', 'Yeni', 'Değerlendiriliyor', 'Mülakat', 'Teklif', 'Olumsuz']

const filteredCandidates = computed(() => candidates.value.filter((candidate) => {
  const matchesSearch = `${candidate.name} ${candidate.role} ${candidate.email}`.toLocaleLowerCase('tr').includes(search.value.toLocaleLowerCase('tr'))
  return matchesSearch && (statusFilter.value === 'Tümü' || candidate.status === statusFilter.value)
}))

const selectedCandidate = ref<Candidate | null>(null)

function statusClass(status: string) {
  return status.toLocaleLowerCase('tr').replaceAll('ı', 'i').replaceAll('ğ', 'g').replaceAll('ü', 'u').replaceAll('ş', 's').replaceAll('ö', 'o').replaceAll('ç', 'c').replaceAll(' ', '-')
}
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">İŞE ALIM YÖNETİMİ</div>
        <h1>Adaylar</h1>
        <p class="subtitle">Tüm adaylarınızı tek bir yerden takip edin ve değerlendirin.</p>
      </div>
      <div class="header-actions">
        <button class="button button-primary" @click="selectedCandidate = { id: 0, name: 'Yeni aday', initials: 'YA', role: 'Aday bilgisi', email: 'Henüz kayıtlı değil', experience: '-', date: '-', status: 'Yeni', color: 'purple' }">＋ Aday ekle</button>
      </div>
    </header>

    <section class="stats">
      <article class="stat-card"><span class="stat-icon purple">♙</span><div><small>Toplam aday</small><strong>1.284</strong><small class="positive">↑ %12,8 geçen aya göre</small></div></article>
      <article class="stat-card"><span class="stat-icon blue">◷</span><div><small>Yeni adaylar</small><strong>186</strong><small class="muted">Son 30 gün</small></div></article>
      <article class="stat-card"><span class="stat-icon orange">◎</span><div><small>Değerlendirmede</small><strong>74</strong><small class="muted">İşlem bekliyor</small></div></article>
      <article class="stat-card"><span class="stat-icon green">✓</span><div><small>İşe alınan</small><strong>32</strong><small class="positive">Bu ay</small></div></article>
    </section>

    <section class="panel">
      <div class="panel-heading">
        <div><h2>Aday havuzu</h2><p>{{ filteredCandidates.length }} aday listeleniyor</p></div>
        <button class="button button-light" @click="search = ''; statusFilter = 'Tümü'">Filtreleri temizle</button>
      </div>
      <div class="toolbar">
        <div class="search-box"><span>⌕</span><input v-model="search" placeholder="İsim, pozisyon veya e-posta ara..." /></div>
        <select v-model="statusFilter" class="filter-select">
          <option v-for="filter in filters" :key="filter">{{ filter }}</option>
        </select>
      </div>

      <div class="table-wrap">
        <table>
          <thead><tr><th>ADAY</th><th>POZİSYON</th><th>DENEYİM</th><th>BAŞVURU TARİHİ</th><th>DURUM</th><th></th></tr></thead>
          <tbody>
            <tr v-for="candidate in filteredCandidates" :key="candidate.id" @click="selectedCandidate = candidate">
              <td><div class="person"><span class="avatar" :class="candidate.color">{{ candidate.initials }}</span><div><strong>{{ candidate.name }}</strong><small>{{ candidate.email }}</small></div></div></td>
              <td>{{ candidate.role }}</td>
              <td>{{ candidate.experience }}</td>
              <td>{{ candidate.date }}</td>
              <td><span class="status" :class="statusClass(candidate.status)">{{ candidate.status }}</span></td>
              <td><button class="more" aria-label="Aday detayları" @click.stop="selectedCandidate = candidate">•••</button></td>
            </tr>
            <tr v-if="filteredCandidates.length === 0"><td colspan="6" class="empty">Aramanızla eşleşen aday bulunamadı.</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <div v-if="selectedCandidate" class="modal-backdrop" @click.self="selectedCandidate = null">
      <section class="modal">
        <button class="modal-close" @click="selectedCandidate = null">×</button>
        <div class="eyebrow">ADAY DETAYI</div>
        <h2>{{ selectedCandidate.name }}</h2>
        <p class="subtitle">{{ selectedCandidate.role }}</p>
        <div class="detail-row"><span>E-posta</span><strong>{{ selectedCandidate.email }}</strong></div>
        <div class="detail-row"><span>Deneyim</span><strong>{{ selectedCandidate.experience }}</strong></div>
        <div class="detail-row"><span>Başvuru tarihi</span><strong>{{ selectedCandidate.date }}</strong></div>
        <div class="detail-row"><span>Durum</span><strong>{{ selectedCandidate.status }}</strong></div>
        <button class="button button-primary full" @click="selectedCandidate = null">Kapat</button>
      </section>
    </div>
  </main>
</template>

<style scoped>
.page{padding:8px 4px 32px;color:var(--va-text-primary)}.page-header{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-bottom:26px}.eyebrow{font-size:10px;letter-spacing:1.5px;font-weight:800;color:#8b83d8;margin-bottom:8px}h1{font-size:27px;font-weight:750;margin:0 0 7px}.subtitle,.panel-heading p{color:var(--va-text-secondary);font-size:13px;margin:0}.button{border:0;border-radius:8px;padding:11px 16px;font-weight:650;font-size:12px;cursor:pointer}.button-primary{background:#7367f0;color:white}.button-light{background:var(--va-background-element);color:var(--va-text-primary)}.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin-bottom:22px}.stat-card,.panel{background:var(--va-background-element);border:1px solid var(--va-background-border);border-radius:12px}.stat-card{padding:19px;display:flex;align-items:center;gap:14px}.stat-icon{width:42px;height:42px;border-radius:11px;display:grid;place-items:center;font-size:22px}.purple{background:#eeeaff;color:#7668e8}.blue{background:#e8f2ff;color:#4388dc}.orange{background:#fff1e4;color:#e99a48}.green{background:#e5f8ee;color:#31a66a}.stat-card div{display:flex;flex-direction:column;gap:5px}.stat-card small{font-size:11px;color:var(--va-text-secondary)}.stat-card strong{font-size:23px}.positive{color:#25a66a!important}.muted{color:var(--va-text-secondary)}.panel{padding:22px}.panel-heading{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px}.panel-heading h2{font-size:16px;margin:0 0 5px}.toolbar{display:flex;gap:12px;margin-bottom:18px}.search-box{display:flex;align-items:center;gap:9px;flex:1;border:1px solid var(--va-background-border);border-radius:8px;padding:0 12px;color:var(--va-text-secondary)}.search-box input{border:0;outline:0;background:transparent;color:var(--va-text-primary);width:100%;height:40px;font:inherit;font-size:12px}.filter-select{min-width:180px;border:1px solid var(--va-background-border);border-radius:8px;padding:0 12px;background:var(--va-background-element);color:var(--va-text-primary)}.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;text-align:left;white-space:nowrap}th{font-size:10px;letter-spacing:.6px;color:var(--va-text-secondary);font-weight:700;padding:12px 10px;border-bottom:1px solid var(--va-background-border)}td{font-size:12px;padding:14px 10px;border-bottom:1px solid var(--va-background-border)}tbody tr{cursor:pointer}tbody tr:hover{background:var(--va-background-secondary)}.person{display:flex;align-items:center;gap:10px}.person>div{display:flex;flex-direction:column;gap:4px}.person strong{font-size:12px}.person small{font-size:10px;color:var(--va-text-secondary)}.avatar{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;font-size:11px;font-weight:750}.avatar.purple{background:#eeeaff;color:#7668e8}.avatar.blue{background:#e8f2ff;color:#4388dc}.avatar.pink{background:#ffeaf2;color:#d45d91}.avatar.orange{background:#fff1e4;color:#d78a3d}.avatar.green{background:#e5f8ee;color:#31a66a}.status{display:inline-block;padding:5px 9px;border-radius:20px;font-size:10px;font-weight:700;background:#eeeaff;color:#7668e8}.status.degerlendiriliyor,.status.mülakat{background:#e8f2ff;color:#4388dc}.status.teklif{background:#e5f8ee;color:#26945c}.status.olumsuz{background:#ffe9e9;color:#d45c5c}.more{border:0;background:transparent;color:var(--va-text-secondary);cursor:pointer}.empty{text-align:center;padding:30px;color:var(--va-text-secondary)}.modal-backdrop{position:fixed;inset:0;background:#10182880;display:grid;place-items:center;z-index:1000;padding:20px}.modal{position:relative;background:var(--va-background-element);border-radius:14px;padding:28px;width:min(440px,100%);box-shadow:0 20px 60px #0003}.modal h2{margin:0 0 5px;font-size:22px}.modal-close{position:absolute;right:18px;top:14px;border:0;background:transparent;font-size:25px;cursor:pointer;color:var(--va-text-secondary)}.detail-row{display:flex;justify-content:space-between;gap:15px;padding:14px 0;border-bottom:1px solid var(--va-background-border);font-size:12px}.detail-row span{color:var(--va-text-secondary)}.full{width:100%;margin-top:20px}@media(max-width:900px){.stats{grid-template-columns:repeat(2,1fr)}}@media(max-width:600px){.page-header{align-items:flex-start;flex-direction:column}.stats{grid-template-columns:1fr 1fr}.toolbar{flex-direction:column}.filter-select{height:40px}.panel{padding:14px}}
</style>
