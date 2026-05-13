<script setup lang="ts">
defineProps<{
  title: string
  subtitle?: string
}>()
</script>

<template>
  <section class="page-card page-block">
    <header class="page-block__header">
      <div>
        <h2 class="section-title">{{ title }}</h2>
        <p v-if="subtitle" class="section-subtitle">{{ subtitle }}</p>
      </div>
      <slot name="extra" />
    </header>
    <div class="page-block__body">
      <slot />
    </div>
  </section>
</template>

<style scoped>
.page-block {
  display: flex;
  flex-direction: column;
  min-height: 0;
  padding: 18px 18px 16px;
}

.page-block__header {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  flex-shrink: 0;
}

.page-block__body {
  flex: 1;
  display: grid;
  gap: 16px;
  min-height: 0;
}
</style>
