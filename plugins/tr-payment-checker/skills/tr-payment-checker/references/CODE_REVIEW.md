# Kod ve yapılandırma incelemesi

Bu referansı hedef projenin ödeme koduna uygula. Raporlama eşiği ve madde şablonu [rapor rehberindedir](AUDIT_REPORT_GUIDE.md). Aşağıdaki inceleme alanları bulgu listesi değildir; her iddia için ulaşılabilir uygulama yolu gerekir.

## Sağlayıcıya giden gerçek yol

Bağımlılık kaydı, runtime yapılandırması, feature flag, ödeme rotası, adapter ve kullanılan endpoint'i birlikte izle. Yüklü SDK, görünen logo veya örnek `.env` aktif sağlayıcıyı kanıtlamaz. Demo/sandbox dalı ile canlı dala erişim koşullarını ayır. Paket ya da kredi satın almak tek başına otomatik yenileme değildir.

Kaynak okumasında commit ve dosya/satır veya sembolü kaydet. Dağıtım manifesti, ortam değişkeninin adı ve runtime değerin kaynağı yararlıdır; gizli değeri isteme veya yayımlama. Canlı sitenin başka davranması, aynı revizyonun dağıtıldığı gösterilmeden yanlış deploy/cache/config teşhisi değildir.

## Tahsilat, sonuç ve hizmet hakkı

İstemciden gelen paket, tutar, para birimi, kullanıcı ve sipariş alanlarının hangi sunucu kaydıyla doğrulandığını izle. Değiştirilmiş fiyat, başka kullanıcıya ait sipariş ve devre dışı paket senaryolarında erişilebilir yolu incele. Fiyatın dönemlik mi toplam mı olduğu, TL/kuruş dönüşümü, vergi ve yuvarlama seçilen ürünün sözleşmesine bağlıdır.

Başlatma → müşteri doğrulaması → sağlayıcı sonucu → kalıcı ödeme kaydı → kredi/hizmet teslimi zincirinde güvenilir sonucu belirle. Başarılı redirect, checkout tokenı, oluşturulmuş plan veya kart kaydı tahsilat kanıtı değildir. Sonuç tutarını, para birimini, işyerini, sipariş/müşteri/abonelik bağını ve ilgili işlem kimliğini kontrol et. Yalnızca request alanlarını okumakla yetinme; kayıt yazımını ve yan etkileri de izle.

Callback/webhook kullanılıyorsa sağlayıcının ilgili ürününe ait güncel imza/hash algoritması, imzalanan alan/ham gövde, secret kaynağı ve doğrulama başarısızlığındaki yol belirleyicidir. İmzalı bir mesajın doğru kullanıcı ve siparişle eşleşmesi ayrı kontroldür. İmza olmayan kanallarda doğrulanmış sorgu veya sonuç dosyası gibi güvenilir mekanizmayı değerlendir; kendi imza standardını zorunlu kılma.

Aynı bildirimin tekrarı, eşzamanlı teslim ve sırası değişmiş sonuçların kayıt, kredi ve fatura etkisini incele. Önce var mı diye bakıp ardından yazmak tek başına eşzamanlı güvence değildir; benzersiz kısıt, işlem, kilit veya eşdeğer kontrolü bütün yol boyunca değerlendir. Idempotency anahtarının bulunması da sağlayıcının onu uyguladığını kanıtlamaz.

## Yenileme, belirsiz sonuç ve iptal

Bu alanı yalnızca gerçek tekrarlayan tahsilat modeline uygula. Vade ve retry sahibini belirle: uygulama, sağlayıcı, banka dosyası veya operatör. İki bağımsız zamanlayıcının aynı dönemi tahsil edebilmesi, aynı alacağın farklı POS'a yönlendirilmesi ve dosyanın tekrar yüklenmesi için ortak işlem kimliğini izle.

Timeout sonrası önceki tahsilatın sonucu bilinmeden yeni ödeme başlatan erişilebilir bir yol var mı? “Hata” yanıtı ile kesin ret farklıdır. Sonuç sorgusu/uzlaştırma, tekrar gönderim ve hizmet tesliminin atomikliği aynı olayı iki kez üretmemelidir. Testi gerçek sağlayıcıya yeniden ödeme göndererek kurma; yerel stub veya yetkili sandbox kullan.

İlk tahsilat, deneme sonu, ay sonu/Şubat, saat dilimi, dönem adedi ve plan bitişini uygulanabilir kurala göre değerlendir. Retry sayısı, aralığı ve erişim askıya alma kuralı kararlaştırılmamışsa [proje incelemesine](PROJECT_REVIEW.md) aktar. Tanımlı kuralın yanlış kodlanması geliştirme işidir.

İptal isteğinin kalıcı kaydı, zamanlayıcı durdurma, bekleyen retry'lar ve varsa dış planın kapanmasını izle. İptalle aynı anda başlayan tahsilat, yeniden açma ve geç gelen sonuçlar için mevcut davranışı belirle. İade, gelecekteki ödemeyi durdurma, kart silme ve hizmet bitişini ayrı durumlar olarak değerlendir. Sağlayıcının desteklemediği işleme sahte başarı dönmekle, desteklenmeyen işlemi açıkça reddetmek aynı kusur değildir.

## Veri, erişim ve görünür hata

Kart alanlarının form/iframe/redirect, sunucu, log, hata izleme, cache, dosya ve yedek yollarını incele. CVV'nin yetkilendirme sonrası tutulması için müşteri rızasını istisna sayma. Hosted checkout kullanımı tek başına PCI doğrulaması değildir; kapsam belgesi dış teyittir. Token türünü ayır: API erişim tokenı, checkout tokenı ve kayıtlı kart referansı farklıdır.

Sipariş/abonelik sorgulama, iptal, iade ve admin işlemlerinde kimlik ve yetkiyi gerçek endpoint düzeyinde izle. Secret'ın istemci bundle'ına veya takip edilen yapılandırmaya taşındığı kanıtlanırsa değeri rapora kopyalamadan dosya/sembol belirt; yetkili sızıntı giderme ve anahtar yenileme gereksinimini ayır.

Kırık sözleşme bağlantısı, hatalı buton hedefi, klavye ile tamamlanamayan ödeme adımı, backend hatasının başarı gibi gösterilmesi veya geri dönüşte kaybolan sipariş bağı için somut ekran/rota ve uygulama izini ver. Metnin ticari anlamının değiştirilmesi gerekiyorsa ilgili proje kararına bağla.

## Doğrulamanın sınırı

Her taslağı kanıt türüyle destekle: gözlenen canlı davranış, yerel test, sandbox testi veya kesin statik iz. En küçük anlamlı yeniden üretimi ve sonucu yaz; yalnızca yazılmış test dosyasını çalışmış test sayma. İzole fixture ile ölçülen etkiyi üretimde gerçekleşmiş zarar diye sunma. Erişilemeyen hesap, eksik dağıtım kaydı veya boş kaynak araması kod kusuru değildir.
