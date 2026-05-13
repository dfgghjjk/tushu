<script setup lang="ts">
import { ElMessage, ElMessageBox } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'

import client, { type Department, type Employee } from '../api/client'
import PageBlock from '../components/PageBlock.vue'

const employees = ref<Employee[]>([])
const departments = ref<Department[]>([])
const dialogVisible = ref(false)
const editingId = ref<number | null>(null)
const loading = ref(false)

const form = reactive({
  employee_no: '',
  name: '',
  gender: '男',
  phone: '',
  department_id: null as number | null,
  position: '',
  hire_date: '',
  status: true,
})

function resetForm() {
  form.employee_no = ''
  form.name = ''
  form.gender = '男'
  form.phone = ''
  form.department_id = null
  form.position = ''
  form.hire_date = ''
  form.status = true
  editingId.value = null
}

async function loadData() {
  loading.value = true
  try {
    const [employeeRes, departmentRes] = await Promise.all([
      client.get<Employee[]>('/employees'),
      client.get<Department[]>('/departments'),
    ])
    employees.value = employeeRes.data
    departments.value = departmentRes.data
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '加载员工数据失败。')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  resetForm()
  dialogVisible.value = true
}

function openEdit(item: Employee) {
  editingId.value = item.id
  form.employee_no = item.employee_no
  form.name = item.name
  form.gender = item.gender ?? '男'
  form.phone = item.phone ?? ''
  form.department_id = item.department_id
  form.position = item.position ?? ''
  form.hire_date = item.hire_date ?? ''
  form.status = item.status
  dialogVisible.value = true
}

async function submit() {
  const payload = {
    ...form,
    hire_date: form.hire_date || null,
  }

  try {
    if (editingId.value) {
      await client.put(`/employees/${editingId.value}`, payload)
      ElMessage.success('员工信息已更新。')
    } else {
      await client.post('/employees', payload)
      ElMessage.success('员工已创建。')
    }
    dialogVisible.value = false
    resetForm()
    await loadData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '保存员工失败。')
  }
}

async function removeEmployee(item: Employee) {
  try {
    await ElMessageBox.confirm(`确定删除员工“${item.name}”吗？`, '提示', { type: 'warning' })
    await client.delete(`/employees/${item.id}`)
    ElMessage.success('员工已删除。')
    await loadData()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail ?? '删除员工失败。')
    }
  }
}

onMounted(loadData)
</script>

<template>
  <PageBlock title="员工管理" subtitle="维护员工档案、所属部门和人脸注册状态">
    <template #extra>
      <el-button type="primary" @click="openCreate">新增员工</el-button>
    </template>

    <el-table v-loading="loading" :data="employees" stripe>
      <el-table-column prop="employee_no" label="工号" min-width="130" />
      <el-table-column prop="name" label="姓名" min-width="120" />
      <el-table-column prop="department_name" label="部门" min-width="160" />
      <el-table-column prop="position" label="岗位" min-width="140" />
      <el-table-column prop="phone" label="电话" min-width="150" />
      <el-table-column prop="has_face_profile" label="人脸模板" min-width="120">
        <template #default="{ row }">
          <el-tag :type="row.has_face_profile ? 'success' : 'warning'">
            {{ row.has_face_profile ? '已注册' : '未注册' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" min-width="120">
        <template #default="{ row }">
          <el-tag :type="row.status ? 'success' : 'info'">{{ row.status ? '在职' : '停用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button link type="danger" @click="removeEmployee(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑员工' : '新增员工'" width="620px">
      <el-form label-position="top" class="employee-form">
        <div class="grid-two">
          <el-form-item label="工号">
            <el-input v-model="form.employee_no" />
          </el-form-item>
          <el-form-item label="姓名">
            <el-input v-model="form.name" />
          </el-form-item>
          <el-form-item label="性别">
            <el-select v-model="form.gender">
              <el-option label="男" value="男" />
              <el-option label="女" value="女" />
            </el-select>
          </el-form-item>
          <el-form-item label="电话">
            <el-input v-model="form.phone" />
          </el-form-item>
          <el-form-item label="部门">
            <el-select v-model="form.department_id" clearable>
              <el-option v-for="item in departments" :key="item.id" :label="item.name" :value="item.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="岗位">
            <el-input v-model="form.position" />
          </el-form-item>
          <el-form-item label="入职日期">
            <el-input v-model="form.hire_date" placeholder="YYYY-MM-DD" />
          </el-form-item>
          <el-form-item label="在职状态">
            <el-switch v-model="form.status" />
          </el-form-item>
        </div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </PageBlock>
</template>
