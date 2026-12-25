import { useState } from 'react';
import type { FormEvent } from 'react';
import { hataMetni, istek } from '../api';
import { Durum } from '../bilesenler/Durum';
import { useKimlik } from '../kimlik';
import type { Kategori, Tur, YonetimOzeti } from '../tipler';
import { useYukle } from '../useYukle';

export function YonetimPaneli() {
  const { token } = useKimlik();
  const ozet = useYukle<YonetimOzeti>('/yonetim/ozet');
  const kategoriler = useYukle<Kategori[]>('/kategoriler');
  const [duzenlenen, setDuzenlenen] = useState<number | null>(null);
  const [ad, setAd] = useState('');
  const [tur, setTur] = useState<Tur>('gider');
  const [hata, setHata] = useState('');

  async function gonder(olay: FormEvent) {
    olay.preventDefault();
    setHata('');
    try {
      await istek(duzenlenen ? `/yonetim/kategoriler/${duzenlenen}` : '/yonetim/kategoriler', {
        method: duzenlenen ? 'PUT' : 'POST',
        govde: { ad, tur },
        token,
      });
      setDuzenlenen(null);
      setAd('');
      kategoriler.yenile();
    } catch (e) {
      setHata(hataMetni(e));
    }
  }

  return (
    <>
      <h1>Yönetim</h1>
      <Durum yukleniyor={ozet.yukleniyor} hata={ozet.hata} />
      {ozet.veri && (
        <div className="izgara">
          <div className="kart">Kullanıcı<b>{ozet.veri.kullaniciSayisi}</b></div>
          <div className="kart">Hesap<b>{ozet.veri.hesapSayisi}</b></div>
          <div className="kart">İşlem<b>{ozet.veri.islemSayisi}</b></div>
        </div>
      )}
      <form className="form kart" onSubmit={gonder}>
        <h2>{duzenlenen ? 'Kategoriyi düzenle' : 'Yeni varsayılan kategori'}</h2>
        <label>Ad <input value={ad} onChange={(e) => setAd(e.target.value)} maxLength={50} required /></label>
        <label>Tür
          <select value={tur} onChange={(e) => setTur(e.target.value as Tur)}>
            <option value="gider">Gider</option>
            <option value="gelir">Gelir</option>
          </select>
        </label>
        <Durum hata={hata} />
        <button type="submit">Kaydet</button>
      </form>
      <Durum yukleniyor={kategoriler.yukleniyor} hata={kategoriler.hata} />
      {kategoriler.veri?.filter((k) => k.kullaniciId === null).map((k) => (
        <div className="kart" key={k.id}>
          {k.ad} ({k.tur}){' '}
          <button type="button" onClick={() => { setDuzenlenen(k.id); setAd(k.ad); setTur(k.tur); }}>Düzenle</button>
        </div>
      ))}
    </>
  );
}
