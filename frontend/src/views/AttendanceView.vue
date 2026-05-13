<script setup lang="ts">
import { ElMessage } from 'element-plus'
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import client, { type AttendanceDecision } from '../api/client'
import CameraCapture from '../components/CameraCapture.vue'
import PageBlock from '../components/PageBlock.vue'

const props = withDefaults(
  defineProps<{
    standalone?: boolean
  }>(),
  {
    standalone: false,
  },
)

const router = useRouter()
const cameraRef = ref<InstanceType<typeof CameraCapture> | null>(null)
const latestResult = ref<AttendanceDecision | null>(null)
const latestMode = ref<'recognize' | 'checkin'>('recognize')
const loading = ref(false)

function requestCapture(mode: 'recognize' | 'checkin') {
  latestMode.value = mode
  cameraRef.value?.capture()
}

function reconnectCamera() {
  void cameraRef.value?.startCamera()
}

async function handleCaptured(imageBase64: string) {
  const endpoint = latestMode.value === 'recognize' ? '/attendance/recognize' : '/attendance/check-in'

  try {
    loading.value = true
    const { data } = await client.post<AttendanceDecision>(endpoint, { image_base64: imageBase64 })
    latestResult.value = data

    if (data.matched) {
      ElMessage.success(latestMode.value === 'recognize' ? '识别完成。' : '打卡成功。')
    } else {
      ElMessage.warning(data.message)
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '识别请求失败。')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div :class="props.standalone ? 'terminal terminal--public app-page' : 'terminal app-page'">
    <PageBlock
      class="screen-card"
      :title="props.standalone ? '办公室打卡终端' : '实时考勤终端'"
      subtitle="摄像头采集后可先预览识别结果，再提交正式打卡"
    >
      <template #extra>
        <el-button v-if="props.standalone" @click="router.push('/login')">返回后台登录</el-button>
      </template>

      <div class="grid-two terminal__grid">
        <CameraCapture
          ref="cameraRef"
          capture-button-text="拍摄当前人脸"
          :show-controls="false"
          :show-preview="false"
          @captured="handleCaptured"
        />

        <div class="terminal__panel">
          <div class="terminal__actions">
            <el-button @click="reconnectCamera">重新连接</el-button>
            <el-button type="info" :loading="loading" @click="requestCapture('recognize')">仅识别预览</el-button>
            <el-button type="primary" :loading="loading" @click="requestCapture('checkin')">正式打卡</el-button>
          </div>

          <div v-if="latestResult" class="terminal__result page-card">
            <div class="terminal__headline">
              <strong>{{ latestResult.matched ? '识别成功' : '未匹配到员工' }}</strong>
              <el-tag :type="latestResult.matched ? 'success' : 'danger'">
                {{ latestResult.matched ? 'Matched' : 'No Match' }}
              </el-tag>
            </div>

            <p class="terminal__message">{{ latestResult.message }}</p>

            <div class="panel-scroll">
              <el-descriptions :column="1" border>
                <el-descriptions-item label="员工姓名">{{ latestResult.employee_name ?? '-' }}</el-descriptions-item>
                <el-descriptions-item label="员工工号">{{ latestResult.employee_no ?? '-' }}</el-descriptions-item>
                <el-descriptions-item label="相似度">
                  {{ latestResult.similarity_score.toFixed(3) }}
                </el-descriptions-item>
                <el-descriptions-item label="质量分数">
                  {{ latestResult.quality_score.toFixed(3) }}
                </el-descriptions-item>
                <el-descriptions-item label="打卡类型">{{ latestResult.check_type ?? '-' }}</el-descriptions-item>
                <el-descriptions-item label="判定结果">{{ latestResult.result_type ?? '-' }}</el-descriptions-item>
              </el-descriptions>
            </div>
          </div>
        </div>
      </div>
    </PageBlock>
  </div>
</template>

<style scoped>
.terminal {
  gap: 16px;
}

.terminal--public {
  max-width: 1220px;
  margin: 0 auto;
  padding: 24px 18px;
}

.terminal__grid {
  min-height: 0;
}

.terminal__panel {
  display: grid;
  grid-template-rows: auto minmax(0, 1fr);
  gap: 16px;
  min-height: 0;
}

.terminal__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.terminal__result {
  display: grid;
  gap: 14px;
  min-height: 0;
  padding: 18px;
}

.terminal__headline {
  display: flex;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
}

.terminal__message {
  margin: 0;
  color: #5f748f;
}

@media (max-width: 960px) {
  .terminal--public {
    padding: 18px 14px;
  }
}
</style>
