<script setup lang="ts">
import { computed, ref } from 'vue'
import { useHireFlowStore, type TeamMember } from '../../stores/hireflow'

const store = useHireFlowStore()
const search = ref('')
const roleFilter = ref('Tümü')
const statusFilter = ref('Tümü')
const showForm = ref(false)
const selected = ref<TeamMember | null>(null)
const editingId = ref<number | null>(null)

const form = ref({
  name: '',
  email: '',
  role: 'İşe Alım Uzmanı',
  department: 'İnsan Kaynakları',
})

const roles = ['Yönetici', 'İşe Alım Uzmanı', 'Görüşmeci', 'Görüntüleyici']
const departments = computed(() =>
  store.departments.filter((department) => department.active).map((department) => department.name),
)
const members = computed(() => store.teamMembers)

const filteredMembers = computed(() =>
  members.value.filter((member) => {
    const query = search.value.toLocaleLowerCase('tr')
    const matchesSearch = `${member.name} ${member.email} ${member.department}`.toLocaleLowerCase('tr').includes(query)
    const matchesRole = roleFilter.value === 'Tümü' || member.role === roleFilter.value
    const matchesStatus =
      statusFilter.value === 'Tümü' ||
      (statusFilter.value === 'Aktif' && member.active) ||
      (statusFilter.value === 'Pasif' && !member.active)

    return matchesSearch && matchesRole && matchesStatus
  }),
)

const activeCount = computed(() => members.value.filter((member) => member.active).length)
const inactiveCount = computed(() => members.value.filter((member) => !member.active).length)
const recruiterCount = computed(() => members.value.filter((member) => member.role === 'İşe Alım Uzmanı').length)

function openCreate() {
  editingId.value = null
  form.value = {
    name: '',
    email: '',
    role: 'İşe Alım Uzmanı',
    department: departments.value[0] ?? '',
  }
  showForm.value = true
}

function openEdit(member: TeamMember) {
  editingId.value = member.id
  form.value = {
    name: member.name,
    email: member.email,
    role: member.role,
    department: member.department,
  }
  showForm.value = true
}

function saveMember() {
  if (!form.value.name.trim() || !form.value.email.trim() || !form.value.department) return

  const success =
    editingId.value !== null
      ? store.updateTeamMember(editingId.value, form.value)
      : store.addTeamMember(form.value) !== null

  if (!success) {
    window.alert('E-posta zaten kayıtlı olabilir veya departman artık aktif değildir.')
    return
  }

  showForm.value = false
}

function toggleStatus(member: TeamMember) {
  store.toggleTeamMember(member.id)
}

function deleteMember(member: TeamMember) {
  if (!window.confirm(`${member.name} kullanıcısını silmek istiyor musun?`)) return
  store.deleteTeamMember(member.id)
  selected.value = null
}

function roleClass(role: string) {
  if (role === 'Yönetici') return 'admin'
  if (role === 'İşe Alım Uzmanı') return 'recruiter'
  if (role === 'Görüşmeci') return 'interviewer'
  return 'viewer'
}
</script>

