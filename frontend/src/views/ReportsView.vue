<script setup lang="ts">
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

import client, { type MonthlySummaryRow, type TodayOverview } from '../api/client'
import PageBlock from '../components/PageBlock.vue'

const now = new Date()
const year = ref(now.getFullYear())
const month = ref(now.getMonth() + 1)
const daily = ref<TodayOverview | null>(null)
const monthlyRows = ref<MonthlySummaryRow[]>([])
const loading = ref(false)
const chartRef = ref<HTMLDivElement | null>(null)

let chart: echarts.ECharts | null = null

async function loadReports() {
  try {
    loading.value = true
    const [dailyRes, monthlyRes] = await Promise.all([
      client.get<TodayOverview>('/reports/daily'),
      client.get<MonthlySummaryRow[]>('/reports/monthly', {
        params: { year: year.value, month: month.value },
      }),
    ])

    daily.value = dailyRes.data
    monthlyRows.value = monthlyRes.data
    await nextTick()
    renderChart()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '加载统计报表失败。')
  } finally {
    loading.value = false
  }
}

function renderChart() {
  if (!chartRef.value) return

  chart ??= echarts.init(chartRef.value)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { top: 0 },
    grid: { left: 40, right: 20, top: 40, bottom: 20, containLabel: true },
    xAxis: {
      type: 'category',
      data: monthlyRows.value.map((item) => item.name),
    },
    yAxis: { type: 'value' },
    series: [
      {
        name: '准时',
        type: 'bar',
        data: monthlyRows.value.map((item) => item.on_time_count),
        itemStyle: { color: '#0ea5e9' },
      },
      {
        name: '迟到',
        type: 'bar',
        data: monthlyRows.value.map((item) => item.late_count),
        itemStyle: { color: '#f59e0b' },
      },
      {
        name: '早退',
        type: 'bar',
        data: monthlyRows.value.map((item) => item.early_count),
        itemStyle: { color: '#ef4444' },
      },
    ],
  })
  chart.resize()
}

function handleResize() {
  chart?.resize()
}

async function exportReport() {
  try {
    const response = await client.get('/reports/export', {
      params: { year: year.value, month: month.value },
      responseType: 'blob',
    })

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.download = `attendance-report-${year.value}-${String(month.value).padStart(2, '0')}.csv`
    link.click()
    window.URL.revokeObjectURL(url)
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '导出报表失败。')
  }
}

watch([year, month], () => {
  void loadReports()
})

onMounted(() => {
  window.addEventListener('resize', handleResize)
  void loadReports()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
  chart = null
})
</script>

<template>
  <div class="app-page reports">
    <section class="grid-two reports__summary">
      <PageBlock class="screen-card" title="日报概览" subtitle="当天考勤判定统计一览">
        <div class="panel-scroll">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="日期">{{ daily?.date ?? '-' }}</el-descriptions-item>
            <el-descriptions-item label="总记录">{{ daily?.total_records ?? 0 }}</el-descriptions-item>
            <el-descriptions-item label="准时">{{ daily?.on_time ?? 0 }}</el-descriptions-item>
            <el-descriptions-item label="迟到">{{ daily?.late ?? 0 }}</el-descriptions-item>
            <el-descriptions-item label="早退">{{ daily?.early_leave ?? 0 }}</el-descriptions-item>
          </el-descriptions>
        </div>
      </PageBlock>

      <PageBlock class="screen-card" title="月度查询" subtitle="按月份统计员工迟到、早退与准时情况">
        <template #extra>
          <div class="toolbar">
            <el-input-number v-model="year" :min="2024" :max="2035" />
            <el-input-number v-model="month" :min="1" :max="12" />
            <el-button type="primary" @click="loadReports">刷新</el-button>
            <el-button @click="exportReport">导出 CSV</el-button>
          </div>
        </template>
        <div ref="chartRef" class="report-chart"></div>
      </PageBlock>
    </section>

    <PageBlock class="screen-card" title="月度报表明细" subtitle="可直接用于论文截图与数据展示">
      <div class="table-panel">
        <el-table v-loading="loading" :data="monthlyRows" stripe>
          <el-table-column prop="employee_no" label="工号" min-width="120" />
          <el-table-column prop="name" label="姓名" min-width="120" />
          <el-table-column prop="total" label="记录数" min-width="100" />
          <el-table-column prop="on_time_count" label="准时" min-width="100" />
          <el-table-column prop="late_count" label="迟到" min-width="100" />
          <el-table-column prop="early_count" label="早退" min-width="100" />
        </el-table>
      </div>
    </PageBlock>
  </div>
</template>

<style scoped>
.reports {
  grid-template-rows: minmax(0, 0.95fr) minmax(0, 1.05fr);
}

.reports__summary {
  min-height: 0;
}

.report-chart {
  height: 100%;
  min-height: 260px;
}

@media (max-width: 1024px) {
  .reports {
    grid-template-rows: auto;
  }
}
</style>
