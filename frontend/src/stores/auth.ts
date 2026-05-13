import { defineStore } from 'pinia'

import client, { tokenStorage, type UserInfo } from '../api/client'

interface LoginPayload {
  username: string
  password: string
}

interface AuthState {
  token: string
  user: UserInfo | null
  initialized: boolean
}

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    token: tokenStorage.get() ?? '',
    user: null,
    initialized: false,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
    displayName: (state) => state.user?.username ?? '管理员',
  },
  actions: {
    setToken(token: string) {
      this.token = token
      tokenStorage.set(token)
    },
    clearSession() {
      this.token = ''
      this.user = null
      this.initialized = true
      tokenStorage.clear()
    },
    async login(payload: LoginPayload) {
      const { data } = await client.post<{ access_token: string }>('/auth/login', payload)
      this.setToken(data.access_token)
      await this.fetchProfile()
      this.initialized = true
    },
    async fetchProfile() {
      if (!this.token) return
      const { data } = await client.get<UserInfo>('/auth/me')
      this.user = data
    },
    async initialize() {
      if (this.initialized) return
      if (this.token) {
        try {
          await this.fetchProfile()
        } catch {
          this.clearSession()
          return
        }
      }
      this.initialized = true
    },
    async logout() {
      try {
        if (this.token) {
          await client.post('/auth/logout')
        }
      } finally {
        this.clearSession()
      }
    },
  },
})
