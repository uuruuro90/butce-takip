import { useEffect, useState } from 'react';
import { hataMetni, istek } from './api';
import { useKimlik } from './kimlik';

interface Sonuc<T> {
  anahtar: string;
  veri?: T;
  hata?: string;
}

/** Bir GET isteğini yükleniyor / hata / veri durumlarıyla yönetir. */
export function useYukle<T>(yol: string | null) {
  const { token } = useKimlik();
  const [surum, setSurum] = useState(0);
  const [sonuc, setSonuc] = useState<Sonuc<T> | null>(null);
  const anahtar = `${yol}#${surum}`;

  useEffect(() => {
    if (yol === null) return; // okunacak bir şey yok
    const denetci = new AbortController();
    istek<T>(yol, { token, signal: denetci.signal })
      .then((veri) => setSonuc({ anahtar, veri }))
      .catch((hata: unknown) => {
        if (!denetci.signal.aborted) setSonuc({ anahtar, hata: hataMetni(hata) });
      });
    return () => denetci.abort(); // eski isteği iptal et
  }, [yol, token, anahtar]);

  const yukleniyor = yol !== null && sonuc?.anahtar !== anahtar;
  return {
    veri: yukleniyor ? undefined : sonuc?.veri,
    hata: yukleniyor ? undefined : sonuc?.hata,
    yukleniyor,
    yenile: () => setSurum((s) => s + 1),
  };
}
