import { useState } from 'react';
import type { FormEvent } from 'react';
import { useSearchParams } from 'react-router';
import { hataMetni, istek } from '../api';
import { Durum } from '../bilesenler/Durum';
import { useKimlik } from '../kimlik';
import { bugun, kurusaCevir, kurusMetni, tlBicimle } from '../para';
import type { Butce, Kategori, Tur } from '../tipler';
import { useYukle } from '../useYukle';

export function ButcelerSayfasi() {
  const { token } = useKimlik();
  const [parametreler, setParametreler] = useSearchParams();
  const ay = parametreler.get('ay') || bugun().slice(0, 7);
  const butceler = useYukle<Butce[]>(`/butceler?ay=${ay}`);
  const kategoriler = useYukle<Kategori[]>('/kategoriler');
  const giderler = kategoriler.veri?.filter((k) => k.tur === 'gider') ?? [];

  const [duzenlenen, setDuzenlenen] = useState<number | null>(null);
  const [kategoriId, setKategoriId] = useState('');
  const [sinir, setSinir] = useState('');
  const [hata, setHata] = useState('');
  const [yeniAd, setYeniAd] = useState('');
  const [yeniTur, setYeniTur] = useState<Tur>('gider');
  const [kategoriHatasi, setKategoriHatasi] = useState('');

  const secili = kategoriId || String(giderler[0]?.id ?? '');

  function temizle() {
    setDuzenlenen(null);
    setSinir('');
    setHata('');
  }

  async function gonder(olay: FormEvent) {
    olay.preventDefault();
    const sinirKurus = kurusaCevir(sinir);
    if (!sinirKurus) return setHata('Geçerli bir sınır girin (ör. 2000)');
    try {
      await istek(duzenlenen ? `/butceler/${duzenlenen}` : '/butceler', {
        method: duzenlenen ? 'PUT' : 'POST',
        govde: { kategoriId: Number(secili), ay, sinirKurus },
        token,
      });
      temizle();
      butceler.yenile();
    } catch (e) {
      setHata(hataMetni(e));
    }
  }

  async function sil(id: number) {
    try {
      await istek(`/butceler/${id}`, { method: 'DELETE', token });
      temizle();
      butceler.yenile();
    } catch (e) {
      setHata(hataMetni(e));
    }
  }

  async function kategoriEkle(olay: FormEvent) {
    olay.preventDefault();
    setKategoriHatasi('');
    try {
      await istek('/kategoriler', { method: 'POST', govde: { ad: yeniAd, tur: yeniTur }, token });
      setYeniAd('');
      kategoriler.yenile();
    } catch (e) {
      setKategoriHatasi(hataMetni(e));
    }
  }

  return (
    <>
      <h1>Bütçeler</h1>
      <label>Ay <input type="month" value={ay} onChange={(e) => { temizle(); setParametreler({ ay: e.target.value }); }} /></label>
      <form className="form kart" onSubmit={gonder}>
        <h2>{duzenlenen ? 'Bütçeyi düzenle' : 'Yeni bütçe'}</h2>
        <label>Kategori
          <select value={secili} onChange={(e) => setKategoriId(e.target.value)} required>
            {giderler.map((k) => <option key={k.id} value={k.id}>{k.ad}</option>)}
          </select>
        </label>
        <label>Aylık sınır (TL) <input value={sinir} onChange={(e) => setSinir(e.target.value)} inputMode="decimal" required /></label>
        <Durum hata={hata} />
        <button type="submit">Kaydet</button>
        {duzenlenen && <button type="button" onClick={temizle}>Vazgeç</button>}
      </form>
      <Durum yukleniyor={butceler.yukleniyor} hata={butceler.hata || kategoriler.hata} />
      {butceler.veri?.length === 0 && <p className="bilgi">Bu ay için bütçe yok.</p>}
      {butceler.veri?.map((b) => (
        <div className="kart" key={b.id}>
          <strong>{kategoriler.veri?.find((k) => k.id === b.kategoriId)?.ad}</strong>: {tlBicimle(b.sinirKurus)}{' '}
          <button type="button" onClick={() => { setDuzenlenen(b.id); setKategoriId(String(b.kategoriId)); setSinir(kurusMetni(b.sinirKurus)); }}>Düzenle</button>{' '}
          <button type="button" onClick={() => sil(b.id)}>Sil</button>
        </div>
      ))}
      <form className="form kart" onSubmit={kategoriEkle}>
        <h2>Yeni kategori</h2>
        <label>Ad <input value={yeniAd} onChange={(e) => setYeniAd(e.target.value)} maxLength={50} required /></label>
        <label>Tür
          <select value={yeniTur} onChange={(e) => setYeniTur(e.target.value as Tur)}>
            <option value="gider">Gider</option>
            <option value="gelir">Gelir</option>
          </select>
        </label>
        <Durum hata={kategoriHatasi} />
        <button type="submit">Kategori ekle</button>
      </form>
    </>
  );
}
