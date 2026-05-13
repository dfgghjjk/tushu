<script setup lang="ts">
import { ElMessage, ElMessageBox } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'

import client, { type Department } from '../api/client'
import PageBlock from '../components/PageBlock.vue'

const departments = ref<Department[]>([])
const dialogVisible = ref(false)
const editingId = ref<number | null>(null)
const loading = ref(false)

const form = reactive({
  name: '',
  leader: '',
  status: true,
})

function resetForm() {
  form.name = ''
  form.leader = ''
  form.status = true
  editingId.value = null
}

async function loadDepartments() {
  loading.value = true
  try {
    const { data } = await client.get<Department[]>('/departments')
    departments.value = data
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '加载部门列表失败。')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  resetForm()
  dialogVisible.value = true
}

function openEdit(item: Department) {
  editingId.value = item.id
  form.name = item.name
  form.leader = item.leader ?? ''
  form.status = item.status
  dialogVisible.value = true
}

async function submit() {
  try {
    if (editingId.value) {
      await client.put(`/departments/${editingId.value}`, form)
      ElMessage.success('部门更新成功。')
    } else {
      await client.post('/departments', form)
      ElMessage.success('部门创建成功。')
    }
    dialogVisible.value = false
    resetForm()
    await loadDepartments()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail ?? '提交失败。')
  }
}

async function removeDepartment(item: Department) {
  try {
    await ElMessageBox.confirm(`确定删除部门“${item.name}”吗？`, '提示', { type: 'warning' })
    await client.delete(`/departments/${item.id}`)
    ElMessage.success('部门已删除。')
    await loadDepartments()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail ?? '删除失败。')
    }
  }
}

onMounted(loadDepartments)
</script>

<template>
  <PageBlock title="部门管理" subtitle="维护办公室组织结构与负责人信息">
    <template #extra>
      <el-button type="primary" @click="openCreate">新增部门</el-button>
    </template>

    <el-table v-loading="loading" :data="departments" stripe>
      <el-table-column prop="name" label="部门名称" min-width="180" />
      <el-table-column prop="leader" label="负责人" min-width="160" />
      <el-table-column prop="status" label="状态" min-width="120">
        <template #default="{ row }">
          <el-tag :type="row.status ? 'success' : 'info'">{{ row.status ? '启用' : '停用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" min-width="180" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button link type="danger" @click="removeDepartment(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑部门' : '新增部门'" width="500px">
      <el-form label-position="top">
        <el-form-item label="部门名称">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="负责人">
          <el-input v-model="form.leader" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.status" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </PageBlock>
</template>
