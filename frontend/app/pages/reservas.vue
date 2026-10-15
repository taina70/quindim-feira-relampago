<script setup lang="ts">
const { data, pending, error, refresh } = await useFetch('/api/reservas')

const reservas = computed(() => {
  if (!data.value) return []
  return Array.isArray(data.value) ? data.value : (data.value as any).reservas || []
})

const reservaParaConfirmar = ref<any>(null)
const carregandoModal = ref(false)

function abrirModalConfirmacao(reserva: any) {
  reservaParaConfirmar.value = reserva
}

function fecharModal() {
  reservaParaConfirmar.value = null
}

async function processarConfirmacao(id: string) {
  carregandoModal.value = true
  try {
    await $fetch(`/api/reservas/${id}/confirmar`, { method: 'POST' })
    alert('Reserva confirmada com sucesso!')
    fecharModal()
    await refresh()
  } catch (err: any) {
    alert(err.data?.statusMessage || 'Erro ao confirmar reserva')
  } finally {
    carregandoModal.value = false
  }
}
</script>

<template>
  <div class="min-h-screen bg-slate-50/50 p-6 md:p-12 font-sans">
    <div class="max-w-6xl mx-auto">

      <!-- Header -->
      <header class="mb-8 flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <span class="text-xs font-bold text-amber-600 uppercase tracking-widest">Painel de Gestão</span>
          <h1 class="text-3xl font-black text-slate-900 mt-1">Reservas Efetuadas 📋</h1>
        </div>

        <div class="flex items-center gap-3">
          <NuxtLink
            to="/"
            class="bg-white border border-slate-200 text-slate-700 font-bold px-4 py-2.5 rounded-xl hover:border-amber-500 hover:text-amber-600 transition shadow-sm text-sm"
          >
            ← Voltar ao Catálogo
          </NuxtLink>
          <button
            @click="() => refresh()"
            class="bg-amber-500 hover:bg-amber-600 text-white font-bold px-4 py-2.5 rounded-xl transition shadow-sm text-sm flex items-center gap-2"
          >
            🔄 Atualizar
          </button>
        </div>
      </header>

      <!-- Estados da Tela -->
      <div v-if="pending" class="space-y-4 animate-pulse">
        <div v-for="i in 3" :key="i" class="h-28 bg-slate-200/60 rounded-2xl"></div>
      </div>

      <div v-else-if="error" class="p-6 bg-rose-50 border border-rose-200 text-rose-800 rounded-2xl">
        Erro ao carregar a lista de reservas. Verifique se o backend está respondendo.
      </div>

      <div v-else-if="reservas.length === 0" class="text-center py-16 bg-white border border-slate-200 rounded-2xl text-slate-500">
        Nenhuma reserva encontrada no momento.
      </div>

      <!-- Lista de Cards -->
      <div v-else class="space-y-4">
        <ReservationCard
          v-for="item in reservas"
          :key="item.id"
          :reserva="item"
          :processando-id="null"
          @confirmar="() => abrirModalConfirmacao(item)"
        />
      </div>

      <!-- Modal de Confirmação -->
      <ConfirmModal
        :reserva="reservaParaConfirmar"
        :carregando="carregandoModal"
        @fechar="fecharModal"
        @confirmar="processarConfirmacao"
      />

    </div>
  </div>
</template>
