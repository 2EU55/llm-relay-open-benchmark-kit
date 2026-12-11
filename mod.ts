export interface RelaySummary {
  day: string;
  total: number;
  online: number;
  onlineRatePct: number;
  recentOffline: number;
  warningOffline: number;
  verifyUrl: string;
}

export interface RelayMatch {
  status: 'online' | 'recent_offline' | 'warning_offline';
  name: string;
  host: string;
  quotes: number;
  verifyUrl: string;
}

const ALIVE_ENDPOINT = 'https://jvlangai.com/assets/v2/data/alive.json';

export async function fetchRelaySummary(): Promise<RelaySummary> {
  const res = await fetch(ALIVE_ENDPOINT, { headers: { 'user-agent': 'jvlang-jsr/0.1.0' } });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = await res.json();
  const online = Array.isArray(data.s) ? data.s.length : 0;
  const recentOffline = Array.isArray(data.r) ? data.r.length : 0;
  const warningOffline = Array.isArray(data.w) ? data.w.length : 0;
  const total = online + recentOffline + warningOffline;
  return {
    day: String(data.day ?? '2026-12-11'),
    total,
    online,
    onlineRatePct: total ? Number(((online / total) * 100).toFixed(1)) : 0,
    recentOffline,
    warningOffline,
    verifyUrl: 'https://jvlangai.com/alive?utm_source=jsr&utm_campaign=g1030-20'
  };
}

export async function checkRelayHost(query: string): Promise<RelayMatch[]> {
  const res = await fetch(ALIVE_ENDPOINT, { headers: { 'user-agent': 'jvlang-jsr/0.1.0' } });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = await res.json();
  const q = query.trim().toLowerCase();
  const buckets: Array<[RelayMatch['status'], Array<Record<string, unknown>>]> = [
    ['online', data.s ?? []],
    ['recent_offline', data.r ?? []],
    ['warning_offline', data.w ?? []]
  ];
  const out: RelayMatch[] = [];
  for (const [status, rows] of buckets) {
    for (const row of rows) {
      const name = String(row.n ?? '');
      const host = String(row.h ?? '');
      if (name.toLowerCase().includes(q) || host.toLowerCase().includes(q)) {
        out.push({
          status,
          name,
          host,
          quotes: Number(row.q ?? 0),
          verifyUrl: `https://jvlangai.com${String(row.d ?? '/alive')}?utm_source=jsr&utm_campaign=g1030-20`
        });
      }
    }
  }
  return out.slice(0, 15);
}
