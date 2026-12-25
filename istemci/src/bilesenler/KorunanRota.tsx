import { Navigate, Outlet } from 'react-router';
import { useKimlik } from '../kimlik';
import type { Rol } from '../tipler';
import { Durum } from './Durum';

/** Arayüzde koruma; asıl yetki denetimi sunucudadır. */
export function KorunanRota({ rol }: { rol?: Rol }) {
  const { kullanici, yukleniyor } = useKimlik();
  if (yukleniyor) return <Durum yukleniyor />;
  if (!kullanici) return <Navigate to="/giris" replace />;
  if (rol && kullanici.rol !== rol) return <Durum hata="Bu sayfaya erişim yetkiniz yok." />;
  return <Outlet />;
}
