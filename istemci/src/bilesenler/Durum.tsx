/** Yükleniyor ve hata mesajları. */
export function Durum({ yukleniyor, hata }: { yukleniyor?: boolean; hata?: string }) {
  if (yukleniyor) return <p className="bilgi">Yükleniyor…</p>;
  if (hata) return <p className="hata" role="alert">{hata}</p>;
  return null;
}
