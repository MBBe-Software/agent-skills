# Kod sınıflandırma örnekleri

Bu parçalar anlatım için yazılmış kurgusal örneklerdir; gerçek bir projeden alınmamıştır. Hedef projenin bulgusu veya kanıtı olarak kullanılmaz.

## Canlı ortama kapalı bir yolu yanlış sınıflandırmama

```csharp
if (settings.Environment != "sandbox")
{
    return Result.Failure("live_buyer_details_required");
}

var buyer = SampleBuyer.Default;
```

Kontrolden sonraki örnek alıcı, tek başına canlıda sahte alıcı bilgisi gönderildiğini kanıtlamaz. Bu kontrol, yöntemin sandbox dışındaki başlatmayı reddettiğini gösterir. Canlı sitenin bu adaptörü kullandığını veya bu revizyonun dağıtıldığını göstermez. Etkin adaptör ve satış vaadi ayrıca incelenir.

## Kabiliyet ile uçtan uca davranışı ayırma

```csharp
public bool CanRefund => false;
```

Bu satır “müşterinin iade hakkı yoktur” demek değildir. Kullanıcı arayüzü, işlem yönlendirme, sağlayıcının gerçek kabiliyeti ve operasyonel iade yolu birlikte incelenmeden kırık endpoint veya hukuka aykırı politika sonucu çıkarılmaz.

## Sonuç verisini finansal doğrulamaya bağlama

```csharp
public sealed record PaymentResult(string OrderId, string Status, decimal PaidAmount, string Currency);
```

Alanların tanımlı olması, ödeme kesinleştirilirken doğrulandıklarını ispatlamaz. Tüketici metodu ve kalıcı kayıt yolu okunmalıdır. Bu örnek bir kusur bildirimi değildir.
