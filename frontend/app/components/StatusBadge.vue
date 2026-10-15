<script setup lang="ts">
const props = defineProps<{
  status?: string
}>()

const statusNormalizado = computed(() => (props.status || 'ativa').toLowerCase())
</script>

<template>
  <span
    :class="{
      'bg-emerald-50 text-emerald-800 border-emerald-200': statusNormalizado === 'ativa' || statusNormalizado === 'pendente',
      'bg-blue-50 text-blue-800 border-blue-200': statusNormalizado === 'confirmada',
      'bg-rose-50 text-rose-800 border-rose-200': statusNormalizado === 'expirada' || statusNormalizado === 'cancelada'
    }"
    class="text-xs font-bold px-3 py-1 rounded-full border uppercase tracking-wider"
  >
    {{ statusNormalizado }}
  </span>
</template>
