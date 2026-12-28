# Proje, müşteri deneyimi ve kabul koşulları

[Ortak ölçütleri](TURKEY_PAYMENT_INTEGRATION_CHECKLIST.md) seçilen ürüne göre uygula. Buradaki alanlar olası inceleme sorularıdır; rapora yalnızca hedef projenin kanıtıyla desteklenen, karar veya teyit gerektiren maddeleri taşı. [Rapor rehberi](AUDIT_REPORT_GUIDE.md) mevcut durum, etki, karar, öneri ve etkilenen alanları tanımlar.

## Gerçekte ne satılıyor?

Satıcı ve fatura düzenleyeni, B2B/B2C amacı, ülke/mağaza, ürünün nerede tüketildiğini ve satış kanalını belirle. Ürün, kredi paketi, süreli erişim, sabit dönemli abonelik ve otomatik yenileme ifadelerini birlikte oku. Fiyat sayfasındaki “aylık” ifadesinden kendiliğinden yenileme sonucu çıkarma; teklif, checkout ve sözleşmedeki karşılıklarını karşılaştır.

Müşterinin keşif → paket karşılaştırma → kayıt/giriş → ödeme öncesi bilgilendirme → ödeme/doğrulama → hizmete erişim → yenileme/iptal/iade yolunu incele. Kullanıcı girişi veya sağlayıcı ekranı erişimi yoksa yalnızca görülen adımları değerlendir. Masaüstü/mobil yerleşim, dil, para birimi, hata sonrası geri dönüş ve destek rotası karar gerektirebilir; gözlenmiş erişilebilirlik hatalarını kod bölümüne yönlendir.

## Fiyat, paket ve vaatler

Kullanıcıya gösterilen toplam tutar, vergi/ek ücret, dönem, kota ve teslim/aktivasyon süresini karşılaştır. Deneme, indirim sonrası fiyat, kullanılmayan kredi, süre sonu, yükseltme/düşürme ve eski müşteriye fiyat değişikliği için ilan edilmiş kuralları bul. Belirsiz davranışa kendin ticari kural atama. Çelişki varsa iki somut metni ve URL veya kaynak konumunu yan yana göster.

İlk ücretli gün, otomatik tahsilatın kapsamı, yenileme sıklığı, iptal sonrası son tahsilat ve hizmet bitişi müşterinin kararını etkiler. Ödeme yöntemi güncellemesi, başarısız yenileme, askıya alma ve destekle çözüm için ürün sahibinin belirlemesi gereken davranışı açık soruya indir: kimin hangi onayı, hangi ekrana/kurala dayanarak vermesi gerekiyor?

## Sözleşme ve Türkiye kapsamı

Satıcı kimliği, iletişim, ön bilgilendirme, satış/hizmet koşulları, fesih/cayma ve iade hükümlerinin mevcut teklifle tutarlılığını incele. Dijital ürün etiketi sınırsız “iade yok” sonucunu vermez. Belirli süreli sözleşme yenilemesi, gelecekteki kart tahsilatının durması ve geçmiş ödemenin iadesi farklı sonuçlardır. Geçerli metin ve istisnalar için [resmi mevzuat kaynaklarını](REGULATORY_SOURCES.md) yenile; bağlayıcı sözleşmeyi kullanıcı adına yeniden yazma.

KVKK aydınlatma, gerekiyorsa amaç bazlı açık rıza, ödeme talimatı ve pazarlama tercihinin işlevlerini ayır. Gerçek veri akışı, alıcılar, hukuki sebep, saklama ve yurt dışı aktarım değerlendirmesi olmadan herkese tek bir KVKK onay kutusu zorunlu kılma. Hukuki sebep kararı belirsizse veri sorumlusu/hukuk incelemesine somut veri akışıyla yönlendir.

ETBİS kayıt/bildirim kapsamını işyerinin rolü ve kanalları üzerinden değerlendir; kayıt belgesi erişilemediğinde kayıt yapılmadı deme. ETBİS, güven damgası, sağlayıcı logosu ve üye işyeri onayı birbirini yerine geçmez. Eski bir rehberden QR kod gösterme zorunluluğu üretme.

