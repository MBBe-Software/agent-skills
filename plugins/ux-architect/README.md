# UX Architect

`ux-architect`, web, mobil ve masaüstü ürünlerin arayüzünü 116 kurallık bir UX Anayasası'na göre denetler, bulguları kök nedeninden düzeltir ve yeni ekranları koddan önce tasarlar. Her kural, neden var olduğunu ve hangi tür kanıtla karara bağlanabileceğini kendi içinde taşır. Bulgular, kapsam kaydı, düzeltme geçmişi ve tasarım belgeleri projenin içindeki `.ui_audit/` klasöründe tutulur.

## Skill'ler

| Skill | Ne yapar | Neyi değiştirir |
| --- | --- | --- |
| `ux-audit` | Ekran envanterini çıkarır, çalışan üründen, ekran görüntülerinden ve koddan kanıt toplar, bulguları ve neyin incelenip neyin incelenemediğini kaydeder. | Yalnızca `.ui_audit/` |
| `ux-fix` | Açık bulguları öncelik sırasıyla kök nedeninden düzeltir, her düzeltmeyi doğrular, kanıtını kaydeder ve commit eder. | Ürün kodu, `.ui_audit/`, git commit'leri (push yok) |
| `ux-design` | Ekran veya akış için koddan önce somut bir ekran sözleşmesi ve bileşen planı yazar. | `.ui_audit/05_Design/` |
| `ux-core` | Ortak temel: kurallar, uygulama ölçütleri ve `.ui_audit/` klasörünü yöneten `ux_vault.py`. Diğer üçü bunu kullanır. | `.ui_audit/` |

Skill'ler birlikte kurulur; `ux-audit`, `ux-fix` ve `ux-design`, yanlarındaki `ux-core` dizinine bağımlıdır. Tek bir skill'i kopyalayarak kuruyorsanız `ux-core`'u da aynı dizine kopyalayın.

## Kurulum

Claude Code:

```text
/plugin marketplace add MBBe-Software/agent-skills
/plugin install ux-architect@mbbe-agent-skills
```

Codex:

```bash
codex plugin marketplace add MBBe-Software/agent-skills
codex plugin add ux-architect@mbbe-agent-skills
```

Antigravity ve Gemini CLI, erişiminiz olan repo klonundan:

```bash
gh repo clone MBBe-Software/agent-skills && cd agent-skills
agy plugin install ./plugins/ux-architect          # Antigravity
gemini extensions install ./plugins/ux-architect   # Gemini CLI
```

Muse Code:

```bash
muse plugins marketplace add mbbe-agent-skills MBBe-Software/agent-skills
muse plugins install ux-architect@mbbe-agent-skills
```

Önkoşul: Python 3.10+ (yalnızca standart kütüphane). Canlı ve görsel kanıt için ortamda ürünü çalıştırıp görüntüleyebilecek bir araç (tarayıcı otomasyonu, simülatör veya bağlı cihaz) gerekir; yoksa denetim yalnızca kodla karara bağlanabilen kurallarla sınırlı kalır ve rapor bunu söyler.

## Kullanım

```text
Bu ürünün UX/UI denetimini yap, bulguları .ui_audit'e kaydet.
.ui_audit'teki açık P0 ve P1 bulgularını düzelt; her birini doğrula ve commit et.
Rezervasyon iptal ekranını kodlamadan önce tasarla.
```

Claude Code'da `/ux-architect:ux-audit`, Codex'te `$ux-audit` biçiminde de çağrılabilir.

## Projeye özel kurallar ve belgeler

Her proje için `.ui_audit/PROJECT.md` oluşturulur. Kullanıcılar, platformlar, arayüzün nasıl çalıştırılacağı, tasarımı yöneten belgeler (marka kılavuzu, erişilebilirlik politikası, başka yerde duran tasarım sözleşmesi), anayasadan sapılan kurallar ve nedenleri, projeye özgü ek kurallar (`PRJ-001`…) burada durur. Skill'ler her çalışmada önce bu dosyayı okur ve içeriği anayasanın önüne koyar.

Tasarım belgeleri de aynı klasördedir: `.ui_audit/05_Design/DESIGN.md`, `COMPONENTS.md` ve `screens/<ekran>.md`. Proje bu belgeleri başka bir yerde tutuyorsa taşınmaz; `PROJECT.md` oradaki konumu gösterir.

## `.ui_audit/` klasörü

```text
.ui_audit/
├── PROJECT.md                 proje profili, referans belgeler, kural uyarlamaları, proje kuralları
├── 00_Home.md, 00_Mindmap.*   özet, öncelik kuyruğu, Obsidian canvas ve mindmap
├── 01_Inventory/              ekran envanteri
├── 02_Issues/                 bulgular (kanıt, etki, öneri, ekran görüntüsü)
├── 03_Tracker/                çözüm panosu, düzeltme günlüğü, kapsam kaydı
├── 04_Rules_And_Divisions/    kural bölümleri ve bağlı bulgular
├── 05_Design/                 tasarım sözleşmesi, bileşen kataloğu, ekran sözleşmeleri
├── 06_Evidence/               bulguların atıf yaptığı ekran görüntüleri
└── .state/audit_state.json    üretilen notların tek kaynağı
```

Klasör Obsidian'da vault olarak açılabilir. `00_`–`04_` altındaki notlar `ux_vault.py` tarafından üretilir ve elle düzenlenmez; `PROJECT.md`, `05_Design/` ve `06_Evidence/` elle yazılır ve araç bunlara dokunmaz. Klasör varsayılan olarak repoyla birlikte sürümlenir; yalnızca yerelde kalması için `init --gitignore` kullanılır.

## Kurallar

Kurallar beş bölümde, `skills/ux-core/references/rules/` altındadır; uygulama ölçütleri (öncelik sırası, ödünleşim sırası, yanlış bulguyu önleyen üç kural, önem ve kanıt düzeyleri) `skills/ux-core/references/constitution.md` içindedir. Kural dosyaları tek kaynaktır; katalog onlardan üretilir:

```bash
python3 plugins/ux-architect/skills/ux-core/scripts/build_catalog.py
python3 -m unittest tests.test_ux_architect -v
```

Kapsam: ekran tabanlı arayüzler. Komut satırı araçları, sesli arayüzler ve oyunlar için kuralların yalnızca bir kısmı geçerlidir.

Sürüm **2.0.0**. Değişiklikler [CHANGELOG.md](CHANGELOG.md) içindedir.