<template>
  <main class="page">
    <header class="page-header">
      <div>
        <div class="eyebrow">EKİP VE ERİŞİM YÖNETİMİ</div>
        <h1>Ekip Yönetimi</h1>
        <p class="subtitle">HireFlow kullanıcılarını, ekip rollerini ve erişim durumlarını yönetin.</p>
      </div>
      <button class="button button-primary" @click="openCreate">＋ Kullanıcı davet et</button>
    </header>

    <section class="stats">
      <article class="stat-card">
        <span class="stat-icon purple">♙</span>
        <div>
          <small>Toplam kullanıcı</small><strong>{{ members.length }}</strong
          ><small>Tüm ekip üyeleri</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon green">✓</span>
        <div>
          <small>Aktif kullanıcı</small><strong>{{ activeCount }}</strong
          ><small>Sisteme erişebilir</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon blue">◎</span>
        <div>
          <small>İşe alım uzmanı</small><strong>{{ recruiterCount }}</strong
          ><small>İşe alım ekibi</small>
        </div>
      </article>
      <article class="stat-card">
        <span class="stat-icon orange">◷</span>
        <div>
          <small>Pasif kullanıcı</small><strong>{{ inactiveCount }}</strong
          ><small>Erişimi kapalı</small>
        </div>
      </article>
    </section>

    <section class="panel">
      <div class="panel-heading">
        <div>
          <h2>Ekip üyeleri</h2>
          <p>{{ filteredMembers.length }} kullanıcı listeleniyor</p>
        </div>
        <button
          class="button button-light"
          @click="
            () => {
              search = ''
              roleFilter = 'Tümü'
              statusFilter = 'Tümü'
            }
          "
        >
          Filtreleri temizle
        </button>
      </div>

      <div class="toolbar">
        <div class="search-box">
          <span>⌕</span>
          <input v-model="search" placeholder="İsim, e-posta veya departman ara..." />
        </div>
        <select v-model="roleFilter">
          <option>Tümü</option>
          <option v-for="role in roles" :key="role">{{ role }}</option>
        </select>
        <select v-model="statusFilter">
          <option>Tümü</option>
          <option>Aktif</option>
          <option>Pasif</option>
        </select>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>KULLANICI</th>
              <th>ROL</th>
              <th>DEPARTMAN</th>
              <th>SON AKTİVİTE</th>
              <th>DURUM</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="member in filteredMembers" :key="member.id" @click="selected = member">
              <td>
                <div class="person">
                  <span class="avatar">{{ member.initials }}</span>
                  <div>
                    <strong>{{ member.name }}</strong
                    ><small>{{ member.email }}</small>
                  </div>
                </div>
              </td>
              <td>
                <span class="role" :class="roleClass(member.role)">{{ member.role }}</span>
              </td>
              <td>{{ member.department }}</td>
              <td>{{ member.lastActive }}</td>
              <td>
                <span class="status" :class="member.active ? 'active' : 'inactive'">{{
                  member.active ? 'Aktif' : 'Pasif'
                }}</span>
              </td>
              <td><button class="more" @click.stop="selected = member">•••</button></td>
            </tr>
            <tr v-if="filteredMembers.length === 0">
              <td colspan="6" class="empty">Aramanızla eşleşen kullanıcı bulunamadı.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="permissions-panel">
      <div class="permissions-heading">
        <div>
          <h2>Kullanıcı rolleri ve yetkiler</h2>
          <p>Her rolün platform içerisindeki temel erişim kapsamı.</p>
        </div>
      </div>
      <div class="permission-grid">
        <article class="permission-card">
          <span class="role-icon admin-icon">♛</span>
          <h3>Yönetici</h3>
          <p>Platformun tüm modüllerini ve kullanıcılarını yönetebilir.</p>
          <span class="permission-label">Tam erişim</span>
        </article>
        <article class="permission-card">
          <span class="role-icon recruiter-icon">◎</span>
          <h3>İşe Alım Uzmanı</h3>
          <p>İlanları, adayları, başvuruları ve mülakatları yönetebilir.</p>
          <span class="permission-label">İşe alım yönetimi</span>
        </article>
        <article class="permission-card">
          <span class="role-icon interviewer-icon">✓</span>
          <h3>Görüşmeci</h3>
          <p>Atandığı adayları görüntüleyebilir ve değerlendirme yapabilir.</p>
          <span class="permission-label">Sınırlı erişim</span>
        </article>
        <article class="permission-card">
          <span class="role-icon viewer-icon">◉</span>
          <h3>Görüntüleyici</h3>
          <p>Yetkisi dahilindeki bilgileri salt okunur olarak görüntüler.</p>
          <span class="permission-label">Salt okunur</span>
        </article>
      </div>
    </section>

    <div v-if="showForm" class="modal-backdrop" @click.self="showForm = false">
      <form class="modal" @submit.prevent="saveMember">
        <button type="button" class="modal-close" @click="showForm = false">×</button>
        <div class="eyebrow">EKİP YÖNETİMİ</div>
        <h2>{{ editingId ? 'Kullanıcıyı düzenle' : 'Yeni kullanıcı daveti' }}</h2>
        <p class="subtitle">Kullanıcı bilgilerini ve erişim rolünü belirleyin.</p>

        <label>Ad soyad<input v-model="form.name" required placeholder="Ad Soyad" /></label>
        <label>E-posta adresi<input v-model="form.email" type="email" required placeholder="ornek@sirket.com" /></label>
        <label
          >Kullanıcı rolü<select v-model="form.role">
            <option v-for="role in roles" :key="role">{{ role }}</option>
          </select></label
        >
        <label
          >Departman<select v-model="form.department">
            <option v-for="department in departments" :key="department">{{ department }}</option>
          </select></label
        >

        <div class="modal-actions">
          <button type="button" class="button button-light" @click="showForm = false">Vazgeç</button>
          <button type="submit" class="button button-primary">
            {{ editingId ? 'Değişiklikleri kaydet' : 'Kullanıcıyı ekle' }}
          </button>
        </div>
      </form>
    </div>

    <div v-if="selected" class="modal-backdrop" @click.self="selected = null">
      <section class="modal detail-modal">
        <button class="modal-close" @click="selected = null">×</button>
        <div class="eyebrow">KULLANICI PROFİLİ</div>
        <div class="profile-heading">
          <span class="avatar large-avatar">{{ selected.initials }}</span>
          <div>
            <h2>{{ selected.name }}</h2>
            <p>{{ selected.email }}</p>
          </div>
        </div>

        <div class="detail-row">
          <span>Kullanıcı rolü</span><strong>{{ selected.role }}</strong>
        </div>
        <div class="detail-row">
          <span>Departman</span><strong>{{ selected.department }}</strong>
        </div>
        <div class="detail-row">
          <span>Hesap durumu</span><strong>{{ selected.active ? 'Aktif' : 'Pasif' }}</strong>
        </div>
        <div class="detail-row">
          <span>Son aktivite</span><strong>{{ selected.lastActive }}</strong>
        </div>

        <div class="modal-actions">
          <button class="button button-danger" @click="deleteMember(selected!)">Kullanıcıyı sil</button>
          <button class="button button-light" @click="toggleStatus(selected!)">
            {{ selected.active ? 'Pasifleştir' : 'Aktifleştir' }}
          </button>
          <button
            class="button button-primary"
            @click="
              () => {
                openEdit(selected!)
                selected = null
              }
            "
          >
            Düzenle
          </button>
        </div>
      </section>
    </div>
  </main>
