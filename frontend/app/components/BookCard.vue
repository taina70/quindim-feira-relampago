<script setup lang="ts">
interface Livro {
  sku: string
  titulo: string
  preco_centavos: number
  disponivel: number
  estoque: number
}

defineProps<{
  livro: Livro
}>()

const emit = defineEmits<{
  (e: 'reservar', livro: Livro): void
}>()
</script>

<template>
  <div class="group bg-white rounded-2xl border border-slate-200/80 p-6 shadow-sm hover:shadow-xl hover:-translate-y-1 transition-all duration-300 flex flex-col justify-between">
    <div>
      <!-- Badges -->
      <div class="flex justify-between items-center mb-4">
        <span class="text-xs font-mono font-bold bg-amber-50 text-amber-900 border border-amber-200 px-2.5 py-1 rounded-md">
          {{ livro.sku }}
        </span>
        <span
          :class="livro.disponivel > 0 ? 'bg-emerald-50 text-emerald-700 border-emerald-200' : 'bg-rose-50 text-rose-700 border-rose-200'"
          class="text-xs font-semibold px-2.5 py-1 rounded-full border flex items-center gap-1.5"
        >
          <span :class="livro.disponivel > 0 ? 'bg-emerald-500' : 'bg-rose-500'" class="w-1.5 h-1.5 rounded-full"></span>
          {{ livro.disponivel > 0 ? `${livro.disponivel} em estoque` : 'Esgotado' }}
        </span>
      </div>

      <!-- Título -->
      <h3 class="text-xl font-bold text-slate-800 group-hover:text-amber-600 transition-colors line-clamp-2 min-h-[3.5rem]">
        {{ livro.titulo }}
      </h3>

      <!-- Preço -->
      <div class="my-5">
        <span class="text-xs text-slate-400 font-medium block uppercase tracking-wider">Valor</span>
        <span class="text-3xl font-black text-slate-900">
          R$ {{ (livro.preco_centavos / 100).toFixed(2) }}
        </span>
      </div>
    </div>

    <!-- Botão de Ação -->
    <button
      @click="emit('reservar', livro)"
      :disabled="livro.disponivel <= 0"
      class="w-full bg-amber-500 hover:bg-amber-600 active:bg-amber-700 text-white font-bold py-3 px-4 rounded-xl shadow-sm hover:shadow-md transition-all disabled:bg-slate-200 disabled:text-slate-400 disabled:shadow-none disabled:cursor-not-allowed flex items-center justify-center gap-2"
    >
      <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
      </svg>
      {{ livro.disponivel > 0 ? 'Reservar Livro' : 'Esgotado' }}
    </button>
  </div>
</template>
