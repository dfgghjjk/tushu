<script setup lang="ts">
import { Lock, User } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { API_BASE_URL } from '../api/client'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = reactive({
  username: 'admin',
  password: 'admin123',
})

const loading = ref(false)

async function handleLogin() {
  try {
    loading.value = true
    await authStore.login(form)
    ElMessage.success('登录成功，欢迎回来。')
    await router.push('/dashboard')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '登录失败，请检查用户名和密码。')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login">
    <div class="login__hero">
      <div class="login__badge">毕业设计原型系统</div>
      <h1>基于深度学习的人脸识别办公室考勤系统</h1>
      <p>
        这套界面用于展示员工管理、人脸模板注册、实时考勤识别、统计报表与系统参数配置的完整闭环。
      </p>
      <div class="login__tips">
        <span>默认账号：admin</span>
        <span>默认密码：admin123</span>
      </div>
      <div class="login__api">API：{{ API_BASE_URL }}</div>
    </div>

    <div class="page-card login__panel">
      <div>
        <div class="login__eyebrow">管理员入口</div>
        <h2>登录后台工作台</h2>
      </div>
      <el-form label-position="top" class="login__form" @submit.prevent="handleLogin">
        <el-form-item label="用户名">
          <el-input v-model="form.username" :prefix-icon="User" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            :prefix-icon="Lock"
            type="password"
            placeholder="请输入密码"
            show-password
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-button type="primary" size="large" :loading="loading" @click="handleLogin">
          进入系统
        </el-button>
        <el-link href="/terminal" type="primary">直接打开打卡终端</el-link>
      </el-form>
    </div>
  </div>
</template>

<style scoped>
.login {
  display: grid;
  min-height: 100vh;
  grid-template-columns: 1.1fr 0.9fr;
  align-items: stretch;
}

.login__hero {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 64px;
  background:
    linear-gradient(160deg, rgba(13, 42, 60, 0.9), rgba(11, 97, 112, 0.86)),
    linear-gradient(180deg, #0a2b41, #0c5f65);
  color: #fff;
}

.login__badge {
  width: fit-content;
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
  font-size: 12px;
  letter-spacing: 0.08em;
}

.login__hero h1 {
  margin: 22px 0 16px;
  font-size: 42px;
  line-height: 1.15;
}

.login__hero p {
  max-width: 580px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 16px;
}

.login__tips {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 28px;
}

.login__tips span,
.login__api {
  width: fit-content;
  padding: 10px 14px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.12);
  color: rgba(255, 255, 255, 0.88);
  font-size: 13px;
}

.login__api {
  margin-top: 12px;
}

.login__panel {
  display: grid;
  gap: 22px;
  align-content: center;
  margin: 32px;
  padding: 42px;
}

.login__eyebrow {
  color: #1e7a82;
  font-size: 13px;
  font-weight: 700;
}

.login__panel h2 {
  margin: 8px 0 0;
  font-size: 30px;
}

.login__form {
  display: grid;
  gap: 10px;
}

@media (max-width: 960px) {
  .login {
    grid-template-columns: 1fr;
  }

  .login__hero {
    padding: 40px 24px;
  }

  .login__panel {
    margin: 0 16px 24px;
    padding: 28px;
  }
}
</style>
