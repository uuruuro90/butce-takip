import { useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import { istek } from './api';
import { KimlikBaglami } from './kimlik';
import type { Kullanici } from './tipler';

const ANAHTAR = 'butce-token';

export function KimlikSaglayici({ children }: { children: ReactNode }) {
  // Token localStorage'da: sayfa yenilense de oturum sürer.
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(ANAHTAR));
  const [kullanici, setKullanici] = useState<Kullanici | null>(null);

  function cikisYap() {
    localStorage.removeItem(ANAHTAR);
    setToken(null);
    setKullanici(null);
  }

  async function girisYap(ad: string, sifre: string) {
    const form = new URLSearchParams({ username: ad, password: sifre });
    const cevap = await istek<{ access_token: string }>('/auth/token', {
      method: 'POST',
      form,
    });
    const ben = await istek<Kullanici>('/auth/ben', { token: cevap.access_token });
    localStorage.setItem(ANAHTAR, cevap.access_token);
    setKullanici(ben);
    setToken(cevap.access_token);
  }

  useEffect(() => {
    window.addEventListener('oturum-bitti', cikisYap);
    return () => window.removeEventListener('oturum-bitti', cikisYap);
  }, []);

  useEffect(() => {
    if (!token || kullanici) return;
    istek<Kullanici>('/auth/ben', { token }).then(setKullanici).catch(cikisYap);
  }, [token, kullanici]);

  const yukleniyor = token !== null && kullanici === null;

  return (
    <KimlikBaglami.Provider value={{ token, kullanici, yukleniyor, girisYap, cikisYap }}>
      {children}
    </KimlikBaglami.Provider>
  );
}
