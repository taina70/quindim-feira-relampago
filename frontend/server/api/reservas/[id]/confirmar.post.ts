export default defineEventHandler(async (event) => {
  const apiBase = process.env.API_INTERNAL_URL || "http://backend:8000/v1";
  const id = getRouterParam(event, "id");

  try {
    const data = await $fetch(`${apiBase}/reservas/${id}/confirmar`, {
      method: "POST",
    });
    return data;
  } catch (error: any) {
    throw createError({
      statusCode: error.response?.status || 500,
      statusMessage:
        error.response?._data?.erro?.mensagem || "Erro ao confirmar reserva",
    });
  }
});
