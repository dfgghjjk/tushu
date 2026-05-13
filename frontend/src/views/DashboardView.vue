<script setup lang="ts">
import { ElMessage } from 'element-plus'
import { onMounted, ref } from 'vue'

import client, {
  type AttendanceRecord,
  type Department,
  type Employee,
  type SettingItem,
  type TodayOverview,
} from '../api/client'
import PageBlock from '../components/PageBlock.vue'
import StatCard from '../components/StatCard.vue'

const overview = ref<TodayOverview | null>(null)
const employees = ref<Employee[]>([])
const departments = ref<Department[]>([])
const settings = ref<SettingItem[]>([])
const recentRecords = ref<AttendanceRecord[]>([])
const loading = ref(false)

async function loadDashboard() {
  try {
    loading.value = true
    const [overviewRes, employeeRes, departmentRes, settingsRes, recordsRes] = await Promise.all([
      client.get<TodayOverview>('/attendance/statistics'),
      client.get<Employee[]>('/employees'),
      client.get<Department[]>('/departments'),
      client.get<SettingItem[]>('/settings'),
      client.get<AttendanceRecord[]>('/attendance/records'),
    ])

    overview.value = overviewRes.data
    employees.value = employeeRes.data
    departments.value = departmentRes.data
    settings.value = settingsRes.data
    recentRecords.value = recordsRes.data.slice(0, 6)
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '加载概览数据失败。')
  } finally {
    loading.value = false
  }
}

onMounted(loadDashboard)
</script>

<template>
  <div class="app-page dashboard">
    <section class="grid-three dashboard__stats">
      <StatCard label="员工总数" :value="employees.length" description="当前已录入系统的员工规模" accent="#0ea5e9" />
      <StatCard label="部门数量" :value="departments.length" description="后台维护中的组织结构数量" accent="#10b981" />
      <StatCard
        label="今日打卡"
        :value="overview?.total_records ?? 0"
        description="当天已写入的考勤记录总数"
        accent="#f59e0b"
      />
    </section>

    <section class="grid-two dashboard__middle">
      <PageBlock class="screen-card" title="今日考勤概览" subtitle="实时查看当前打卡完成情况">
        <el-skeleton :loading="loading" animated :rows="6">
          <div class="overview-grid">
            <div class="overview-item">
              <strong>{{ overview?.on_time ?? 0 }}</strong>
              <span>准时</span>
            </div>
            <div class="overview-item">
              <strong>{{ overview?.late ?? 0 }}</strong>
              <span>迟到</span>
            </div>
            <div class="overview-item">
              <strong>{{ overview?.early_leave ?? 0 }}</strong>
              <span>早退</span>
            </div>
            <div class="overview-item">
              <strong>{{ overview?.duplicate ?? 0 }}</strong>
              <span>重复打卡</span>
            </div>
          </div>
        </el-skeleton>
      </PageBlock>

      <PageBlock class="screen-card" title="系统关键参数" subtitle="识别阈值与基础配置一览">
        <div class="panel-scroll">
          <el-descriptions :column="1" border>
            <el-descriptions-item
              v-for="item in settings"
              :key="item.config_key"
              :label="item.config_key"
            >
              {{ item.config_value }}
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </PageBlock>
    </section>

    <PageBlock class="screen-card" title="最近打卡记录" subtitle="最近识别结果与考勤记录">
      <div class="table-panel">
        <el-table :data="recentRecords" stripe>
          <el-table-column prop="employee_no" label="工号" min-width="120" />
          <el-table-column prop="employee_name" label="姓名" min-width="120" />
          <el-table-column prop="check_type" label="类型" min-width="120" />
          <el-table-column prop="result_type" label="结果" min-width="120" />
          <el-table-column prop="similarity_score" label="相似度" min-width="120">
            <template #default="{ row }">{{ row.similarity_score.toFixed(3) }}</template>
          </el-table-column>
          <el-table-column prop="check_time" label="时间" min-width="180" />
        </el-table>
      </div>
    </PageBlock>
  </div>
</template>

<style scoped>
.dashboard {
  grid-template-rows: auto minmax(0, 0.9fr) minmax(0, 1.1fr);
}

.dashboard__stats,
.dashboard__middle {
  min-height: 0;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  min-height: 0;
}

.overview-item {
  display: grid;
  gap: 6px;
  padding: 16px;
  border-radius: 18px;
  background: linear-gradient(135deg, rgba(14, 165, 233, 0.1), rgba(16, 185, 129, 0.08));
}

.overview-item strong {
  font-size: 28px;
}

.overview-item span {
  color: #5d748d;
}

@media (max-width: 1024px) {
  .dashboard {
    grid-template-rows: auto;
  }
}
</style>
