import { useState } from 'react';
import type { FormEvent } from 'react';
import { Link, Navigate } from 'react-router';
import { hataMetni } from '../api';
import { Durum } from '../bilesenler/Durum';
import { useKimlik } from '../kimlik';

export function GirisSayfasi() {
  const { kullanici, girisYap } = useKimlik();
  const [ad, setAd] = useState('');
  const [sifre, setSifre] = useState('');
  const [hata, setHata] = useState('');

  if (kullanici) return <Navigate to="/" replace />;

  async function gonder(olay: FormEvent) {
    olay.preventDefault(); // sayfanın yenilenmesini engeller
    setHata('');
    try {
      await girisYap(ad, sifre);
    } catch (e) {
      setHata(hataMetni(e));
    }
  }

  return (
    <form className="form kart" onSubmit={gonder}>
      <h1>Giriş</h1>
      <label>Kullanıcı adı
        <input value={ad} onChange={(e) => setAd(e.target.value)} required />
      </label>
      <label>Şifre
        <input type="password" value={sifre} onChange={(e) => setSifre(e.target.value)} required />
      </label>
      <Durum hata={hata} />
      <button type="submit">Giriş yap</button>
      <p>Hesabınız yok mu? <Link to="/kayit">Kayıt olun</Link></p>
    </form>
  );
}
