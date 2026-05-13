<script setup lang="ts">
import { ElMessage } from 'element-plus'
import { onBeforeUnmount, onMounted, ref } from 'vue'

const props = withDefaults(
  defineProps<{
    captureButtonText?: string
    autoStart?: boolean
    showControls?: boolean
    showPreview?: boolean
  }>(),
  {
    captureButtonText: '拍摄当前画面',
    autoStart: true,
    showControls: true,
    showPreview: true,
  },
)

const emit = defineEmits<{
  captured: [imageBase64: string]
}>()

const videoRef = ref<HTMLVideoElement | null>(null)
const canvasRef = ref<HTMLCanvasElement | null>(null)
const previewUrl = ref('')
const loading = ref(false)

let mediaStream: MediaStream | null = null

async function startCamera() {
  try {
    loading.value = true
    mediaStream = await navigator.mediaDevices.getUserMedia({
      video: {
        width: { ideal: 1280 },
        height: { ideal: 720 },
        facingMode: 'user',
      },
      audio: false,
    })
    if (videoRef.value) {
      videoRef.value.srcObject = mediaStream
      await videoRef.value.play()
    }
  } catch {
    ElMessage.error('摄像头启动失败，请检查浏览器权限。')
  } finally {
    loading.value = false
  }
}

function stopCamera() {
  mediaStream?.getTracks().forEach((track) => track.stop())
  mediaStream = null
}

function capture() {
  if (!videoRef.value || !canvasRef.value) {
    ElMessage.warning('摄像头尚未准备完成。')
    return
  }
  const video = videoRef.value
  const canvas = canvasRef.value
  canvas.width = video.videoWidth || 1280
  canvas.height = video.videoHeight || 720
  const context = canvas.getContext('2d')
  if (!context) {
    ElMessage.error('无法访问画布上下文。')
    return
  }
  context.drawImage(video, 0, 0, canvas.width, canvas.height)
  previewUrl.value = canvas.toDataURL('image/jpeg', 0.92)
  emit('captured', previewUrl.value)
}

onMounted(() => {
  if (props.autoStart) {
    void startCamera()
  }
})

onBeforeUnmount(() => {
  stopCamera()
})

defineExpose({
  capture,
  startCamera,
  stopCamera,
})
</script>

<template>
  <div class="camera">
    <div class="camera__surface">
      <video ref="videoRef" autoplay playsinline muted></video>
      <div v-if="loading" class="camera__mask">正在连接摄像头...</div>
    </div>
    <canvas ref="canvasRef" class="camera__canvas"></canvas>
    <div v-if="props.showControls" class="camera__actions">
      <el-button type="primary" @click="capture">{{ captureButtonText }}</el-button>
      <el-button @click="startCamera">重新连接</el-button>
    </div>
    <div v-if="props.showPreview && previewUrl" class="camera__preview">
      <img :src="previewUrl" alt="preview" />
    </div>
  </div>
</template>

<style scoped>
.camera {
  display: grid;
  gap: 14px;
  min-height: 0;
  height: 100%;
}

.camera__surface {
  position: relative;
  overflow: hidden;
  border-radius: 24px;
  background: #02111f;
  min-height: 0;
}

.camera video {
  width: 100%;
  height: 100%;
  min-height: 320px;
  object-fit: cover;
}

.camera__mask {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  background: rgba(2, 17, 31, 0.54);
  color: #fff;
}

.camera__canvas {
  display: none;
}

.camera__actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.camera__preview {
  overflow: hidden;
  border-radius: 20px;
  border: 1px solid rgba(17, 24, 39, 0.08);
}

.camera__preview img {
  display: block;
  width: 100%;
}
</style>
