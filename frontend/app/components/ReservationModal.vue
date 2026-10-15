<script setup lang="ts">
interface Livro {
  sku: string
  titulo: string
  preco_centavos: number
  disponivel: number
}

const props = defineProps<{
  livro: Livro | null
}>()

const emit = defineEmits<{
  (e: 'fechar'): void
  (e: 'reserva-sucesso'): void
}>()

const clienteId = ref('')
const quantidade = ref(1)
const carregando = ref(false)
const erro = ref('')
const respostaReserva = ref<any>(null)

async function submitReserva() {
  if (!clienteId.value.trim() || !props.livro) return

  carregando.value = true
  erro.value = ''

  try {
    const res = await $fetch('/api/reservas', {
      method: 'POST',
      body: {
        cliente_id: clienteId.value.trim(),
        itens: [
          {
            sku: props.livro.sku,
            quantidade: Number(quantidade.value)
          }
        ]
      }
    })
    respostaReserva.value = res
    emit('reserva-sucesso')
  } catch (err: any) {
    erro.value = err.data?.statusMessage || 'Erro ao efetuar reserva.'
  } finally {
    carregando.value = false
  }
}
</script>

<template>
  <div v-if="livro" class="fixed inset-0 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4 z-50 animate-fade-in">
    <div class="bg-white rounded-3xl p-6 sm:p-8 max-w-md w-full shadow-2xl border border-slate-100 relative">

      <!-- Modal Header -->
      <div class="flex justify-between items-start mb-6">
        <div>
          <span class="text-xs font-bold text-amber-600 uppercase tracking-widest">Nova Reserva</span>
          <h3 class="text-2xl font-black text-slate-800 mt-1">{{ livro.titulo }}</h3>
        </div>
        <button @click="emit('fechar')" class="text-slate-400 hover:text-slate-600 p-1 rounded-lg hover:bg-slate-100">
          ✕
        </button>
      </div>

      <form @submit.prevent="submitReserva" class="space-y-4">
        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase mb-1">ID do Cliente</label>
          <input
            v-model="clienteId"
            type="text"
            required
            placeholder="Ex: cliente_123"
            class="w-full border border-slate-200 rounded-xl p-3 text-slate-800 outline-none focus:border-amber-500 focus:ring-4 focus:ring-amber-500/10 transition"
          />
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase mb-1">Quantidade</label>
          <input
            v-model="quantidade"
            type="number"
            min="1"
            :max="livro.disponivel"
            required
            class="w-full border border-slate-200 rounded-xl p-3 text-slate-800 outline-none focus:border-amber-500 focus:ring-4 focus:ring-amber-500/10 transition"
          />
        </div>

        <!-- Total Calculado -->
        <div class="bg-slate-50 p-4 rounded-2xl border border-slate-100 flex justify-between items-center">
          <span class="text-sm font-medium text-slate-500">Valor Total</span>
          <span class="text-2xl font-black text-amber-600">
            R$ {{ ((livro.preco_centavos * quantidade) / 100).toFixed(2) }}
          </span>
        </div>

        <!-- Alerta de Erro -->
        <div v-if="erro" class="p-3 bg-rose-50 text-rose-700 rounded-xl text-sm border border-rose-200">
          {{ erro }}
        </div>

        <!-- Alerta de Sucesso -->
        <div v-if="respostaReserva" class="p-4 bg-emerald-50 text-emerald-900 rounded-2xl border border-emerald-200 text-sm space-y-1">
          <p class="font-bold text-emerald-800 text-base">Reserva realizada com sucesso! 🎉</p>
          <p class="text-xs"><strong>ID:</strong> {{ respostaReserva.id }}</p>
          <p class="text-xs"><strong>Expira em:</strong> {{ respostaReserva.expira_em }}</p>
        </div>

        <!-- Botoes -->
        <div class="flex gap-3 pt-4">
          <button
            type="button"
            @click="emit('fechar')"
            class="flex-1 py-3 border border-slate-200 text-slate-700 rounded-xl font-bold hover:bg-slate-50 transition"
          >
            {{ respostaReserva ? 'Fechar' : 'Cancelar' }}
          </button>

          <button
            v-if="!respostaReserva"
            type="submit"
            :disabled="carregando"
            class="flex-1 py-3 bg-amber-500 text-white rounded-xl font-bold hover:bg-amber-600 transition disabled:opacity-50"
          >
            {{ carregando ? 'A processar...' : 'Confirmar' }}
          </button>
        </div>
      </form>

    </div>
  </div>
</template>
