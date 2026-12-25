import { NavLink, Outlet } from 'react-router';
import { useKimlik } from '../kimlik';

export function Duzen() {
  const { kullanici, cikisYap } = useKimlik();
  return (
    <>
      <header className="ust">
        <strong>Bütçe Takibi</strong>
        {kullanici && (
          <nav>
            <NavLink to="/" end>Özet</NavLink>
            <NavLink to="/islemler">İşlemler</NavLink>
            <NavLink to="/hesaplar">Hesaplar</NavLink>
            <NavLink to="/butceler">Bütçeler</NavLink>
            {kullanici.rol === 'yonetici' && <NavLink to="/yonetim">Yönetim</NavLink>}
            <button type="button" onClick={cikisYap}>Çıkış ({kullanici.kullaniciAdi})</button>
          </nav>
        )}
      </header>
      <main>
        <Outlet />
      </main>
    </>
  );
}
