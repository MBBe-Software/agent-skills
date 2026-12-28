# Skill bakımı ve kaynak kaydı

Bu dosya skill'i geliştiren kişi içindir; normal ödeme denetiminde yüklenmez. Platform belgeleri ödeme mevzuatı veya sağlayıcı onay koşulu için kaynak değildir.

## Yazarlık dayanakları

OpenAI'ın skill yazma ve prompt rehberlerinden kullanılan tasarım kararları: dar tetikleyici açıklama; kısa giriş ve koşula göre açılan referanslar; deterministik araç gerekmiyorsa talimat tabanlı skill; tanımlı sonuç ve yetki sınırları; görevle orantılı doğrulama; yetkilendirilmiş işi tamamlamadan durmama. Model/API geçiş talimatları ödeme denetiminin çalışma zamanı bağımlılığı değildir.

## Platform paketlemesi

- [ChatGPT Skills & Plugins](https://learn.chatgpt.com/docs/skills-and-plugins) ve [Build skills](https://learn.chatgpt.com/docs/build-skills): `SKILL.md`, kısa `name`/`description`, koşullu referans yükleme ve isteğe bağlı `agents/openai.yaml`.
- [OpenAI plugin paketlemesi](https://developers.openai.com/plugins/build/plugins): `.codex-plugin/plugin.json` desteklenen uyumluluk yoludur; `skills` yolu plugin kökünden çözülür. Portable kök manifest yeni bir seçenek olsa da bu repo Antigravity kök manifestini ve Codex uyumluluk manifestini ayrı tutar.
- [Claude Code plugins](https://code.claude.com/docs/en/plugins) ve [manifest referansı](https://code.claude.com/docs/en/plugins-reference): `.claude-plugin/plugin.json`, plugin kökündeki `skills/`, plugin namespace'i ve yerel manifest doğrulama. İstenen `/docs/en/plugins/overview` adresi bu okumada alınamadığından resmi `/docs/en/plugins` kullanıldı.
- [Antigravity plugins](https://antigravity.google/docs/plugins) ve [CLI features](https://www.antigravity.google/docs/cli/features): kök `plugin.json`, ortak `skills/` ve yerel dizinden kurulum. Kök manifest yalnızca `name` ve `description` taşır; şemada gösterilmeyen bir `version` alanı eklenmez.

Claude/Codex ve mevcut repo sözleşmesi için eklenen Muse manifestleri aynı sürümü taşır. Antigravity paket sürümü sürüm notu ve Git revizyonuyla izlenir. Yeni katalog girdisi nedeniyle marketplace metadata sürümü `1.2.0` → `1.3.0` olur; değişmeyen plugin'ler yeniden sürümlenmez.

## Kaynak güncelliği ve kapsama sınırı

Çalışma notu erişim tarihi: **2026-10-21**. Yukarıdaki resmi platform belgeleri bu tarihte okundu. Bazı belge adreslerinde önbellek/çıkarma farkları vardı; uygulanmış manifestler repo sözleşmesinin desteklediği asgari alanları kullanır. İstemci çalıştırma doğrulaması, belge veya JSON kontrolüyle eşdeğer değildir.

Dört ödeme referansının araştırma tabanı **2026-10-19** tarihli kullanıcı paketidir. Paketleme tarihi bunların 26 sağlayıcısını veya mevzuatını yeniden doğrulamaz. Her denetim seçilen sağlayıcı/ürün ve ilgili resmi gereklilikleri yeniden kontrol eder. TCMB, KVKK, ETBİS, tüketici kuralları, PCI ve mağaza politikaları için bu sınır korunur.

[Kaynak bütünlüğü kaydı](SOURCE_MANIFEST.json) dört özgün dosyanın SHA-256 değerlerini içerir. Bu değerler kopyanın bütünlüğünü gösterir; içeriğin güncelliğini, resmi onayı veya hukuki yeterliliği göstermez.

## Doğrulama

Depo kökünden `python3 -m unittest discover -s tests -p 'test_tr_payment_checker.py' -v` paket yollarını, manifest/katalog sürümlerini, referans bütünlüğünü ve tek başına skill kurulumunu kontrol eder. Bu testler modelin karar kalitesini veya istemcinin paketi yüklemesini doğrulamaz.

[Değerlendirme senaryoları](../evals/cases.json) yanlış pozitifler, yönlendirme, yetki ve iki bölümlü çıktı için girdiler/beklenen davranış içerir; çalıştırılmış test sonuçları değildir. Her desteklenen istemcide temiz kurulumda uygun senaryoları çalıştırıp gerçek çıktı ve sonucu ayrı kaydet. Otomatik tetiklenme, referans çözümü ve issue taslağı kalitesini ayrı değerlendir. Gerçek tahsilat ya da müşteri verisiyle deneme yapma.