</template>

<style scoped>
.page {
  padding: 8px 4px 32px;
  color: var(--va-text-primary);
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 25px;
}
.eyebrow {
  font-size: 10px;
  letter-spacing: 1.5px;
  font-weight: 800;
  color: #8b83d8;
  margin-bottom: 8px;
}
h1 {
  font-size: 27px;
  font-weight: 750;
  margin: 0 0 7px;
}
.subtitle,
.panel-heading p,
.permissions-heading p {
  color: var(--va-text-secondary);
  font-size: 13px;
  margin: 0;
}
.button {
  border: 0;
  border-radius: 8px;
  padding: 11px 14px;
  font-weight: 650;
  font-size: 11px;
  cursor: pointer;
}
.button-primary {
  background: #7367f0;
  color: white;
}
.button-light {
  background: var(--va-background-secondary);
  color: var(--va-text-primary);
}
.button-danger {
  background: #fff0f0;
  color: #d65353;
}
.stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 20px;
}
.stat-card,
.panel,
.permissions-panel {
  background: var(--va-background-element);
  border: 1px solid var(--va-background-border);
  border-radius: 12px;
}
.stat-card {
  padding: 18px;
  display: flex;
  align-items: center;
  gap: 13px;
}
.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  font-size: 20px;
}
.purple {
  background: #eeeaff;
  color: #7668e8;
}
.blue {
  background: #e8f2ff;
  color: #4388dc;
}
.orange {
  background: #fff1e4;
  color: #e99a48;
}
.green {
  background: #e5f8ee;
  color: #31a66a;
}
.stat-card div {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.stat-card small {
  font-size: 11px;
  color: var(--va-text-secondary);
}
.stat-card strong {
  font-size: 22px;
}
.panel,
.permissions-panel {
  padding: 22px;
  margin-bottom: 18px;
}
.panel-heading,
.permissions-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 19px;
}
.panel-heading h2,
.permissions-heading h2 {
  font-size: 16px;
  margin: 0 0 5px;
}
.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 18px;
}
.toolbar select {
  min-width: 155px;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 10px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font-size: 11px;
}
.search-box {
  display: flex;
  align-items: center;
  gap: 9px;
  flex: 1;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 12px;
  color: var(--va-text-secondary);
}
.search-box input {
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--va-text-primary);
  width: 100%;
  height: 40px;
  font: inherit;
  font-size: 12px;
}
.table-wrap {
  overflow-x: auto;
}
table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
  white-space: nowrap;
}
th {
  font-size: 9px;
  letter-spacing: 0.6px;
  color: var(--va-text-secondary);
  font-weight: 700;
  padding: 12px 10px;
  border-bottom: 1px solid var(--va-background-border);
}
td {
  font-size: 11px;
  padding: 13px 10px;
  border-bottom: 1px solid var(--va-background-border);
}
tbody tr {
  cursor: pointer;
}
tbody tr:hover {
  background: var(--va-background-secondary);
}
.person {
  display: flex;
  align-items: center;
  gap: 10px;
}
.person > div {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.person strong {
  font-size: 11px;
}
.person small {
  font-size: 10px;
  color: var(--va-text-secondary);
}
.avatar {
  width: 35px;
  height: 35px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  flex: none;
  background: #eeeaff;
  color: #7668e8;
  font-size: 10px;
  font-weight: 750;
}
.role,
.status {
  display: inline-block;
  padding: 5px 9px;
  border-radius: 20px;
  font-size: 9px;
  font-weight: 750;
}
.admin {
  background: #eeeaff;
  color: #7668e8;
}
.recruiter {
  background: #e5f8ee;
  color: #26945c;
}
.interviewer {
  background: #e8f2ff;
  color: #4388dc;
}
.viewer {
  background: #fff1e4;
  color: #d78a3d;
}
.status.active {
  background: #e5f8ee;
  color: #26945c;
}
.status.inactive {
  background: #ffe9e9;
  color: #d45c5c;
}
.more {
  border: 0;
  background: transparent;
  color: var(--va-text-secondary);
  cursor: pointer;
}
.empty {
  text-align: center;
  padding: 30px;
  color: var(--va-text-secondary);
}
.permission-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 13px;
}
.permission-card {
  border: 1px solid var(--va-background-border);
  border-radius: 10px;
  padding: 17px;
}
.role-icon {
  width: 37px;
  height: 37px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  font-size: 18px;
}
.admin-icon {
  background: #eeeaff;
  color: #7668e8;
}
.recruiter-icon {
  background: #e5f8ee;
  color: #26945c;
}
.interviewer-icon {
  background: #e8f2ff;
  color: #4388dc;
}
.viewer-icon {
  background: #fff1e4;
  color: #d78a3d;
}
.permission-card h3 {
  font-size: 13px;
  margin: 13px 0 7px;
}
.permission-card p {
  font-size: 10px;
  color: var(--va-text-secondary);
  line-height: 1.6;
  min-height: 46px;
  margin: 0 0 13px;
}
.permission-label {
  font-size: 9px;
  color: var(--va-text-secondary);
  font-weight: 700;
}
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: #10182880;
  display: grid;
  place-items: center;
  z-index: 1000;
  padding: 20px;
}
.modal {
  position: relative;
  background: var(--va-background-element);
  border-radius: 14px;
  padding: 28px;
  width: min(470px, 100%);
  max-height: 90vh;
  overflow: auto;
  box-shadow: 0 20px 60px #0003;
}
.modal h2 {
  font-size: 21px;
  margin: 0 0 7px;
}
.modal-close {
  position: absolute;
  right: 18px;
  top: 14px;
  border: 0;
  background: transparent;
  font-size: 25px;
  cursor: pointer;
  color: var(--va-text-secondary);
}
.modal label {
  display: flex;
  flex-direction: column;
  gap: 7px;
  font-size: 11px;
  font-weight: 650;
  margin-top: 15px;
}
.modal input,
.modal select {
  width: 100%;
  height: 40px;
  border: 1px solid var(--va-background-border);
  border-radius: 8px;
  padding: 0 10px;
  background: var(--va-background-element);
  color: var(--va-text-primary);
  font: inherit;
  font-weight: 400;
}
.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 9px;
  margin-top: 24px;
  flex-wrap: wrap;
}
.profile-heading {
  display: flex;
  align-items: center;
  gap: 13px;
  margin: 22px 0;
}
.profile-heading h2 {
  margin: 0 0 5px;
}
.profile-heading p {
  font-size: 11px;
  color: var(--va-text-secondary);
  margin: 0;
}
.large-avatar {
  width: 50px;
  height: 50px;
  font-size: 14px;
}
.detail-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 0;
  border-bottom: 1px solid var(--va-background-border);
  font-size: 11px;
}
.detail-row span {
  color: var(--va-text-secondary);
}
@media (max-width: 1000px) {
  .permission-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
@media (max-width: 650px) {
  .page-header {
    align-items: flex-start;
    flex-direction: column;
  }
  .toolbar {
    flex-direction: column;
  }
  .toolbar select {
    height: 40px;
  }
  .panel,
  .permissions-panel {
    padding: 14px;
  }
  .permission-grid {
    grid-template-columns: 1fr;
  }
}
</style>
