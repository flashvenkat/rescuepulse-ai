const API_BASE = '/api/v1';

export interface AuthUser {
  id: string;
  email: string;
  full_name: string;
  role: 'supporter' | 'rescuer' | 'sponsor' | 'admin';
  state_name?: string;
}

export function getAuthSession(): { token: string | null; user: AuthUser | null } {
  const token = localStorage.getItem('rp_token');
  const raw = localStorage.getItem('rp_user');
  try {
    return { token, user: raw ? (JSON.parse(raw) as AuthUser) : null };
  } catch {
    return { token: null, user: null };
  }
}

export function setAuthSession(token: string, user: AuthUser) {
  localStorage.setItem('rp_token', token);
  localStorage.setItem('rp_user', JSON.stringify(user));
}

export function clearAuthSession() {
  localStorage.removeItem('rp_token');
  localStorage.removeItem('rp_user');
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const { token } = getAuthSession();
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string> | undefined),
  };
  if (!(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  const resp = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!resp.ok) {
    let detail = `HTTP ${resp.status}`;
    try {
      const err = await resp.json();
      if (Array.isArray(err.detail)) {
        detail = err.detail.map((d: any) => d?.msg || JSON.stringify(d)).join('; ');
      } else {
        detail = err.detail || detail;
      }
    } catch {
      // ignore parse failure
    }
    throw new Error(detail);
  }
  return (await resp.json()) as T;
}
