<script setup lang="ts">
interface ItemReserva {
  sku: string
  quantidade: number
  preco_centavos: number
}

interface Reserva {
  id: string
  cliente_id: string
  status?: string
  criado_em: string
  expira_em: string
  itens: ItemReserva[]
}

const props = defineProps<{
  reserva: Reserva
  processandoId: string | null
}>()

const emit = defineEmits<{
  (e: 'confirmar', id: string): void
}>()

// Normaliza o status para letras minúsculas (trata "ativa", "ATIVA", "pendente", etc.)
const statusNormalizado = computed(() => {
  return (props.reserva.status || 'ativa').toLowerCase()
})

function formatarData(dataUtc: string) {
  if (!dataUtc) return '-'
  return new Date(dataUtc).toLocaleString('pt-BR', {
    day: '2-digit',
    month: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>

<template>
  <div class="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm hover:shadow-md transition flex flex-col lg:flex-row lg:items-center justify-between gap-6">
    <!-- Dados Principais -->
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2">
        <span class="font-mono text-xs font-extrabold bg-slate-100 text-slate-800 border px-2.5 py-1 rounded-md">
          ID: {{ reserva.id }}
        </span>
        <StatusBadge :status="reserva.status" />
      </div>

      <p class="text-slate-800 font-bold text-lg">
        Cliente: <span class="text-amber-600">{{ reserva.cliente_id }}</span>
      </p>

      <div class="text-xs text-slate-500 space-x-4">
        <span>Criado: <strong>{{ formatarData(reserva.criado_em) }}</strong></span>
        <span>Expira: <strong>{{ formatarData(reserva.expira_em) }}</strong></span>
      </div>
    </div>

    <!-- Itens Reservados -->
    <div class="bg-slate-50 p-4 rounded-xl border border-slate-200/80 min-w-[280px]">
      <span class="text-xs font-bold text-slate-400 uppercase tracking-wider block mb-2">Itens Reservados</span>
      <ul class="space-y-2 text-sm text-slate-700">
        <li v-for="(it, idx) in reserva.itens" :key="idx" class="flex justify-between items-center gap-4">
          <span>SKU: <strong class="font-mono text-slate-900">{{ it.sku }}</strong> (Qtd: {{ it.quantidade }})</span>
          <span class="font-bold text-amber-600">
            R$ {{ ((it.preco_centavos * it.quantidade) / 100).toFixed(2) }}
          </span>
        </li>
      </ul>
    </div>

    <!-- Ações de Confirmação -->
    <div class="flex items-center lg:justify-end">
      <!-- O BOTÃO ESTÁ AQUI: Libera se o status for 'ativa' ou 'pendente' -->
      <button
        v-if="statusNormalizado === 'ativa' || statusNormalizado === 'pendente'"
        @click="emit('confirmar', reserva.id)"
        :disabled="processandoId === reserva.id"
        class="w-full lg:w-auto bg-emerald-600 hover:bg-emerald-700 active:bg-emerald-800 text-white font-bold py-2.5 px-5 rounded-xl transition shadow-sm disabled:opacity-50 text-sm flex items-center justify-center gap-2 cursor-pointer"
      >
        ✓ Confirmar Reserva
      </button>

      <!-- Badges Informativas caso a reserva já não seja mais ativa -->
      <span
        v-else-if="statusNormalizado === 'confirmada'"
        class="text-xs font-bold text-emerald-600 bg-emerald-50 border border-emerald-200 px-4 py-2 rounded-xl"
      >
        ✓ Confirmada
      </span>

      <span
        v-else-if="statusNormalizado === 'expirada'"
        class="text-xs font-bold text-rose-600 bg-rose-50 border border-rose-200 px-4 py-2 rounded-xl"
      >
        ✕ Expirada
      </span>

      <span
        v-else-if="statusNormalizado === 'cancelada'"
        class="text-xs font-bold text-slate-500 bg-slate-100 border border-slate-200 px-4 py-2 rounded-xl"
      >
        ✕ Cancelada
      </span>
    </div>
  </div>
</template>
