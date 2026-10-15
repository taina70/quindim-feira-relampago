<script setup lang="ts">
const {
  data,
  pending,
  error,
  refresh
} = await useFetch('/api/livros', {
  dedupe: 'defer'
})
const livros = computed(() => (data.value as any)?.livros || [])
const livroSelecionado = ref<any>(null)

function abrirReserva(livro: any) {
  livroSelecionado.value = livro
}

function fecharModal() {
  livroSelecionado.value = null
}

function aoReservarSucesso() {
  refresh()
}
</script>

<template>
  <div class="min-h-screen bg-slate-50/50 p-6 md:p-12 font-sans">
    <div class="max-w-6xl mx-auto">

      <header class="mb-12 flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-6">
        <div>
          <span class="text-xs font-bold text-amber-600 uppercase tracking-widest">Feira Relâmpago</span>
          <h1 class="text-4xl font-black text-slate-900 mt-1">Clube Quindim 📚</h1>
        </div>
        <NuxtLink
          to="/reservas"
          class="inline-flex items-center gap-2 bg-white border border-slate-200 text-slate-700 font-bold px-5 py-2.5 rounded-xl hover:border-amber-500 hover:text-amber-600 transition shadow-sm"
        >
          Ver Todas as Reservas →
        </NuxtLink>
      </header>

<div v-if="pending && !data" class="grid grid-cols-1 md:grid-cols-3 gap-6 animate-pulse">        <div v-for="i in 3" :key="i" class="h-64 bg-slate-200/60 rounded-2xl"></div>
      </div>

      <div v-else-if="error" class="p-6 bg-rose-50 border border-rose-200 text-rose-800 rounded-2xl text-center">
        Ocorreu um erro ao carregar os livros do catálogo.
      </div>

      <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
        <BookCard
          v-for="livro in livros"
          :key="livro.sku"
          :livro="livro"
          @reservar="abrirReserva"
        />
      </div>

      <ReservationModal
        :livro="livroSelecionado"
        @fechar="fecharModal"
        @reserva-sucesso="aoReservarSucesso"
      />

    </div>
  </div>
</template>
