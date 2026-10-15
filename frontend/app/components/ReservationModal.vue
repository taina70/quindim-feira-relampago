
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
const processando = ref(false)
const erro = ref('')

watch(() => props.livro, () => {
  quantidade.value = 1
  erro.value = ''
})

async function criarReserva() {
  if (!props.livro) return

  if (!clienteId.value.trim()) {
    erro.value = 'Informe o identificador do cliente.'
    return
  }

  processando.value = true
  erro.value = ''

  try {
    await $fetch('/api/reservas', {
      method: 'POST',
      body: {
        cliente_id: clienteId.value.trim(),
        itens: [
          {
            sku: props.livro.sku,
            quantidade: quantidade.value
          }
        ]
      }
    })

    emit('reserva-sucesso')
    setTimeout(() => {
      emit('fechar')
    }, 2000)
  } catch (e: any) {
    erro.value =
      e.data?.statusMessage ||
      e.data?.erro?.mensagem ||
      e.statusMessage ||
      'Não foi possível criar a reserva.'
  } finally {
    processando.value = false
  }
}
</script>

<template>
  <div
    v-if="livro"
    class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
    @click.self="!processando && emit('fechar')"
  >
    <form
      class="w-full max-w-md space-y-5 rounded-2xl bg-white p-6 shadow-xl"
      @submit.prevent="criarReserva"
    >
      <div class="flex items-start justify-between gap-4">
        <div>
          <p class="text-xs font-bold uppercase tracking-wider text-amber-600">
            Nova reserva
          </p>
          <h2 class="mt-1 text-xl font-bold text-slate-900">
            {{ livro.titulo }}
          </h2>
          <p class="mt-1 text-sm text-slate-500">
            SKU: {{ livro.sku }}
          </p>
        </div>

        <button
          type="button"
          class="rounded-lg px-3 py-1 text-xl text-slate-500 hover:bg-slate-100"
          aria-label="Fechar modal"
          @click="emit('fechar')"
        >
          ×
        </button>
      </div>

      <div>
        <label for="cliente-id" class="mb-1 block text-sm font-semibold text-slate-700">
          Identificador do cliente
        </label>
        <input
          id="cliente-id"
          v-model="clienteId"
          required
          maxlength="100"
          class="w-full rounded-xl border border-slate-300 px-4 py-3 outline-none focus:border-amber-500"
          placeholder="Ex.: cliente-001"
        />
      </div>

      <div>
        <label for="quantidade" class="mb-1 block text-sm font-semibold text-slate-700">
          Quantidade (máximo 3 por SKU)
        </label>
        <select
          id="quantidade"
          v-model.number="quantidade"
          class="w-full rounded-xl border border-slate-300 px-4 py-3"
        >
          <option
            v-for="n in Math.min(3, livro.disponivel)"
            :key="n"
            :value="n"
          >
            {{ n }} {{ n === 1 ? 'unidade' : 'unidades' }}
          </option>
        </select>
      </div>

      <div class="rounded-xl bg-slate-50 p-4">
        <div class="flex justify-between gap-4 text-sm text-slate-600">
          <span>Preço unitário</span>
          <span>R$ {{ (livro.preco_centavos / 100).toFixed(2) }}</span>
        </div>
        <div class="mt-2 flex justify-between gap-4 font-bold text-slate-900">
          <span>Total estimado</span>
          <span>
            R$ {{ ((livro.preco_centavos * quantidade) / 100).toFixed(2) }}
          </span>
        </div>
        <p class="mt-2 text-xs text-slate-500">
          Disponíveis: {{ livro.disponivel }}
        </p>
      </div>

      <p v-if="erro" class="rounded-lg bg-rose-50 p-3 text-sm text-rose-700">
        {{ erro }}
      </p>

      <div class="flex gap-3">
        <button
          type="button"
          class="flex-1 rounded-xl border border-slate-300 px-4 py-3 font-semibold text-slate-700"
          :disabled="processando"
          @click="emit('fechar')"
        >
          Cancelar
        </button>

        <button
          type="submit"
          class="flex-1 rounded-xl bg-amber-500 px-4 py-3 font-bold text-white hover:bg-amber-600 disabled:cursor-not-allowed disabled:opacity-50"
          :disabled="processando || livro.disponivel < 1"
        >
          {{ processando ? 'Reservando...' : 'Criar reserva' }}
        </button>
      </div>
    </form>
  </div>
</template>
