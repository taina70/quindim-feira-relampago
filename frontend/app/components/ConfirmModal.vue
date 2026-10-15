<script setup lang="ts">
interface ItemReserva {
  sku: string
  quantidade: number
  preco_centavos: number
}

interface Reserva {
  id: string
  cliente_id: string
  itens: ItemReserva[]
}

const props = defineProps<{
  reserva: Reserva | null
  carregando: boolean
}>()

const emit = defineEmits<{
  (e: 'fechar'): void
  (e: 'confirmar', id: string): void
}>()

const totalReserva = computed(() => {
  if (!props.reserva?.itens) return 0
  return props.reserva.itens.reduce((acc, item) => acc + (item.preco_centavos * item.quantidade), 0) / 100
})
</script>

<template>
  <div v-if="reserva" class="fixed inset-0 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4 z-50">
    <div class="bg-white rounded-3xl p-6 sm:p-8 max-w-md w-full shadow-2xl border border-slate-100 relative">

      <div class="flex justify-between items-start mb-6">
        <div>
          <span class="text-xs font-bold text-emerald-600 uppercase tracking-widest">Ação Requerida</span>
          <h3 class="text-2xl font-black text-slate-800 mt-1">Confirmar Reserva?</h3>
        </div>
        <button @click="emit('fechar')" class="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100">
          ✕
        </button>
      </div>

      <div class="space-y-4 mb-6">
        <div class="bg-slate-50 p-4 rounded-2xl border border-slate-100 text-sm space-y-2">
          <p><strong>ID:</strong> <span class="font-mono text-slate-700">{{ reserva.id }}</span></p>
          <p><strong>Cliente:</strong> <span class="text-amber-600 font-bold">{{ reserva.cliente_id }}</span></p>
          <p><strong>Itens:</strong> {{ reserva.itens.length }} item(ns)</p>
        </div>

        <div class="flex justify-between items-center px-2">
          <span class="text-sm font-medium text-slate-500">Valor Total:</span>
          <span class="text-2xl font-black text-emerald-600">
            R$ {{ totalReserva.toFixed(2) }}
          </span>
        </div>
      </div>

      <div class="flex gap-3">
        <button
          type="button"
          @click="emit('fechar')"
          :disabled="carregando"
          class="flex-1 py-3 border border-slate-200 text-slate-700 rounded-xl font-bold hover:bg-slate-50 transition"
        >
          Cancelar
        </button>

        <button
          type="button"
          @click="emit('confirmar', reserva.id)"
          :disabled="carregando"
          class="flex-1 py-3 bg-emerald-600 text-white rounded-xl font-bold hover:bg-emerald-700 transition disabled:opacity-50 flex items-center justify-center gap-2"
        >
          {{ carregando ? 'A processar...' : 'Sim, Confirmar' }}
        </button>
      </div>

    </div>
  </div>
</template>
