<script setup lang="ts">
import { ElMessage } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'

import client, { type SettingItem } from '../api/client'
import PageBlock from '../components/PageBlock.vue'

const settings = ref<SettingItem[]>([])
const savingKey = ref('')
const editingValues = reactive<Record<string, string>>({})

async function loadSettings() {
  try {
    const { data } = await client.get<SettingItem[]>('/settings')
    settings.value = data
    data.forEach((item) => {
      editingValues[item.config_key] = item.config_value
    })
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '加载系统配置失败。')
  }
}

async function save(item: SettingItem) {
  try {
    savingKey.value = item.config_key
    await client.put(`/settings/${item.config_key}`, {
      config_value: editingValues[item.config_key],
    })
    ElMessage.success(`配置 ${item.config_key} 已更新。`)
    await loadSettings()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '更新配置失败。')
  } finally {
    savingKey.value = ''
  }
}

onMounted(loadSettings)
</script>

<template>
  <PageBlock title="系统设置" subtitle="维护识别阈值等可配置参数">
    <el-table :data="settings" stripe>
      <el-table-column prop="config_key" label="配置项" min-width="220" />
      <el-table-column prop="description" label="说明" min-width="240" />
      <el-table-column label="当前值" min-width="220">
        <template #default="{ row }">
          <el-input v-model="editingValues[row.config_key]" />
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button
            type="primary"
            :loading="savingKey === row.config_key"
            @click="save(row)"
          >
            保存
          </el-button>
        </template>
      </el-table-column>
    </el-table>
  </PageBlock>
</template>
