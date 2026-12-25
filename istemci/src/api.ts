const API = 'http://127.0.0.1:8000';

export interface IstekSecenekleri {
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE';
  govde?: unknown;
  form?: URLSearchParams;
  token?: string | null;
  signal?: AbortSignal;
}

/** Tüm sunucu istekleri bu fonksiyondan geçer. */
export async function istek<T>(yol: string, s: IstekSecenekleri = {}): Promise<T> {
  const basliklar: Record<string, string> = {};
  if (s.token) basliklar.Authorization = `Bearer ${s.token}`;
  if (s.govde !== undefined) basliklar['Content-Type'] = 'application/json';

  let cevap: Response;
  try {
    cevap = await fetch(API + yol, {
      method: s.method ?? 'GET',
      headers: basliklar,
      body: s.form ?? (s.govde !== undefined ? JSON.stringify(s.govde) : undefined),
      signal: s.signal,
    });
  } catch (hata) {
    if (s.signal?.aborted) throw hata;
    throw new Error('Sunucuya ulaşılamadı. Sunucu çalışıyor mu?');
  }

  if (cevap.status === 401 && s.token) {
    window.dispatchEvent(new Event('oturum-bitti'));
  }
  if (!cevap.ok) {
    const veri: { detail?: unknown } = await cevap.json().catch(() => ({}));
    throw new Error(
      typeof veri.detail === 'string' ? veri.detail : `Geçersiz istek (${cevap.status})`,
    );
  }
  if (cevap.status === 204) return undefined as T;
  return (await cevap.json()) as T;
}

export function hataMetni(hata: unknown): string {
  return hata instanceof Error ? hata.message : 'Bilinmeyen hata';
}
