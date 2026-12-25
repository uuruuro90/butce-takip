import { useState } from 'react';
import type { FormEvent } from 'react';
import { Link, useNavigate, useParams } from 'react-router';
import { hataMetni, istek } from '../api';
import { Durum } from '../bilesenler/Durum';
import { useKimlik } from '../kimlik';
import { bugun, kurusaCevir, kurusMetni } from '../para';
import type { Hesap, Islem, Kategori } from '../tipler';
import { useYukle } from '../useYukle';

/** Aynı bileşen hem ekleme hem düzenleme yapar. */
export function IslemFormuSayfasi() {
  const { id } = useParams();
  const hesaplar = useYukle<Hesap[]>('/hesaplar');
  const kategoriler = useYukle<Kategori[]>('/kategoriler');
  // Yeni işlemde okunacak kayıt yoktur (null).
  const mevcut = useYukle<Islem>(id ? `/islemler/${id}` : null);

  const yukleniyor = hesaplar.yukleniyor || kategoriler.yukleniyor || mevcut.yukleniyor;
  const hata = hesaplar.hata || kategoriler.hata || mevcut.hata;
  if (yukleniyor || hata) return <Durum yukleniyor={yukleniyor} hata={hata} />;
  if (!hesaplar.veri?.length) {
    return <p>Önce bir <Link to="/hesaplar">hesap oluşturun</Link>.</p>;
  }
  return (
    <Form
      key={id ?? 'yeni'}
      hesaplar={hesaplar.veri}
      kategoriler={kategoriler.veri ?? []}
      islem={mevcut.veri}
    />
  );
}

interface FormProps {
  hesaplar: Hesap[];
  kategoriler: Kategori[];
  islem?: Islem;
}

function Form({ hesaplar, kategoriler, islem }: FormProps) {
  const { token } = useKimlik();
  const git = useNavigate();
  const [hesapId, setHesapId] = useState(String(islem?.hesapId ?? hesaplar[0].id));
  const [kategoriId, setKategoriId] = useState(String(islem?.kategoriId ?? kategoriler[0]?.id ?? ''));
  const [tutar, setTutar] = useState(islem ? kurusMetni(islem.tutarKurus) : '');
  const [tarih, setTarih] = useState(islem?.tarih ?? bugun());
  const [aciklama, setAciklama] = useState(islem?.aciklama ?? '');
  const [hata, setHata] = useState('');

  async function gonder(olay: FormEvent) {
    olay.preventDefault();
    const tutarKurus = kurusaCevir(tutar);
    if (tutarKurus === null || tutarKurus === 0) {
      return setHata('Geçerli bir tutar girin (ör. 12,50)');
    }
    try {
      await istek(islem ? `/islemler/${islem.id}` : '/islemler', {
        method: islem ? 'PUT' : 'POST',
        govde: { hesapId: Number(hesapId), kategoriId: Number(kategoriId), tutarKurus, tarih, aciklama },
        token,
      });
      git('/islemler');
    } catch (e) {
      setHata(hataMetni(e));
    }
  }

  return (
    <form className="form kart" onSubmit={gonder}>
      <h1>{islem ? 'İşlemi düzenle' : 'Yeni işlem'}</h1>
      <label>Hesap
        <select value={hesapId} onChange={(e) => setHesapId(e.target.value)}>
          {hesaplar.map((h) => <option key={h.id} value={h.id}>{h.ad}</option>)}
        </select>
      </label>
      <label>Kategori
        <select value={kategoriId} onChange={(e) => setKategoriId(e.target.value)} required>
          {kategoriler.map((k) => <option key={k.id} value={k.id}>{k.ad} ({k.tur})</option>)}
        </select>
      </label>
      <label>Tutar (TL) <input value={tutar} onChange={(e) => setTutar(e.target.value)} inputMode="decimal" placeholder="12,50" required /></label>
      <label>Tarih <input type="date" value={tarih} onChange={(e) => setTarih(e.target.value)} required /></label>
      <label>Açıklama <input value={aciklama} onChange={(e) => setAciklama(e.target.value)} maxLength={200} /></label>
      <Durum hata={hata} />
      <button type="submit">Kaydet</button>
      <Link to="/islemler">Vazgeç</Link>
    </form>
  );
}
