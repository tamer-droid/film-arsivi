# Film Okuması içerikleri

- `index.json` — film IMDb kimliği → okuma kimlikleri; okumaların kısa bilgisi (ad, dk, konu, dosya). Film detayı açılınca bir kez yüklenir.
- `terimler.json` — ortak terim sözlüğü ve 7 konu (Akademi için).
- `r/<okuma-kimliği>.json` — okumanın kendisi; yalnızca kullanıcı satırı açınca yüklenir.

## İkinci film ekleme
1. Filmin IMDb kimliğini arşivde doğrula (films.json, 12. sütun).
2. `r/<film>-<kavram>.json` dosyasını Başlangıç dosyasını örnek alarak yaz: readingId, filmId, conceptIds, beforeQuestion (spoilersız), sceneObservation (etiket, baslik, metin), viewerQuestion, interpretations[] (yorum, destek, baska), rewatchExercise, relatedFilmIds[] (filmId, soru), sources[] (ad, url, spoiler), reviewStatus.
3. Yeni terim varsa `terimler.json`a ekle (ad, konu, tanim).
4. `index.json`da `filmler`e `"<imdb>": ["<okuma-kimliği>"]`, `okumalar`a `{ad, dk, konu, dosya}` ekle.
5. Kurallar: uydurma alıntı ve zaman kodu yok; yönetmenin niyeti kaynaksız kesinleştirilmez; sahneyi yayımlamadan önce kontrol et.

## Kaynak politikası
- Birincil kaynaklar önce gelir: yapım ekibinin söyleşileri, meslek yayınları (American Cinematographer vb.), akademik ve uzman eleştirmen yazıları (Bordwell & Thompson, Sight and Sound, RogerEbert.com), saygın basın (Variety, NPR).
- Wikipedia ikinci ya da üçüncü bir teyit kanalıdır (`"rol": "teyit"`). Yalnızca Wikipedia'da geçen bir bilgi, en az bir birincil kaynakla doğrulanmadan metne girmez.
- Wikipedia'da değerli bir bilgi varsa, dayandığı kaynağa (dipnot) gidilir; o kaynak doğrularsa bilgi o kaynağa atfedilerek kullanılır.
- Her kaynakta `rol`: "birincil" ya da "teyit".


## Denetim betiği (her değişiklikten sonra)

```
python3 okuma/kontrol.py            # raporlar
python3 okuma/kontrol.py --duzelt   # tekrarlanan kaynak, Wikipedia rolü, kavram listesi gibi güvenli düzeltmeler
```

Betik şu kuralları denetler: terimler tanımlı mı, terim doğru eksende mi, `ogeler` dolu ve eksen listesinde mi
(kullanılan teknik listede kırmızı ve en başta görünür), kaynaklar tekrarlanıyor mu, Wikipedia yalnızca teyit mi,
her okumada en az bir birincil kaynak var mı, neden/akademik maddelerinde kim+metin var mı,
yeni film okumaları `onizleme: true` ile mi eklendi.

## Yeni film iş akışı
1. Kaynak araştırması (birincil önce; Wikipedia yalnızca teyit).
2. Taslak okumalar (her bölümde en çok 3 neden, 3 akademik).
3. Bağımsız kontrolcü her cümleyi kaynağına karşı doğrular.
4. Kullanıcıya onay kutularıyla sunulur.
5. Onaylananlar `onizleme: true` ile eklenir, `kontrol.py` çalıştırılır.
6. Kullanıcı önizlemede onaylayınca `onizleme` kaldırılır ve canlıya çıkar.
