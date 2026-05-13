import { createRouter, createWebHistory } from 'vue-router'

import { useAuthStore } from '../stores/auth'
import AppLayout from '../layouts/AppLayout.vue'
import AttendanceView from '../views/AttendanceView.vue'
import DashboardView from '../views/DashboardView.vue'
import DepartmentsView from '../views/DepartmentsView.vue'
import EmployeesView from '../views/EmployeesView.vue'
import FaceRegisterView from '../views/FaceRegisterView.vue'
import LoginView from '../views/LoginView.vue'
import RecordsView from '../views/RecordsView.vue'
import ReportsView from '../views/ReportsView.vue'
import SettingsView from '../views/SettingsView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
      meta: { public: true },
    },
    {
      path: '/terminal',
      name: 'terminal',
      component: AttendanceView,
      props: { standalone: true },
      meta: { public: true },
    },
    {
      path: '/',
      component: AppLayout,
      meta: { requiresAuth: true },
      redirect: '/dashboard',
      children: [
        { path: 'dashboard', name: 'dashboard', component: DashboardView },
        { path: 'departments', name: 'departments', component: DepartmentsView },
        { path: 'employees', name: 'employees', component: EmployeesView },
        { path: 'faces', name: 'faces', component: FaceRegisterView },
        { path: 'attendance', name: 'attendance', component: AttendanceView },
        { path: 'records', name: 'records', component: RecordsView },
        { path: 'reports', name: 'reports', component: ReportsView },
        { path: 'settings', name: 'settings', component: SettingsView },
      ],
    },
  ],
})

router.beforeEach(async (to) => {
  const authStore = useAuthStore()
  await authStore.initialize()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { name: 'login' }
  }

  if (to.name === 'login' && authStore.isAuthenticated) {
    return { name: 'dashboard' }
  }

  return true
})

export default router
