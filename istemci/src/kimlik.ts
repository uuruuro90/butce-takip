import { createContext, useContext } from 'react';
import type { Kullanici } from './tipler';

export interface KimlikDegeri {
  token: string | null;
  kullanici: Kullanici | null;
  yukleniyor: boolean;
  girisYap: (ad: string, sifre: string) => Promise<void>;
  cikisYap: () => void;
}

export const KimlikBaglami = createContext<KimlikDegeri | null>(null);

/** Özel hook: oturum bilgisine her bileşenden erişmek için. */
export function useKimlik(): KimlikDegeri {
  const deger = useContext(KimlikBaglami);
  if (!deger) throw new Error('useKimlik, KimlikSaglayici içinde kullanılmalı');
  return deger;
}
