export type Rol = 'kullanici' | 'yonetici';
export type Tur = 'gelir' | 'gider';
export type HesapTuru = 'nakit' | 'banka' | 'kredi';

export interface Kullanici {
  id: number;
  kullaniciAdi: string;
  rol: Rol;
}

export interface Hesap {
  id: number;
  ad: string;
  tur: HesapTuru;
  acilisKurus: number;
  bakiyeKurus: number;
}

export interface Kategori {
  id: number;
  ad: string;
  tur: Tur;
  kullaniciId: number | null;
}

export interface Islem {
  id: number;
  hesapId: number;
  kategoriId: number;
  tutarKurus: number;
  tarih: string;
  aciklama: string;
}

export interface Butce {
  id: number;
  kategoriId: number;
  ay: string;
  sinirKurus: number;
}

export interface KategoriOzeti {
  kategoriId: number;
  ad: string;
  harcananKurus: number;
  sinirKurus: number | null;
  yuzde: number | null;
}

export interface AylikRapor {
  ay: string;
  gelirKurus: number;
  giderKurus: number;
  netKurus: number;
  kategoriler: KategoriOzeti[];
}

export interface YonetimOzeti {
  kullaniciSayisi: number;
  hesapSayisi: number;
  islemSayisi: number;
}
