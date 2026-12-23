'use client';

import { useEffect, useState } from 'react';

const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://127.0.0.1:4300';

export default function Workload({ mode, workload, initialData = null }) {
  const [data, setData] = useState(initialData);
  const [page, setPage] = useState(1);
  const [category, setCategory] = useState('');
  const [query, setQuery] = useState('');
  const [cart, setCart] = useState({});
  const [error, setError] = useState('');

  useEffect(() => {
    if (initialData) return;
    const path = workload === 'content' ? '/api/article' : '/api/products?page=1';
    fetch(`${apiBase}${path}`).then(response => {
      if (!response.ok) throw new Error(`API ${response.status}`);
      return response.json();
    }).then(setData).catch(error => setError(error.message));
  }, [initialData, workload]);

  async function loadProducts(nextPage, nextCategory) {
    const params = new URLSearchParams({ page: String(nextPage) });
    if (nextCategory) params.set('category', nextCategory);
    const response = await fetch(`${apiBase}/api/products?${params}`);
    if (!response.ok) throw new Error(`API ${response.status}`);
    setData(await response.json());
    setPage(nextPage);
    setCategory(nextCategory);
  }

  async function search(event) {
    event.preventDefault();
    const response = await fetch(`${apiBase}/api/search?q=${encodeURIComponent(query)}`);
    if (!response.ok) throw new Error(`API ${response.status}`);
    setData(await response.json());
  }

  function add(id) { setCart(current => ({ ...current, [id]: (current[id] ?? 0) + 1 })); }
  function subtract(id) { setCart(current => ({ ...current, [id]: Math.max(0, (current[id] ?? 0) - 1) })); }

  return <main data-mode={mode} data-workload={workload}>
    <h1>{workload === 'content' ? 'Article' : workload === 'catalogue' ? 'Catalogue' : 'Interactive shop'}</h1>
    <nav aria-label="Workloads">{['content', 'catalogue', 'interactive'].map(item => <a key={item} href={`/${mode}/${item}`}>{item}</a>)}</nav>
    {error && <p role="alert">{error}</p>}
    {!data && <p aria-live="polite">Loading content…</p>}
    {data && <p className="muted" data-version={data.data_version}>Data version {data.data_version}</p>}
    {data?.article && <article data-testid="meaningful-content"><h2>{data.article.title}</h2>{data.article.paragraphs.map((paragraph, index) => <p key={index}>{paragraph}</p>)}</article>}
    {data?.products && <>
      {workload === 'catalogue' && <div className="controls"><label>Category <select value={category} onChange={event => loadProducts(1, event.target.value).catch(error => setError(error.message))}><option value="">All</option><option value="lighting">Lighting</option><option value="furniture">Furniture</option><option value="decor">Decor</option></select></label><button disabled={page <= 1} onClick={() => loadProducts(page - 1, category).catch(error => setError(error.message))}>Previous</button><span>Page {page}</span><button disabled={page * 12 >= data.total} onClick={() => loadProducts(page + 1, category).catch(error => setError(error.message))}>Next</button></div>}
      {workload === 'interactive' && <form className="controls" onSubmit={search}><label>Search <input value={query} onChange={event => setQuery(event.target.value)} /></label><button type="submit">Search</button><output aria-live="polite">Cart items {Object.values(cart).reduce((a, b) => a + b, 0)}</output></form>}
      <div className="grid" data-testid="meaningful-content">{data.products.map(product => <section className="card" key={product.id}><h2>{product.name}</h2><p>{product.description}</p><p>{data.currency === 'GBP' ? '£' : '₹'}{(product.price_cents / 100).toFixed(2)}</p>{workload === 'interactive' && <div className="controls"><button onClick={() => subtract(product.id)} aria-label={`Remove ${product.name}`}>−</button><span aria-live="polite">{cart[product.id] ?? 0}</span><button onClick={() => add(product.id)} aria-label={`Add ${product.name}`}>+</button></div>}</section>)}</div>
    </>}
  </main>;
}
