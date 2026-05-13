<script setup lang="ts">
import {
  Calendar,
  Camera,
  DataLine,
  HomeFilled,
  OfficeBuilding,
  Operation,
  Setting,
  SwitchButton,
  User,
} from '@element-plus/icons-vue'
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const menuItems = [
  { path: '/dashboard', label: '概览', icon: HomeFilled },
  { path: '/departments', label: '部门管理', icon: OfficeBuilding },
  { path: '/employees', label: '员工管理', icon: User },
  { path: '/faces', label: '人脸注册', icon: Camera },
  { path: '/attendance', label: '考勤终端', icon: Operation },
  { path: '/records', label: '打卡记录', icon: Calendar },
  { path: '/reports', label: '统计报表', icon: DataLine },
  { path: '/settings', label: '系统设置', icon: Setting },
]

const activePath = computed(() => route.path)

async function handleCommand(command: string) {
  if (command === 'logout') {
    await authStore.logout()
    await router.push('/login')
  }
  if (command === 'terminal') {
    window.open('/terminal', '_blank')
  }
}
</script>

<template>
  <el-container class="shell">
    <el-aside width="250px" class="shell__aside">
      <div class="brand">
        <div class="brand__mark">OA</div>
        <div>
          <div class="brand__title">办公室考勤系统</div>
          <div class="brand__subtitle">Face Attendance Studio</div>
        </div>
      </div>
      <el-menu :default-active="activePath" class="shell__menu" router>
        <el-menu-item v-for="item in menuItems" :key="item.path" :index="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container class="shell__body">
      <el-header class="shell__header">
        <div>
          <div class="shell__eyebrow">办公场景智能考勤</div>
          <h1 class="shell__title">管理员工作台</h1>
        </div>
        <div class="shell__actions">
          <el-tag type="success" effect="dark">可访问终端页面</el-tag>
          <el-dropdown @command="handleCommand">
            <span class="shell__user">
              {{ authStore.displayName }}
              <el-icon><SwitchButton /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="terminal">打开打卡终端</el-dropdown-item>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="shell__main">
        <div class="shell__view">
          <router-view />
        </div>
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.shell {
  height: 100vh;
  overflow: hidden;
}

.shell__body {
  min-width: 0;
  min-height: 0;
}

.shell__aside {
  display: flex;
  flex-direction: column;
  gap: 22px;
  padding: 28px 20px;
  background:
    linear-gradient(180deg, rgba(7, 26, 44, 0.96), rgba(9, 47, 69, 0.92)),
    linear-gradient(180deg, #071a2c, #0b3d59);
  color: #fff;
  overflow: auto;
}

.brand {
  display: flex;
  gap: 14px;
  align-items: center;
}

.brand__mark {
  display: grid;
  width: 52px;
  height: 52px;
  place-items: center;
  border-radius: 18px;
  background: linear-gradient(135deg, #20c997, #0ea5e9);
  color: #072033;
  font-weight: 800;
  font-size: 18px;
}

.brand__title {
  font-size: 18px;
  font-weight: 700;
}

.brand__subtitle {
  margin-top: 4px;
  color: rgba(255, 255, 255, 0.68);
  font-size: 12px;
}

:deep(.shell__menu.el-menu) {
  border-right: none;
  background: transparent;
}

:deep(.shell__menu .el-menu-item) {
  margin-bottom: 8px;
  border-radius: 16px;
  color: rgba(255, 255, 255, 0.78);
}

:deep(.shell__menu .el-menu-item.is-active) {
  background: rgba(255, 255, 255, 0.14);
  color: #fff;
}

.shell__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 18px 20px 0;
  flex-shrink: 0;
}

.shell__eyebrow {
  color: #4b657f;
  font-size: 12px;
}

.shell__title {
  margin: 4px 0 0;
  font-size: 28px;
}

.shell__actions {
  display: flex;
  gap: 14px;
  align-items: center;
}

.shell__user {
  display: flex;
  gap: 8px;
  align-items: center;
  padding: 10px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.88);
  box-shadow: 0 12px 28px rgba(15, 23, 42, 0.08);
  color: #18324f;
  font-weight: 600;
  cursor: pointer;
}

.shell__main {
  min-height: 0;
  padding: 16px 20px 20px;
  overflow: auto;
}

.shell__view {
  display: flex;
  min-width: 0;
  min-height: 0;
  height: 100%;
}

.shell__view > * {
  flex: 1;
  min-width: 0;
  min-height: 0;
}

@media (max-width: 960px) {
  .shell {
    display: block;
    height: auto;
    overflow: visible;
  }

  .shell__aside {
    width: 100%;
  }

  .shell__header {
    flex-direction: column;
    align-items: flex-start;
  }

  .shell__main {
    overflow: visible;
  }

  .shell__view {
    height: auto;
  }
}
</style>
