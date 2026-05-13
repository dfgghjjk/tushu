<script setup lang="ts">
import { ElMessage } from 'element-plus'
import { onMounted, ref } from 'vue'

import client, { type Employee, type FaceProfile } from '../api/client'
import CameraCapture from '../components/CameraCapture.vue'
import PageBlock from '../components/PageBlock.vue'

const cameraRef = ref<InstanceType<typeof CameraCapture> | null>(null)
const employees = ref<Employee[]>([])
const selectedEmployeeId = ref<number | null>(null)
const latestProfile = ref<FaceProfile | null>(null)
const loading = ref(false)

async function loadEmployees() {
  try {
    const { data } = await client.get<Employee[]>('/employees')
    employees.value = data
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '加载员工列表失败。')
  }
}

async function handleCaptured(imageBase64: string) {
  if (!selectedEmployeeId.value) {
    ElMessage.warning('请先选择要注册的员工。')
    return
  }

  try {
    loading.value = true
    const { data } = await client.post<FaceProfile>('/faces/register', {
      employee_id: selectedEmployeeId.value,
      image_base64: imageBase64,
      sample_count: 1,
    })

    latestProfile.value = data
    ElMessage.success('人脸模板注册成功。')
    await loadEmployees()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '注册人脸模板失败。')
  } finally {
    loading.value = false
  }
}

function triggerCapture() {
  cameraRef.value?.capture()
}

function reconnectCamera() {
  void cameraRef.value?.startCamera()
}

onMounted(loadEmployees)
</script>

<template>
  <div class="app-page face-register">
    <PageBlock class="screen-card" title="人脸注册" subtitle="选择员工后采集当前画面并生成特征模板">
      <el-form label-position="top">
        <el-form-item label="目标员工">
          <el-select v-model="selectedEmployeeId" placeholder="请选择员工">
            <el-option
              v-for="item in employees"
              :key="item.id"
              :label="`${item.employee_no} - ${item.name}`"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
      </el-form>

      <CameraCapture
        ref="cameraRef"
        capture-button-text="拍摄注册样本"
        :show-controls="false"
        :show-preview="false"
        @captured="handleCaptured"
      />

      <div class="face-register__actions">
        <el-button @click="reconnectCamera">重新连接</el-button>
        <el-button type="primary" :loading="loading" @click="triggerCapture">采集并注册</el-button>
      </div>

      <el-alert
        v-if="latestProfile"
        type="success"
        show-icon
        :title="`注册成功，特征版本：${latestProfile.feature_version}`"
        :description="`质量分数：${latestProfile.quality_score.toFixed(3)}，样本数：${latestProfile.sample_count}`"
      />
    </PageBlock>

    <PageBlock class="screen-card" title="注册状态" subtitle="快速查看哪些员工已完成模板录入">
      <div class="table-panel">
        <el-table :data="employees" stripe>
          <el-table-column prop="employee_no" label="工号" min-width="120" />
          <el-table-column prop="name" label="姓名" min-width="120" />
          <el-table-column prop="department_name" label="部门" min-width="140" />
          <el-table-column prop="has_face_profile" label="状态" min-width="120">
            <template #default="{ row }">
              <el-tag :type="row.has_face_profile ? 'success' : 'warning'">
                {{ row.has_face_profile ? '已注册' : '待注册' }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </PageBlock>
  </div>
</template>

<style scoped>
.face-register {
  grid-template-columns: minmax(0, 1.05fr) minmax(320px, 0.95fr);
}

.face-register__actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

@media (max-width: 1024px) {
  .face-register {
    grid-template-columns: 1fr;
  }
}
</style>
