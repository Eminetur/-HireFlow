import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', {
  state: () => ({
    userName: 'HireFlow Admin',
    email: 'admin@hireflow.dev',
    memberSince: new Date().toLocaleDateString('tr-TR'),
    pfp: '',
    is2FAEnabled: false,
  }),

  actions: {
    toggle2FA() {
      this.is2FAEnabled = !this.is2FAEnabled
    },

    changeUserName(userName: string) {
      this.userName = userName
    },

    updateEmail(email: string) {
      this.email = email
    },
  },
})
