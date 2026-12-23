import http from 'k6/http';
import { check, sleep } from 'k6';

const vus = Number(__ENV.VUS || 1);
const duration = Number(__ENV.DURATION_SECONDS || 35);
export const options = {
  vus,
  duration: `${duration}s`,
  gracefulStop: '0s',
  discardResponseBodies: true,
  summaryTrendStats: ['avg', 'med', 'p(95)', 'p(99)', 'min', 'max', 'count'],
  thresholds: { http_req_failed: ['rate<0.05'] }
};

export default function () {
  const i = (__ITER + __VU * 17) % 10;
  const workload = i < 4 ? 'content' : i < 8 ? 'catalogue' : 'interactive';
  const url = `${__ENV.BASE_URL}/${__ENV.MODE}/${workload}`;
  const response = http.get(url, { tags: { workload, mode: __ENV.MODE, framework: __ENV.FRAMEWORK } });
  check(response, { 'document status 200': r => r.status === 200 });
  sleep(0.2);
}