Mobil mağazadan dağıtım varsa gerçek ürün, tüketim yeri, storefront ve program katılımını kontrol et. Web POS onayı uygulama içi dijital satış izni değildir. Başka ülkenin istisnasını Türkiye'ye taşıma.

## Sağlayıcının itiraz edebileceği durumlar

Önce varsa işyerine verilmiş ret/eksik belge yanıtını oku. Yanıt yoksa kesin ret nedeni atfetme; aşağıdaki gibi proje kanıtına dayanan riskleri ilgili sağlayıcıdan teyit edilecek konu olarak yaz:

- Başvurulan ürün tek seferlik POS iken teklif otomatik yenileme vaat ediyor; doğru ürün ve recurring/Non-3D/kart saklama izninin kapsamı teyit edilmeli.
- Satış veya hizmetin teslimi incelemeye açık değil; sağlayıcının gereken demo/erişim ve teslim kanıtı açıklığa kavuşturulmalı.
- Satıcı, başvuran, fatura düzenleyen, sözleşme tarafı ve tahsilat hesabı farklı görünüyor; kabul edilen ticari yapı ve yetkili taraf doğrulanmalı.
- Kart/operatör tipi, para birimi, tutar veya satış kategorisi seçilen ürünün kapsamıyla uyuşmuyor; desteklenen yöntem ve ilan edilecek kapsam seçilmeli.
- İade/iptal vaadi, müşteri itirazlarının ele alınması veya teslim kanıtı belirsiz; destek, finans ve ürün sahibinin sorumlulukları belirlenmeli.

Bunların her biri ancak projenin somut durumu gösterildiğinde rapora girebilir. Logoyu görmek, SDK bulmak, API anahtarı verilmesi veya tek başarılı tahsilat recurring onayı değildir. TCMB kaydı da işyerine verilmiş ürün izni değildir. Banka, ödeme/e-para kuruluşu ve teknik geçit rollerini ayrı tut; lisans/izin güncelliğini doğru tüzel kişi ve hizmet kapsamıyla doğrula.

İlgili ürünün güncel başvuru belgesi, logo/marka paketi, IP şartı, risk değerlendirmesi ve sözleşme koşulunu [sağlayıcı kataloğundan](PROVIDER_SOURCES.md) başlayarak doğrula. Tüm sağlayıcılara ortak evrak veya logo listesi dayatma. Sağlayıcıya sorulacak soruda hesap/ürün ve gereken kabiliyeti belirt; secret isteme.

## Müşteri itirazı ve başarısız ödeme

Beklenmedik yenileme, farklı çekilen tutar, çift ödeme görünümü, teslim edilmediği ileri sürülen hizmet, iptal sonrası tahsilat ve tanınmayan satıcı adı için yayımlanan vaat ile elde tutulması gereken işlem/teslim/onay kaydını karşılaştır. Bunları gerçekleşmiş olay diye yazma; projede eksik veya çelişkili bir akış varsa hangi müşteri itirazının çözümsüz kalacağını açıkla.

Kart reddi, yetersiz bakiye, 3DS'nin yarıda bırakılması, desteklenmeyen kart/operatör, geciken sonuç ve kullanıcının yeniden denemesi için müşterinin ne göreceği ile ödemenin kesin durumu ayrılmalıdır. Teknik yol yanlışsa kod maddesine, bildirim, bekleme, alternatif yöntem veya destek kararı belirsizse proje maddesine yönlendir. Kullanıcıyı tekrar tahsilata yönlendiren bir öneri vermeden önce önceki ödemenin sonucu belirlenmelidir.

## Tahsilat operasyonu

Komisyon, valör, bloke/rezerv, limit, iade ve chargeback koşullarındaki bilinmeyenleri finans sahibine yönlendir. Tahsilat makbuzunu vergi faturası sayma. Mutabakat, sonuçsuz işlem, kaçırılmış yenileme, müşteri bildirimi, hizmet hakkı ve gerektiğinde otomatik tahsilatları durdurma işinin sahibini netleştir.

“Teknik doküman mevcut”, “hesapta izin açık”, “sandbox senaryosu geçti”, “canlı sürüm dağıtıldı” ve “gerçek yenileme gerçekleşti” farklı teyitlerdir. Gereken kaydı ve sorumlu tarafı yaz. Bu kayıtların verilmemiş olması tek başına kod işi değildir.
