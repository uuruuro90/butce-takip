import { Route, Routes } from 'react-router';
import { Duzen } from './bilesenler/Duzen';
import { KorunanRota } from './bilesenler/KorunanRota';
import { ButcelerSayfasi } from './sayfalar/ButcelerSayfasi';
import { GirisSayfasi } from './sayfalar/GirisSayfasi';
import { HesaplarSayfasi } from './sayfalar/HesaplarSayfasi';
import { IslemFormuSayfasi } from './sayfalar/IslemFormuSayfasi';
import { IslemlerSayfasi } from './sayfalar/IslemlerSayfasi';
import { KayitSayfasi } from './sayfalar/KayitSayfasi';
import { OzetSayfasi } from './sayfalar/OzetSayfasi';
import { YonetimPaneli } from './sayfalar/YonetimPaneli';

export default function App() {
  return (
    <Routes>
      <Route element={<Duzen />}>
        <Route path="/giris" element={<GirisSayfasi />} />
        <Route path="/kayit" element={<KayitSayfasi />} />
        {/* Bu rotaların hepsi giriş ister */}
        <Route element={<KorunanRota />}>
          <Route path="/" element={<OzetSayfasi />} />
          <Route path="/islemler" element={<IslemlerSayfasi />} />
          <Route path="/islemler/yeni" element={<IslemFormuSayfasi />} />
          <Route path="/islemler/:id" element={<IslemFormuSayfasi />} />
          <Route path="/hesaplar" element={<HesaplarSayfasi />} />
          <Route path="/butceler" element={<ButcelerSayfasi />} />
        </Route>
        <Route element={<KorunanRota rol="yonetici" />}>
          <Route path="/yonetim" element={<YonetimPaneli />} />
        </Route>
        <Route path="*" element={<p>Sayfa bulunamadı.</p>} />
      </Route>
    </Routes>
  );
}
