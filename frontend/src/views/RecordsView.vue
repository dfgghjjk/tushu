<script setup lang="ts">
import { ElMessage } from 'element-plus'
import { onMounted, ref } from 'vue'

import client, { type AttendanceRecord } from '../api/client'
import PageBlock from '../components/PageBlock.vue'

const records = ref<AttendanceRecord[]>([])
const loading = ref(false)
const selectedDate = ref('')

async function loadRecords() {
  try {
    loading.value = true
    const { data } = await client.get<AttendanceRecord[]>('/attendance/records', {
      params: selectedDate.value ? { target_date: selectedDate.value } : {},
    })
    records.value = data
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '加载打卡记录失败。')
  } finally {
    loading.value = false
  }
}

onMounted(loadRecords)
</script>

<template>
  <PageBlock title="打卡记录" subtitle="按日期查询员工的打卡明细与判定结果">
    <template #extra>
      <div class="toolbar">
        <el-input v-model="selectedDate" placeholder="YYYY-MM-DD" style="width: 180px" clearable />
        <el-button type="primary" @click="loadRecords">查询</el-button>
      </div>
    </template>

    <el-table v-loading="loading" :data="records" stripe>
      <el-table-column prop="employee_no" label="工号" min-width="120" />
      <el-table-column prop="employee_name" label="姓名" min-width="120" />
      <el-table-column prop="record_date" label="日期" min-width="120" />
      <el-table-column prop="check_time" label="打卡时间" min-width="180" />
      <el-table-column prop="check_type" label="类型" min-width="120" />
      <el-table-column prop="result_type" label="结果" min-width="120" />
      <el-table-column prop="similarity_score" label="相似度" min-width="120">
        <template #default="{ row }">{{ row.similarity_score.toFixed(3) }}</template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" min-width="180" />
    </el-table>
  </PageBlock>
</template>
