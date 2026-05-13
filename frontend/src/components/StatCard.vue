<script setup lang="ts">
defineProps<{
  label: string
  value: string | number
  description: string
  accent?: string
}>()
</script>

<template>
  <article class="stat-card page-card" :style="{ '--accent': accent ?? '#0ea5e9' }">
    <div class="stat-card__label">{{ label }}</div>
    <div class="stat-card__value">{{ value }}</div>
    <div class="stat-card__description">{{ description }}</div>
  </article>
</template>

<style scoped>
.stat-card {
  padding: 18px;
  border-top: 4px solid var(--accent);
}

.stat-card__label {
  color: #5f748f;
  font-size: 13px;
}

.stat-card__value {
  margin-top: 10px;
  font-size: 30px;
  font-weight: 800;
  color: #14283d;
}

.stat-card__description {
  margin-top: 8px;
  color: #6a7f97;
  font-size: 12px;
}
</style>
