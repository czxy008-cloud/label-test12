import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const isLoggedIn = computed(() => !!user.value)

  async function login(username, password) {
    const { data } = await authApi.login({ username, password })
    user.value = data.user
    localStorage.setItem('user', JSON.stringify(data.user))
    return data
  }

  async function register(userData) {
    const { data } = await authApi.register(userData)
    return data
  }

  async function logout() {
    try {
      await authApi.logout()
    } catch (e) {
      console.error(e)
    }
    user.value = null
    localStorage.removeItem('user')
  }

  async function checkAuth() {
    try {
      const { data } = await authApi.status()
      if (data.logged_in) {
        user.value = data.user
        localStorage.setItem('user', JSON.stringify(data.user))
      } else {
        user.value = null
        localStorage.removeItem('user')
      }
    } catch (e) {
      user.value = null
      localStorage.removeItem('user')
    }
  }

  return { user, isLoggedIn, login, register, logout, checkAuth }
})
