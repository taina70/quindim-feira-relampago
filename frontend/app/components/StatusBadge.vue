<script setup lang="ts">
const props = defineProps<{
  status?: string
}>()

const statusNormalizado = computed(() => props.status || 'pendente')
</script>

<template>
  <span
    :class="{
      'bg-amber-50 text-amber-800 border-amber-200': statusNormalizado === 'pendente',
      'bg-emerald-50 text-emerald-800 border-emerald-200': statusNormalizado === 'confirmada',
      'bg-rose-50 text-rose-800 border-rose-200': statusNormalizado === 'expirada' || statusNormalizado === 'cancelada'
    }"
    class="text-xs font-bold px-3 py-1 rounded-full border uppercase tracking-wider"
  >
    {{ statusNormalizado }}
  </span>
</template>
