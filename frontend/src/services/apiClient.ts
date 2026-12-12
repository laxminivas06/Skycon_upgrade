/**
 * SKYCON — Resilient Cloud & Local API Client
 * 
 * Provides unified, resilient request handling for Ground Station API endpoints:
 * 1. Primary: Relative path (e.g. /api/missions/active), routed through local server / proxy.
 * 2. Cloud Fallback: Direct PythonAnywhere cloud backend (https://teamskycon.pythonanywhere.com/api/...)
 *    if the local proxy returns 502/503/504 Bad Gateway or network is unreachable.
 * 3. Short-circuit: If proxy recently failed with 502, bypasses proxy to directly query PythonAnywhere
 *    to avoid flooding the browser console with gateway errors.
 * 4. Background Wakeup: Pings /health on app launch to preemptively warm up the backend.
 */

const CLOUD_PROD_API_BASE = 'https://teamskycon.pythonanywhere.com';

let directCloudUntil = 0;

export function getConfiguredApiBase(): string {
  try {
    const metaEnv = (import.meta as any)?.env;
    const raw = metaEnv?.VITE_API_BASE_URL || metaEnv?.VITE_CLOUD_API_BASE;
    if (typeof raw === 'string' && raw.trim()) {
      return raw.trim().replace(/\/+$/, '');
    }
  } catch {
    // Ignore when running outside Vite
  }
  return '';
}

export function buildApiUrl(endpoint: string, baseOverride?: string): string {
  const cleanEndpoint = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  const base = (baseOverride ?? getConfiguredApiBase()).replace(/\/+$/, '');
  return base ? `${base}${cleanEndpoint}` : cleanEndpoint;
}

function isRemoteProxyFallbackEligible(): boolean {
  try {
    const metaEnv = (import.meta as any)?.env;
    if (String(metaEnv?.VITE_CLOUD_FALLBACK || '').toLowerCase() !== 'true') {
      return false;
    }
  } catch {
    return false;
  }
  if (getConfiguredApiBase()) return false;
  if (typeof window === 'undefined') return false;
  const host = window.location.hostname || '';
  return (
    !host.includes('localhost') &&
    !host.includes('127.0.0.1') &&
    !host.includes('pythonanywhere.com')
  );
}

export async function fetchWithFallback(endpoint: string, options: RequestInit = {}): Promise<Response> {
  const primaryUrl = buildApiUrl(endpoint);
  const cleanEndpoint = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  const isRemote = isRemoteProxyFallbackEligible();

  // If proxy recently failed with 502/504 gateway error, go directly to PythonAnywhere backend
  if (isRemote && Date.now() < directCloudUntil) {
    try {
      const directUrl = `${CLOUD_PROD_API_BASE}${cleanEndpoint}`;
      return await fetch(directUrl, options);
    } catch {
      // Fallback to primary request below
    }
  }

  // 1. Try configured / relative endpoint first
  try {
    const res = await fetch(primaryUrl, options);

    // Only treat proxy gateway errors (502/504, or non-JSON 503 HTML proxy error) as proxy failure.
    // Never mask structured JSON 503 safety refusals from /api/mission/execute.
    const isJsonContent = (res.headers?.get?.('content-type') || '').includes('application/json');
    const isProxyGatewayFailure =
      res.status === 502 ||
      res.status === 504 ||
      (res.status === 503 && !isJsonContent);

    if (isProxyGatewayFailure && isRemote) {
      directCloudUntil = Date.now() + 30000;
      const directUrl = `${CLOUD_PROD_API_BASE}${cleanEndpoint}`;
      try {
        return await fetch(directUrl, options);
      } catch {
        return res;
      }
    }
    return res;
  } catch (err) {
    // If network failed on proxy, try direct PythonAnywhere backend
    if (isRemote) {
      directCloudUntil = Date.now() + 30000;
      const directUrl = `${CLOUD_PROD_API_BASE}${cleanEndpoint}`;
      return await fetch(directUrl, options);
    }
    throw err;
  }
}

let isWokenUp = false;
// Local-first Pi GCS: do not auto-ping external cloud on startup.
export function wakeUpBackend(): void {
  if (typeof window === 'undefined' || isWokenUp) return;
  if (!isRemoteProxyFallbackEligible()) return;
  isWokenUp = true;
  try {
    fetch(`${CLOUD_PROD_API_BASE}/health`, { mode: 'cors' }).catch(() => {});
  } catch {}
}
