// Day 14 load test (Run 1 baseline): README traffic mix, k6 edition.
// Mix mirrors the programme locustfile: ~3 GET : 1 POST on /api/v1/leads,
// think time 0.5-2s. Ramps: 10 -> 50 -> 100 VUs with 2-minute holds.
// Run: k6 run --out json=loadtest/run1.json loadtest/load-test.js
import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  stages: [
    { duration: "1m", target: 10 },
    { duration: "2m", target: 10 },
    { duration: "1m", target: 50 },
    { duration: "2m", target: 50 },
    { duration: "1m", target: 100 },
    { duration: "2m", target: 100 },
    { duration: "1m", target: 0 },
  ],
  thresholds: {
    // Record-only guardrails for Run 1: they mark the run, they are not targets yet.
    http_req_failed: ["rate<0.05"],
    http_req_duration: ["p(95)<1500"],
  },
};

const BASE = __ENV.BASE_URL || "https://ca-smartlead.gentlesky-1de2e824.eastus2.azurecontainerapps.io";

export default function () {
  if (Math.random() < 0.75) {
    const res = http.get(BASE + "/api/v1/leads");
    check(res, { "GET leads 200": (r) => r.status === 200 });
  } else {
    const payload = JSON.stringify({
      name: "Load Test",
      email: "loadtest+" + __VU + "-" + __ITER + "@example.com",
      source: "k6-loadtest",
    });
    const res = http.post(BASE + "/api/v1/leads", payload, {
      headers: { "Content-Type": "application/json" },
    });
    check(res, { "POST leads 2xx": (r) => r.status >= 200 && r.status < 300 });
  }
  sleep(0.5 + Math.random() * 1.5);
}
