export default defineEventHandler(async () => {
  const apiBase = process.env.API_INTERNAL_URL || "http://backend:8000/v1";

  try {
    const data = await $fetch(`${apiBase}/livros`);
    return data;
  } catch (error: any) {
    throw createError({
      statusCode: error.response?.status || 500,
      statusMessage:
        error.response?._data?.erro?.mensagem ||
        "Erro ao buscar catálogo de livros",
    });
  }
});
