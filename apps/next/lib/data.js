export const workloads = ['content', 'catalogue', 'interactive'];
export const apiBase = process.env.API_BASE_URL ?? 'http://127.0.0.1:4300';

export function assertWorkload(value) {
  if (!workloads.includes(value)) throw new Error(`Unsupported workload: ${value}`);
}

export function apiPath(workload) {
  assertWorkload(workload);
  return workload === 'content' ? '/api/article' : '/api/products?page=1';
}

export async function loadWorkload(workload, mode) {
  const options = mode === 'ssr' ? { cache: 'no-store' } : mode === 'isr' ? { next: { revalidate: 5 } } : { cache: 'force-cache' };
  const response = await fetch(`${apiBase}${apiPath(workload)}`, options);
  if (!response.ok) throw new Error(`API ${response.status} for ${workload}`);
  return response.json();
}
