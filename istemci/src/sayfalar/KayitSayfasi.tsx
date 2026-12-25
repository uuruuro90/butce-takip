import { useState } from 'react';
import type { FormEvent } from 'react';
import { Link, useNavigate } from 'react-router';
import { hataMetni, istek } from '../api';
import { Durum } from '../bilesenler/Durum';
import { useKimlik } from '../kimlik';

export function KayitSayfasi() {
  const { girisYap } = useKimlik();
  const git = useNavigate();
  const [ad, setAd] = useState('');
  const [sifre, setSifre] = useState('');
  const [hata, setHata] = useState('');

  async function gonder(olay: FormEvent) {
    olay.preventDefault();
    setHata('');
    try {
      await istek('/auth/kayit', { method: 'POST', govde: { kullaniciAdi: ad, sifre } });
      await girisYap(ad, sifre);
      git('/');
    } catch (e) {
      setHata(hataMetni(e));
    }
  }

  return (
    <form className="form kart" onSubmit={gonder}>
      <h1>Kayıt</h1>
      <label>Kullanıcı adı (en az 3 karakter)
        <input value={ad} onChange={(e) => setAd(e.target.value)} minLength={3} maxLength={30} required />
      </label>
      <label>Şifre (en az 8 karakter)
        <input type="password" value={sifre} onChange={(e) => setSifre(e.target.value)} minLength={8} required />
      </label>
      <Durum hata={hata} />
      <button type="submit">Kayıt ol</button>
      <p><Link to="/giris">Giriş sayfasına dön</Link></p>
    </form>
  );
}
