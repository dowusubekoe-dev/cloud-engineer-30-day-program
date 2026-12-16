// Day 14 smoke test: prove the script and endpoints work before any load.
// Run: k6 run loadtest/smoke.js
import http from "k6/http";
import { check, sleep } from "k6";

export const options = { vus: 1, iterations: 10 };

const BASE = __ENV.BASE_URL || "https://ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io";

export default function () {
  const h = http.get(BASE + "/health");
  check(h, { "GET /health 200": (r) => r.status === 200 });

  const list = http.get(BASE + "/api/v1/leads");
  check(list, { "GET /api/v1/leads 200": (r) => r.status === 200 });

  const payload = JSON.stringify({
    name: "Load Test",
    email: "loadtest+" + __VU + "-" + __ITER + "@example.com",
    source: "k6-loadtest",
  });
  const created = http.post(BASE + "/api/v1/leads", payload, {
    headers: { "Content-Type": "application/json" },
  });
  check(created, { "POST /api/v1/leads 2xx": (r) => r.status >= 200 && r.status < 300 });
  sleep(0.5);
}
