# Blitz'te rating'imin üstünde mi oynuyorum? 2021 ve 2026 karşılaştırması

Bir süredir satrançta rating'imin gerçekte oynadığım seviyeyi gösterip göstermediğini merak ediyordum. Bu proje, 5 dakikalık blitz maçlarımın verisiyle bunu ölçmeye çalıştığım bir analiz.

## Tek bakışta

- **Soru:** Rating'ime göre beklenen skorun üzerinde mi oynuyorum, ve bu 2021'den 2026'ya değişti mi?
- **Ana bulgu:** Evet, iki dönemde de beklentinin üzerinde skor almışım (2021: +0,074, 2026: +0,060). Dönemler arasında anlamlı bir fark yok (p ≈ 0,60).
- **Asıl ilginç kısım:** Güçlü rakiplere karşı beklentinin belirgin altında kalıyorum (−0,195).

![Dönem özeti ve maç sırasına göre sapma](figures/rolling_diff_explained.png)

## Hipotezler ve sonuçlar

| No | Hipotez | Sonuç |
|---|---|---|
| H1 | İki dönemde de beklentinin üzerinde skor alıyorum | Destekleniyor (güven aralığının alt sınırı iki dönemde de 0'ın üstünde) |
| H2 | 2021 ve 2026 arasında beklenen-üstü fark değişti | Desteklenmiyor (Welch p = 0,60) |
| H3 | Güçlü rakiplere karşı beklentinin altında kalıyorum | Destekleniyor (%95 CI [−0,255; −0,129], n = 152) |

Hipotezlerin ayrıntılı çıktısı `results/results.json` içinde `hypotheses` altında.

## Veri

Verinin tamamı Chess.com'daki kendi maç geçmişimden geliyor. PGN olarak dışa aktardım, iki dosyayı birleştirdim ve tekrarları kaldırdım.

Analize sadece 5 dakikalık (300 saniye) Live Chess maçlarını aldım. Terk edilen maçlar, yazışmalı oyunlar ve bot maçları çıkarıldı. Terk edilen maçları çıkarmamın sebebi, bunların rating'i gerçek gücümü yansıtmadan değiştirmesi.

Sonunda 1.359 maç kaldı: 932 tanesi 2021 (Haziran–Aralık), 427 tanesi 2026 (Mart–Aralık). 2023 ve 2025'te sadece 8 maç vardı, onları analize katmadım.

Bu verinin bir kısmı da ders aralarında, ne yapacağımı bilemediğim boşluklarda oynadığım maçlardan oluşuyor. Yani satranç, ders aralarının resmi hobisi.

Rakiplerin kullanıcı adlarını repoda tutmadım, `opp_001` gibi kodlarla değiştirdim. Beklenen skor her maçta maç anındaki iki rating'den hesaplandı: `1 / (1 + 10^((rakip − ben) / 400))`.

## Bulgular

### Beklentinin ne kadar üzerinde?

| Dönem | Maç | Gerçek skor | Beklenen skor | Fark | %95 güven aralığı |
|---|---|---|---|---|---|
| 2021 | 932 | 0,581 | 0,507 | +0,074 | [+0,045; +0,102] |
| 2026 | 427 | 0,566 | 0,506 | +0,060 | [+0,017; +0,101] |

İki dönemde de güven aralığı sıfırın dışında kalıyor. Yani bu fark tesadüften çok daha az olası görünüyor.

### Dönemler arasında bir değişim var mı?

Fark 2021'den 2026'ya biraz daraldı (0,074'ten 0,060'a). Ama bu küçük bir değişim. Welch t-testi p = 0,60, Mann-Whitney p = 0,61. Yani bu veriyle "gelişim" ya da "gerileme" diyemiyoruz.

### Rating zaman içinde nasıl değişti?

![Rating'in maç sırasına göre değişimi](figures/rating_over_time.png)

2021'de rating 634'ten başlıyor, ilk maçlarda çok hızlı düşüp 242'ye kadar iniyor, sonra kademeli olarak yükseliyor ve 732'ye kadar çıkıyor. Oyunun sonuna doğru 635 civarında bitiyor.

2026'da rating 585'ten başlıyor, yaklaşık 30. maçta 406'ya düşüyor, sonra toparlanıp 350. maç civarında yaklaşık 675'e ulaşıyor. Son maçlarda tekrar yaklaşık 534'e geriliyor.

Bu iki dönemde de başlangıç ve sonlardaki rating değişimleri oldukça oynak. 2026'nın başındaki tek maçlık 702'lik sıçrama da buna örnek. Bu yüzden ilk birkaç maçı beklenen skor analizinde yorumlarken dikkatli olmak gerekiyor.

### Rakibin gücüne göre ne oluyor?

![Rating farkı bandına göre sapma](figures/diff_by_rating_gap.png)

| Rating farkı (rakip − ben) | Maç | Gerçek | Beklenen | Fark |
|---|---|---|---|---|
| Çok zayıf rakip (< −150) | 22 | 1,000 | 0,777 | +0,223 |
| Zayıf rakip (−150 … −50) | 187 | 0,866 | 0,616 | +0,250 |
| Eşit (−50 … +50) | 986 | 0,574 | 0,501 | +0,073 |
| Güçlü rakip (+50 … +150) | 152 | 0,194 | 0,389 | −0,195 |
| Çok güçlü rakip (> +150) | 12 | 0,250 | 0,222 | +0,028 |

Bu tablo projenin en çok düşündüren kısmı. Zayıf rakiplere karşı beklentinin çok üzerinde kazanıyorum ama kendimden 50–150 puan güçlü rakiplere karşı beklentinin belirgin altında kalıyorum. Bunun sebebi rating'in bu seviyede tam oturmamış olması olabilir, ya da blitz'de güçlü rakiplere karşı oyun stilimin değişmesi. Bunu bu veriyle kesinleştiremem.

![Gerçek skor − beklenen skor dağılımı](figures/score_minus_expected_hist.png)

### Maç sırasına göre sapma

Açıklayıcı grafikteki alt iki çizgi, her maçta son 100 maçın ortalama sapmasını gösteriyor. Çizgi sıfırın üstündeyse o anki son 100 maçta beklentinin üzerinde oynamışım, altındaysa altında.

- **2021:** Çizgi başta sıfıra yakın, sonra çoğunlukla sıfırın üstünde kalıyor. Yaklaşık 440. maç civarında sıfıra çok yakın bir dip var, sonra yükselip 780. maç civarında yaklaşık 0,17 ile tepe yapıyor ve sona doğru yaklaşık 0,10 seviyesinde bitiyor.
- **2026:** Başlangıçta çizgi belirgin şekilde sıfırın altında (en düşük yaklaşık −0,10, 30–70. maçlar arası). Yaklaşık 95. maçta sıfırı geçip yukarı çıkıyor, 300. maç civarında yaklaşık 0,16 ile tepe yapıyor, sonra tekrar düşüp sona doğru sıfıra yaklaşıyor.

Yani 2026'da beklentinin üstünde oynadığım uzun bir dönem var, ama son maçlarda bu avantaj neredeyse kayboluyor. Bunu bir "düşüş" olarak yorumlamak için veri yeterli değil, çünkü son bölümdeki maç sayısı az ve dalgalanma yüksek.

### Maçlar nasıl bitiyor?

- Kazandığım maçların çoğu teslimle (2021: 275) ya da matla (2021: 132) bitiyor.
- Kaybettiğim maçların büyük kısmı matla bitiyor (2021: 252).
- Zaman aşımıyla kazandığım maç sayısı 2021'de 106, 2026'da 36. Zaman aşımıyla kaybettiğim maçlar ise 38'den 24'e düşmüş.
- Beraberlikler 2021'de 56, 2026'da 24.

### Açılışlar

En sık oynadığım açılışlar:
- `e4 d5 exd5 Qxd5` (Scandinavian): 105 maç
- `d4 d5 Nf3 Nc6`: 87 maç
- `e4 e5 Nf3 d6`: 61 maç

Çoğunda beklentinin üzerinde skor almışım. Örneğin `d4 d5 Nf3 Nc6` ile 2021'de 0,690 gerçek skor, 0,504 beklenen skor var. Ama örneklemler küçük (15–96 maç) ve birçok açılışı karşılaştırdığım için bunları kesin yorumlamıyorum, sadece bir ipucu olarak görüyorum.

### Seri etkisi var mı?

Önceki maçı kaybettikten sonra kazanma oranım 2021'de 0,601, galibiyetten sonra 0,567. 2026'da bu oranlar 0,544 ve 0,592. Fark küçük ve anlamlı değil (p = 0,31–0,34). Yani "kaybedince toparlıyorum" ya da "kazanınca gevşiyorum" diyebileceğim bir kanıt yok.

## Sınırlılıklar

- 2022 ve 2024'te hiç maç yok, 2023 ve 2025'te de çok az. Bu analiz 5 yıllık sürekli bir gelişim ölçümü değil, iki ayrı dönemin karşılaştırması.
- PGN dosyasında hamle başına süre bilgisi yok, o yüzden zaman yönetimini analiz edemedim.
- Rating'in bu seviyede ne kadar istikrarlı olduğunu tam bilmiyorum. Dönem başlarındaki çok oynak rating değerleri beklenen skoru da etkiliyor olabilir.
- Maçlar birbirinden tamamen bağımsız olmayabilir, bu yüzden güven aralıkları biraz daha geniş olabilir.
- Açılış sonuçları küçük örneklere dayanıyor ve çoklu karşılaştırma yapıldığı için keşifsel.

## Testler

Veri hazırlama fonksiyonları için küçük birim testleri var (Elo beklenen skoru, hamle sayımı, açılış çıkarımı ve saat sıralaması):

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Dosyalar

```
data/clean_blitz_5min.csv     Anonim temizlenmiş veri (analizde 1.359 maç kullanıldı)
build_dataset.py              PGN'den CSV'ye temizleme
analyze.py                    İstatistik, hipotez sonuçları ve grafikler
results/results.json          Sayısal sonuçlar ve hipotez çıktıları
figures/                      Grafikler
tests/test_basic.py           Birim testleri
requirements.txt              Bağımlılıklar
README.md                     Bu dosya
```

## Nasıl çalıştırılır

```bash
pip install -r requirements.txt
python3 build_dataset.py data/clean_blitz_5min.csv <pgn_dosyası_1> <pgn_dosyası_2>
python3 analyze.py data/clean_blitz_5min.csv
```

Ham PGN dosyaları repoda yok, çünkü rakiplerin kullanıcı adlarını içeriyorlar. Kendi Chess.com dışa aktarımını kullanarak aynı sonuçları üretebilirsin.
