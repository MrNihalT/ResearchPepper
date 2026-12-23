import { createServer } from 'node:http';

const upstream = process.env.API_UPSTREAM ?? 'http://127.0.0.1:4300';
const delayMs = Number(process.env.BACKEND_DELAY_MS ?? 0);
const port = Number(process.env.PORT ?? 4600);
if (!Number.isInteger(delayMs) || delayMs < 0 || delayMs > 2000) throw new Error('BACKEND_DELAY_MS must be 0..2000');
if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('Invalid PORT');

createServer(async (request, response) => {
  try {
    await new Promise(resolve => setTimeout(resolve, delayMs));
    const target = new URL(request.url, upstream);
    const upstreamResponse = await fetch(target, { method: request.method, cache: 'no-store' });
    const headers = Object.fromEntries(upstreamResponse.headers);
    headers['x-backend-proxy-delay-ms'] = String(delayMs);
    response.writeHead(upstreamResponse.status, headers);
    response.end(Buffer.from(await upstreamResponse.arrayBuffer()));
  } catch (error) {
    response.writeHead(502, { 'Content-Type': 'application/json' });
    response.end(JSON.stringify({ error: 'upstream unavailable' }));
    process.stderr.write(`${new Date().toISOString()} ${request.url} ${error}\n`);
  }
}).listen(port, '127.0.0.1', () => {
  process.stdout.write(`Backend-delay proxy on 127.0.0.1:${port}, upstream ${upstream}, delay ${delayMs} ms\n`);
});
