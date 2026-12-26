import { createPinia } from 'pinia'

const STORAGE_KEY = 'hireflow_app_data'

const pinia = createPinia()

pinia.use(({ store }) => {
  if (store.$id !== 'hireflow') return

  if (typeof window === 'undefined') return

  try {
    const savedData = localStorage.getItem(STORAGE_KEY)

    if (savedData) {
      const parsedData = JSON.parse(savedData)

      if (parsedData && typeof parsedData === 'object' && !Array.isArray(parsedData)) {
        store.$patch(parsedData)
      }
    }
  } catch (error) {
    console.error('HireFlow kayıtlı verileri yüklenemedi:', error)
  }

  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(store.$state))
  } catch (error) {
    console.error('HireFlow başlangıç verileri kaydedilemedi:', error)
  }

  store.$subscribe(
    (_mutation, state) => {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(state))
      } catch (error) {
        console.error('HireFlow verileri kaydedilemedi:', error)
      }
    },
    { detached: true },
  )
})

export default pinia
