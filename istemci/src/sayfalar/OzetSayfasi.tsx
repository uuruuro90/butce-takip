import { useSearchParams } from 'react-router';
import { ButceCubugu } from '../bilesenler/ButceCubugu';
import { Durum } from '../bilesenler/Durum';
import { bugun, tlBicimle } from '../para';
import type { AylikRapor } from '../tipler';
import { useYukle } from '../useYukle';

export function OzetSayfasi() {
  const [parametreler, setParametreler] = useSearchParams();
  const ay = parametreler.get('ay') || bugun().slice(0, 7);
  const { veri, hata, yukleniyor } = useYukle<AylikRapor>(`/raporlar/aylik?ay=${ay}`);

  return (
    <>
      <h1>Aylık özet</h1>
      <label>Ay <input type="month" value={ay} onChange={(e) => setParametreler({ ay: e.target.value })} /></label>
      <Durum yukleniyor={yukleniyor} hata={hata} />
      {veri && (
        <>
          <div className="izgara">
            <div className="kart">Gelir<b>{tlBicimle(veri.gelirKurus)}</b></div>
            <div className="kart">Gider<b>{tlBicimle(veri.giderKurus)}</b></div>
            <div className="kart">Net<b>{tlBicimle(veri.netKurus)}</b></div>
          </div>
          <h2>Kategoriler</h2>
          {veri.kategoriler.length === 0 && <p className="bilgi">Bu ay harcama ya da bütçe yok.</p>}
          {veri.kategoriler.map((k) => <ButceCubugu key={k.kategoriId} ozet={k} />)}
        </>
      )}
    </>
  );
}
