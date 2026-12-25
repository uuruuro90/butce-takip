/** "12,50" -> 1250. Geçersizse null. */
export function kurusaCevir(metin: string, eksiOlabilir = false): number | null {
  const temiz = metin.trim();
  const eksi = eksiOlabilir && temiz.startsWith('-');
  const govde = eksi ? temiz.slice(1) : temiz;
  if (!/^\d{1,9}(,\d{1,2})?$/.test(govde)) return null;
  const [tl, kurus = ''] = govde.split(',');
  const sayi = Number(tl) * 100 + Number(kurus.padEnd(2, '0'));
  return eksi ? -sayi : sayi;
}

/** 1250 -> "12,50" (form alanları için) */
export function kurusMetni(kurus: number): string {
  const mutlak = Math.abs(kurus);
  const tl = Math.floor(mutlak / 100);
  const kalan = String(mutlak % 100).padStart(2, '0');
  return `${kurus < 0 ? '-' : ''}${tl},${kalan}`;
}

export function tlBicimle(kurus: number): string {
  return `${kurusMetni(kurus)} TL`;
}

/** Yerel tarihe göre "2026-12-25" (toISOString UTC verirdi). */
export function bugun(): string {
  const d = new Date();
  const ay = String(d.getMonth() + 1).padStart(2, '0');
  const gun = String(d.getDate()).padStart(2, '0');
  return `${d.getFullYear()}-${ay}-${gun}`;
}
