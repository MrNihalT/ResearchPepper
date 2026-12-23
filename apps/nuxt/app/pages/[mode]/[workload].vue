<script setup>
const route = useRoute()
const config = useRuntimeConfig()
const mode = String(route.params.mode)
const workload = String(route.params.workload)
if (!['csr', 'ssr', 'ssg', 'isr'].includes(mode) || !['content', 'catalogue', 'interactive'].includes(workload)) {
  throw createError({ statusCode: 404, statusMessage: 'Not found' })
}
const apiBase = import.meta.server ? config.apiBase : config.public.apiBase
const path = workload === 'content' ? '/api/article' : '/api/products?page=1'
const { data, error } = await useAsyncData(`fixture-${mode}-${workload}`, () => $fetch(`${apiBase}${path}`))
const page = ref(1)
const category = ref('')
const query = ref('')
const cart = ref({})
const actionError = ref('')
const cartCount = computed(() => Object.values(cart.value).reduce((total, count) => total + Number(count), 0))

async function loadProducts(nextPage, nextCategory) {
  try {
    const params = new URLSearchParams({ page: String(nextPage) })
    if (nextCategory) params.set('category', nextCategory)
    data.value = await $fetch(`${config.public.apiBase}/api/products?${params}`)
    page.value = nextPage
    category.value = nextCategory
    actionError.value = ''
  } catch (cause) { actionError.value = String(cause) }
}

async function search() {
  try {
    data.value = await $fetch(`${config.public.apiBase}/api/search?q=${encodeURIComponent(query.value)}`)
    actionError.value = ''
  } catch (cause) { actionError.value = String(cause) }
}

function add(id) { cart.value = { ...cart.value, [id]: (cart.value[id] || 0) + 1 } }
function subtract(id) { cart.value = { ...cart.value, [id]: Math.max(0, (cart.value[id] || 0) - 1) } }
</script>

<template>
  <main :data-mode="mode" :data-workload="workload">
    <h1>{{ workload === 'content' ? 'Article' : workload === 'catalogue' ? 'Catalogue' : 'Interactive shop' }}</h1>
    <nav aria-label="Workloads"><a v-for="item in ['content', 'catalogue', 'interactive']" :key="item" :href="`/${mode}/${item}`">{{ item }}</a></nav>
    <p v-if="error || actionError" role="alert">{{ actionError || error?.message }}</p>
    <p v-if="!data" aria-live="polite">Loading content…</p>
    <p v-if="data" class="muted" :data-version="data.data_version">Data version {{ data.data_version }}</p>
    <article v-if="data?.article" data-testid="meaningful-content"><h2>{{ data.article.title }}</h2><p v-for="(paragraph, index) in data.article.paragraphs" :key="index">{{ paragraph }}</p></article>
    <template v-if="data?.products">
      <div v-if="workload === 'catalogue'" class="controls"><label>Category <select :value="category" @change="loadProducts(1, $event.target.value)"><option value="">All</option><option value="lighting">Lighting</option><option value="furniture">Furniture</option><option value="decor">Decor</option></select></label><button :disabled="page <= 1" @click="loadProducts(page - 1, category)">Previous</button><span>Page {{ page }}</span><button :disabled="page * 12 >= data.total" @click="loadProducts(page + 1, category)">Next</button></div>
      <form v-if="workload === 'interactive'" class="controls" @submit.prevent="search"><label>Search <input v-model="query"></label><button type="submit">Search</button><output aria-live="polite">Cart items {{ cartCount }}</output></form>
      <div class="grid" data-testid="meaningful-content"><section v-for="product in data.products" :key="product.id" class="card"><h2>{{ product.name }}</h2><p>{{ product.description }}</p><p>{{ data.currency === 'GBP' ? '£' : '₹' }}{{ (product.price_cents / 100).toFixed(2) }}</p><div v-if="workload === 'interactive'" class="controls"><button :aria-label="`Remove ${product.name}`" @click="subtract(product.id)">−</button><span aria-live="polite">{{ cart[product.id] || 0 }}</span><button :aria-label="`Add ${product.name}`" @click="add(product.id)">+</button></div></section></div>
    </template>
  </main>
</template>
