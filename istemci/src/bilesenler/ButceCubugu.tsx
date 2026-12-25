import { tlBicimle } from '../para';
import type { KategoriOzeti } from '../tipler';

export function ButceCubugu({ ozet }: { ozet: KategoriOzeti }) {
  const { ad, harcananKurus, sinirKurus, yuzde } = ozet;
  if (sinirKurus === null || yuzde === null) {
    return (
      <div className="kart">
        <strong>{ad}</strong>: {tlBicimle(harcananKurus)} (bütçe yok)
      </div>
    );
  }
  // %100'ün üstü kırmızı, %80'in üstü turuncu (kuruşla karşılaştırma: yuvarlama yok).
  const sinif =
    harcananKurus > sinirKurus ? 'asildi' : harcananKurus * 100 > sinirKurus * 80 ? 'uyari' : 'normal';
  return (
    <div className="kart">
      <strong>{ad}</strong>: {tlBicimle(harcananKurus)} / {tlBicimle(sinirKurus)} (%{yuzde})
      <div className="cubuk" role="img" aria-label={`Bütçenin yüzde ${yuzde}'i`}>
        <div className={`cubuk-dolu ${sinif}`} style={{ width: `${Math.min(yuzde, 100)}%` }} />
      </div>
    </div>
  );
}
