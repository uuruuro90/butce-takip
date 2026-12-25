import { useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { hataMetni, istek } from '../api';
import { Durum } from '../bilesenler/Durum';
import { useKimlik } from '../kimlik';
import { tlBicimle } from '../para';
import type { Hesap, Islem, Kategori } from '../tipler';
import { useYukle } from '../useYukle';

const BOYUT = 10;

export function IslemlerSayfasi() {
  const { token } = useKimlik();
  // Süzgeçler URL'de: yenileme ve paylaşımda korunur.
  const [parametreler, setParametreler] = useSearchParams();
  const sayfa = Number(parametreler.get('sayfa') ?? '1');
  const sorgu = new URLSearchParams(parametreler);
  sorgu.set('sayfa', String(sayfa));
  sorgu.set('boyut', String(BOYUT));

  const islemler = useYukle<Islem[]>(`/islemler?${sorgu.toString()}`);
  const hesaplar = useYukle<Hesap[]>('/hesaplar');
  const kategoriler = useYukle<Kategori[]>('/kategoriler');
  const [silmeHatasi, setSilmeHatasi] = useState('');

  function ayarla(ad: string, deger: string) {
    const yeni = new URLSearchParams(parametreler);
    if (deger) yeni.set(ad, deger);
    else yeni.delete(ad);
    if (ad !== 'sayfa') yeni.delete('sayfa'); // süzgeç değişince 1. sayfa
    setParametreler(yeni);
  }

  async function sil(id: number) {
    if (!window.confirm('İşlem silinsin mi?')) return;
    try {
      await istek(`/islemler/${id}`, { method: 'DELETE', token });
      islemler.yenile();
    } catch (e) {
      setSilmeHatasi(hataMetni(e));
    }
  }

  const alan = (ad: string) => parametreler.get(ad) ?? '';

  return (
    <>
      <h1>İşlemler</h1>
      <p><Link className="dugme" to="/islemler/yeni">+ Yeni işlem</Link></p>
      <div className="suzgec kart">
        <label>Başlangıç <input type="date" value={alan('baslangic')} onChange={(e) => ayarla('baslangic', e.target.value)} /></label>
        <label>Bitiş <input type="date" value={alan('bitis')} onChange={(e) => ayarla('bitis', e.target.value)} /></label>
        <label>Hesap
          <select value={alan('hesapId')} onChange={(e) => ayarla('hesapId', e.target.value)}>
            <option value="">Tümü</option>
            {hesaplar.veri?.map((h) => <option key={h.id} value={h.id}>{h.ad}</option>)}
          </select>
        </label>
        <label>Kategori
          <select value={alan('kategoriId')} onChange={(e) => ayarla('kategoriId', e.target.value)}>
            <option value="">Tümü</option>
            {kategoriler.veri?.map((k) => <option key={k.id} value={k.id}>{k.ad}</option>)}
          </select>
        </label>
        <label>Tür
          <select value={alan('tur')} onChange={(e) => ayarla('tur', e.target.value)}>
            <option value="">Tümü</option>
            <option value="gelir">Gelir</option>
            <option value="gider">Gider</option>
          </select>
        </label>
      </div>
      <Durum yukleniyor={islemler.yukleniyor} hata={islemler.hata || silmeHatasi} />
      {islemler.veri?.length === 0 && <p className="bilgi">Kayıt yok.</p>}
      {!!islemler.veri?.length && (
        <div className="tablo">
          <table>
            <thead><tr><th>Tarih</th><th>Hesap</th><th>Kategori</th><th>Açıklama</th><th>Tutar</th><th></th></tr></thead>
            <tbody>
              {islemler.veri.map((i) => {
                const kategori = kategoriler.veri?.find((k) => k.id === i.kategoriId);
                return (
                  <tr key={i.id}>
                    <td>{i.tarih}</td>
                    <td>{hesaplar.veri?.find((h) => h.id === i.hesapId)?.ad}</td>
                    <td>{kategori?.ad}</td>
                    <td>{i.aciklama}</td>
                    <td className={kategori?.tur}>{kategori?.tur === 'gider' ? '-' : '+'}{tlBicimle(i.tutarKurus)}</td>
                    <td>
                      <Link to={`/islemler/${i.id}`}>Düzenle</Link>{' '}
                      <button type="button" onClick={() => sil(i.id)}>Sil</button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
      <p>
        <button type="button" disabled={sayfa <= 1} onClick={() => ayarla('sayfa', String(sayfa - 1))}>Önceki</button>
        {' '}Sayfa {sayfa}{' '}
        <button type="button" disabled={(islemler.veri?.length ?? 0) < BOYUT} onClick={() => ayarla('sayfa', String(sayfa + 1))}>Sonraki</button>
      </p>
    </>
  );
}
