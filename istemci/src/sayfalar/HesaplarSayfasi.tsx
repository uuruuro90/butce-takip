import { useState } from 'react';
import type { FormEvent } from 'react';
import { hataMetni, istek } from '../api';
import { Durum } from '../bilesenler/Durum';
import { useKimlik } from '../kimlik';
import { kurusaCevir, kurusMetni, tlBicimle } from '../para';
import type { Hesap, HesapTuru } from '../tipler';
import { useYukle } from '../useYukle';

export function HesaplarSayfasi() {
  const { token } = useKimlik();
  const { veri, hata, yukleniyor, yenile } = useYukle<Hesap[]>('/hesaplar');
  const [duzenlenen, setDuzenlenen] = useState<number | null>(null);
  const [ad, setAd] = useState('');
  const [tur, setTur] = useState<HesapTuru>('banka');
  const [acilis, setAcilis] = useState('0');
  const [formHatasi, setFormHatasi] = useState('');

  function temizle() {
    setDuzenlenen(null);
    setAd('');
    setTur('banka');
    setAcilis('0');
    setFormHatasi('');
  }

  function duzenle(h: Hesap) {
    setDuzenlenen(h.id);
    setAd(h.ad);
    setTur(h.tur);
    setAcilis(kurusMetni(h.acilisKurus));
  }

  async function gonder(olay: FormEvent) {
    olay.preventDefault();
    const acilisKurus = kurusaCevir(acilis, true);
    if (acilisKurus === null) return setFormHatasi('Geçerli bir tutar girin (ör. 1200,50)');
    try {
      await istek(duzenlenen ? `/hesaplar/${duzenlenen}` : '/hesaplar', {
        method: duzenlenen ? 'PUT' : 'POST',
        govde: { ad, tur, acilisKurus },
        token,
      });
      temizle();
      yenile();
    } catch (e) {
      setFormHatasi(hataMetni(e));
    }
  }

  async function sil(h: Hesap) {
    if (!window.confirm(`"${h.ad}" ve tüm işlemleri silinsin mi?`)) return;
    try {
      await istek(`/hesaplar/${h.id}`, { method: 'DELETE', token });
      temizle();
      yenile();
    } catch (e) {
      setFormHatasi(hataMetni(e));
    }
  }

  return (
    <>
      <h1>Hesaplar</h1>
      <form className="form kart" onSubmit={gonder}>
        <h2>{duzenlenen ? 'Hesabı düzenle' : 'Yeni hesap'}</h2>
        <label>Ad <input value={ad} onChange={(e) => setAd(e.target.value)} maxLength={50} required /></label>
        <label>Tür
          <select value={tur} onChange={(e) => setTur(e.target.value as HesapTuru)}>
            <option value="nakit">Nakit</option>
            <option value="banka">Banka</option>
            <option value="kredi">Kredi</option>
          </select>
        </label>
        <label>Açılış bakiyesi (TL) <input value={acilis} onChange={(e) => setAcilis(e.target.value)} inputMode="decimal" required /></label>
        <Durum hata={formHatasi} />
        <button type="submit">Kaydet</button>
        {duzenlenen && <button type="button" onClick={temizle}>Vazgeç</button>}
      </form>
      <Durum yukleniyor={yukleniyor} hata={hata} />
      {veri?.length === 0 && <p className="bilgi">Henüz hesap yok.</p>}
      <div className="izgara">
        {veri?.map((h) => (
          <div className="kart" key={h.id}>
            {h.ad} ({h.tur})<b>{tlBicimle(h.bakiyeKurus)}</b>
            <button type="button" onClick={() => duzenle(h)}>Düzenle</button>
            <button type="button" onClick={() => sil(h)}>Sil</button>
          </div>
        ))}
      </div>
    </>
  );
}
