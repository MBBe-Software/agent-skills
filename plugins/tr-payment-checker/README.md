# Türkiye Ödeme Denetimi

`tr-payment-checker`, canlı siteyi ve kaynak depoyu birlikte inceleyerek Türkiye ödeme entegrasyonu ve abonelik eksiklerini iki grupta raporlar: doğrulanmış kod sorunları ve proje yöneticisinin karar/teyit vermesi gereken konular.

## Kurulum ve kullanım

Codex:

```bash
codex plugin marketplace add MBBe-Software/agent-skills
codex plugin add tr-payment-checker@mbbe-agent-skills
```

Yeni konuşmada `$tr-payment-checker` ile site ve repo adreslerini verin.

Claude Code:

```text
/plugin marketplace add MBBe-Software/agent-skills
/plugin install tr-payment-checker@mbbe-agent-skills
/tr-payment-checker:tr-payment-checker
```

Antigravity, repo klonundan:

```bash
agy plugin install ./plugins/tr-payment-checker
```

Kurulu skill'i seçip aynı isteği verin. İstemcinin plugin kurulumu yoksa repo kökünden `python3 scripts/install_skill.py tr-payment-checker --destination /path/to/project/.agents/skills` çalıştırın; Claude için `.claude/skills` kullanın. Plugin ve kopya kurulumunu aynı istemcide birleştirmeyin.

Örnek istek:

```text
tr-payment-checker: https://example.com canlı sitesini ve
https://github.com/example/product deposunu Türkiye ödeme entegrasyonu
ve abonelik onayı açısından incele. Kod kusurlarını proje kararlarından ayır.
```

İstemcide siteyi okumaya ve depoya erişmeye yarayan araçlar gerekir; private repo erişimi kurulumla verilmez. Skill yeni hesap, credential veya zorunlu MCP sunucusu tanımlamaz. Araç/erişim yoksa bulgu kapsamı belirtilir. Üç platform aynı `skills/tr-payment-checker` dizinini kullanır; repo uyumluluğu için Muse manifesti de bulunur.

## İçerik

[SKILL.md](skills/tr-payment-checker/SKILL.md) giriş noktasıdır. Ayrıntılar seçilen konuya göre açılır: [kod](skills/tr-payment-checker/references/CODE_REVIEW.md), [proje](skills/tr-payment-checker/references/PROJECT_REVIEW.md), [rapor](skills/tr-payment-checker/references/AUDIT_REPORT_GUIDE.md), [sağlayıcılar](skills/tr-payment-checker/references/PROVIDER_SOURCES.md), [mevzuat](skills/tr-payment-checker/references/REGULATORY_SOURCES.md) ve [kod sınıflandırma örnekleri](skills/tr-payment-checker/references/CODE_EXAMPLES.md).

Tahsilat doğrulama, tutar/para birimi, kimlik/erişim, tekrar işleme, belirsiz sonuç, yenileme ve iptal teknik kapsamı oluşturur. Kullanıcı yolculuğu, paket/fiyat, sözleşme, KVKK/ETBİS uygulanabilirliği, sağlayıcı ürün izni ve başvuru itirazları proje kapsamında değerlendirilir. Marka ve genel POS onayı seçilen ürünün izni sayılmaz; depo revizyonu canlı sürüm varsayılmaz.

Denetim issue taslağı üretir. Ürün kodu değişikliği, issue/PR yayını, dağıtım veya gerçek tahsilat/iade için ayrı kullanıcı yetkisi gerekir. Kaynakların güncelliği ve doğrulama kapsamı [bakım notlarında](skills/tr-payment-checker/references/MAINTAINING.md), sürüm geçmişi [CHANGELOG.md](CHANGELOG.md) içindedir.
