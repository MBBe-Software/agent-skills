# MBBe Agent Skills

Shared skills and plugins for Codex, Claude Code, Antigravity, OpenCode and Muse Code. The catalog below is in Turkish; for the UI/UX review and design skills, see the [English guide](plugins/ui-ux/README.md).

Codex, Claude Code ve Antigravity uyumlu yardımcı skill kataloğu. Skill içeriği tek yerde tutulur; istemciye özel manifestler aynı içeriği paketler. Yeni yardımcı skill'ler ayrı plugin dizinleriyle eklenebilir.

Plugin kurulumu ek GitHub yetkisi vermez, otomatik temizlik veya zamanlanmış görev başlatmaz.

## Katalog

| Plugin / skill | Amaç | Sürüm |
| --- | --- | --- |
| `github-maintenance` | GitHub maliyet/storage denetimi, yetkilendirilmiş Actions artifact/cache temizliği, doğrulama ve kalıcı CI iyileştirmeleri | 1.0.3 |
| `tr-payment-checker` | Canlı site ve depoda Türkiye ödeme/abonelik denetimi; kod kusurları ile proje kararlarını ayırma | 1.0.1 |
| `pw` (`pw:progress-watch`) | Delege işler, GitHub PR/CI ve backlog ilerlemesi için periyodik Türkçe ilerleme tablosu; bir önceki rapora göre delta, raporu bağımsız sub-agent üretir | 1.0.0 |
| `ux-architect` (`ux-audit`, `ux-fix`, `ux-design`, `ux-core`) | Web, mobil ve masaüstü arayüzlerde kanıta dayalı UX/UI denetimi, doğrulanmış düzeltme ve koddan önce ekran sözleşmesi; her kuralı nedeniyle açıklayan 116 kurallık UX Anayasası ve proje içi `.ui_audit/` kaydı | 2.0.0 |
| `ui-ux` (`ui-ux-auditor`, `ui-ux-designer`, `ui-ux-interview`, `ui-ux-prototyper`) | Sınırları belli ekran ve akışlarda kanıtlı UI/UX denetimi, tasarımı, kullanıcıya sorarak düzeltme ve n seçenekli HTML prototip; projeye özel kurallar projedeki profilde tutulur, iş insan onayıyla biter | 1.2.0 |

Delegasyon skill'leri (`dlg`) bu repodan kaldırıldı; güncel sürüm: [mbilalbenli/delegation-skills](https://github.com/mbilalbenli/delegation-skills).

## Bu repoyu geliştirmek

Repo geliştirme skill'i [marketplace-maintainer](.agents/skills/marketplace-maintainer/SKILL.md), yeni skill'leri ekleme, düzenleme ve paketleme çalışmalarını yönlendirir. Codex'te `$marketplace-maintainer`, Claude Code'da `/marketplace-maintainer` ile çağrılabilir. Bu skill repo-local'dir; dağıtılan plugin kataloğundan ayrıdır.

Tek kaynak `.agents/skills/` dizinidir. `.claude/skills → ../.agents/skills` göreli symlink'i Git'te takip edilir; iki istemci aynı dosyaları görür. Symlink desteği açık bir checkout kullanın. Windows'ta Git symlink'i sıradan metin dosyası olarak açarsa bu paylaşım çalışmaz; symlink destekli checkout gerekir. Kopya bir Claude skill dizini oluşturarak kaynakları ayırmayın.

## Kurulum

### Codex

Terminalde:

```bash
codex plugin marketplace add MBBe-Software/agent-skills
codex plugin add github-maintenance@mbbe-agent-skills
codex plugin add tr-payment-checker@mbbe-agent-skills
codex plugin add ux-architect@mbbe-agent-skills
codex plugin add ui-ux@mbbe-agent-skills
codex plugin add pw@mbbe-agent-skills
```

Yeni konuşmada `$github-maintenance` vb. ile çağırın. Marketplace kaydı `.agents/plugins/marketplace.json` içindedir.

### Claude Code

Claude Code içinde:

```text
/plugin marketplace add MBBe-Software/agent-skills
/plugin install github-maintenance@mbbe-agent-skills
/plugin install tr-payment-checker@mbbe-agent-skills
/plugin install pw@mbbe-agent-skills
/plugin install ux-architect@mbbe-agent-skills
/plugin install ui-ux@mbbe-agent-skills
```

Skill'leri `/github-maintenance:github-maintenance`, `/pw:progress-watch` vb. ile çağırın. Marketplace kaydı `.claude-plugin/marketplace.json` içindedir.

### Muse Code

Terminalde:

```bash
muse plugins marketplace add mbbe-agent-skills MBBe-Software/agent-skills
muse plugins list --available
muse plugins install github-maintenance@mbbe-agent-skills
muse plugins install ux-architect@mbbe-agent-skills
muse plugins install ui-ux@mbbe-agent-skills
```

Muse repo'yu klonlar ve katalog olarak `.claude-plugin/marketplace.json` dosyasını okur. Her plugin'in Muse manifesti `plugins/<plugin>/.muse-plugin/plugin.json` içindedir; Muse bunu Claude/Codex manifestlerine tercih eder. Repo güncellenince `muse plugins marketplace update mbbe-agent-skills` ve ardından `muse plugins update <plugin>` çalıştırın. Skill'ler `plugin:github-maintenance:github-maintenance` gibi kimliklerle görünür (`muse skills list`).

### Antigravity

```bash
git clone https://github.com/MBBe-Software/agent-skills
cd agent-skills
agy plugin install ./plugins/github-maintenance
agy plugin install ./plugins/tr-payment-checker
agy plugin install ./plugins/ux-architect
agy plugin install ./plugins/ui-ux
agy plugin install ./plugins/pw
```

CLI olmayan yüzeylerde aynı yerel plugin dizinini Customizations/plugin yükleme ekranından seçin veya aşağıdaki skill kopyalama yolunu kullanın. Antigravity plugin manifesti `plugins/github-maintenance/plugin.json` içindedir. Bu repo bir katalog ve yerel plugin kaynağıdır; Google'ın küratörlü Marketplace'inde yayımlandığı iddia edilmez. Özel katalog ekleme desteği olmayan sürümlerde yerel kurulum kullanılır.

### Plugin desteklemeyen istemciler / proje kapsamı

Repo klonlandıktan sonra yalnızca seçilen skill'i kopyalayabilirsiniz:

```bash
# Codex / Antigravity proje kapsamı
python3 scripts/install_skill.py github-maintenance --destination /path/to/project/.agents/skills
# Claude Code proje kapsamı
python3 scripts/install_skill.py github-maintenance --destination /path/to/project/.claude/skills
```

Araç mevcut skill'in üzerine yazmaz. Global kurulum için `--destination` ile istemcinizin resmi skill dizinini belirtin. Plugin ve kopya yöntemlerini aynı istemcide birlikte kullanmayın; çift yükleme oluşabilir. Güncellemede mevcut kurulumun plugin güncelleme mekanizmasını kullanın; elle kopyada yerel değişiklikleri koruyarak karşılaştırın.

## UI/UX inceleme ve düzeltme

[ui-ux](plugins/ui-ux/README.md) belirli bir ekran veya akışı denetler, prototipler, tasarlar ve düzeltir. OpenCode kurulumu da plugin belgesindedir. Dört skill birbirine bağlıdır; kopyalayarak kuruyorsanız hepsini aynı dizine kopyalayın.

## UX denetimi ve tasarımı

[ux-architect](plugins/ux-architect/README.md) dört skill'i birlikte kurar: `ux-audit` denetler ve kaydeder, `ux-fix` bulguları düzeltip doğrular, `ux-design` koddan önce ekran sözleşmesi yazar, `ux-core` kuralları ve `.ui_audit/` aracını taşır. Skill'ler `ux-core`'a bağımlıdır; tek skill kopyalarken `ux-core`'u da kopyalayın. Gemini CLI için repo klonundan `gemini extensions install ./plugins/ux-architect` kullanılır. Projeye özel kurallar ve tasarım belgeleri hedef projenin `.ui_audit/` klasöründe tutulur.

## Türkiye ödeme denetimi

[tr-payment-checker](plugins/tr-payment-checker/README.md) canlı site, kaynak kod, sağlayıcı belgeleri ve yayımlanan satış koşullarını birlikte inceler. Codex'te `$tr-payment-checker`, Claude Code'da `/tr-payment-checker:tr-payment-checker` ile site ve repo adreslerini verin. Antigravity'de kurulu skill'i seçin.

Rapor yalnızca **Kod sorunları** ve **Proje yöneticisi incelemesi** bölümlerinden oluşur. Kurgusal kod örnekleri ve dört kaynak dosyası skill içinde bulunur; sağlayıcı izinleri ve güncel mevzuat her hedef için ayrıca doğrulanır. Paket sürümü **1.0.1**, marketplace metadata sürümü **1.3.0**'dır. Ayrıntılar ve doğrulama kapsamı plugin belgesindedir.

## GitHub bakım skill'i

Örnek istekler:

```text
example-org organizasyonunu denetle. Hangi repolar Actions storage ve bütçeyi
en çok kullanıyor? Kanıta dayalı rapor ve azaltma önerileri ver. Silme yapma.

example-app reposunda 10 günden eski artifact ve kullanılmayan cache'leri temizle.
Canlı sürüm ve son üç release korunsun. Önce/sonra boyutları ve hataları raporla.
```

Önkoşullar: Python 3.10+, `gh`, mevcut GitHub oturumu; helper Linux/macOS içindir. Denetim için repo okuma, temizlik için ilgili Actions yazma izni gerekir. Billing endpoint erişimi ayrı organizasyon yetkisine bağlıdır. Eksik erişim sıfır maliyet diye raporlanmaz. Windows'ta aynı skill kullanılabilir fakat kilit kullanan Python temizlik helper'ı çalıştırılmamalıdır.

Skill şu ayrımları zorunlu tutar:

- Denetim, silme yetkisi anlamına gelmez; mevcut kullanıcı yetkisi kapsamında tek mutating executor kullanılır.
- Artifact yaşında oluşturulma, cache yaşında son erişim tarihi esas alınır.
- Son üç producer run varsayılan koruması release/live sürüm tespiti yerine geçmez; gerçek canlı/rollback artifact ID'leri ayrıca korunur.
- Plan sabit aday listesine ve UTC kesimine bağlıdır, 24 saat sonra geçersizdir.
- Artifact silme GET → DELETE 204 → GET 404; cache silme tam liste → DELETE 204 → yeni listede yok kontrolüyle doğrulanır.
- Packages/LFS analizi skill yönergelerinde kapsanır; bunlar otomatik silme aracına dahil değildir. Canlı OCI image bağımlılıkları korunmalıdır.
- Listelenen byte, aktif storage ve faturalanan GB-hour ayrı raporlanır. Silinen expired metadata fatura tasarrufu olarak sunulmaz.

Helper komutları skill dizinine göre çalıştırılır:

```bash
cd plugins/github-maintenance/skills/github-maintenance
python3 scripts/maintenance.py audit --org example-org --repo example-app --output reports/audit.json
python3 scripts/maintenance.py plan --org example-org --repo example-app --days 10 --keep-runs 3 --output reports/plan.json
# Yalnızca kullanıcı bu kapsamdaki silmeyi zaten yetkilendirmişse:
python3 scripts/maintenance.py apply --plan reports/plan.json --authorized --output reports/execution.json
```

Rapor ve işlem günlükleri Git'e eklenmez. Private billing çıktıları, müşteri verileri, tokenlar ve artifact içerikleri kataloğa konmaz.

## İlerleme izleme skill'i (pw)

`/pw:progress-watch [10m] [model=sonnet]` mevcut projenin ilerlemesini periyodik raporlar; `once` tek rapor, `stop` zamanlamayı durdurur. Tablo yukarıdan aşağıya **Sıradaki → Mevcut → Tamamlanan** sırasıyla 5–10 satırdır. Her raporda bir önceki kayıtlı rapora göre **Δ** bölümü (biten, başlayan, hataya düşen, eklenen, listeden çıkan işler ve backlog yüzdesi farkı) yer alır. Script yoktur: kaynakları okuyan, önceki raporla karşılaştıran ve raporu yazan, seçilen modelde (varsayılan Sonnet) bağımsız bir sub-agent'tır; biçim tutarlılığını skill referanslarındaki sabit rapor şablonu sağlar.

Kaynaklar: `dlg` işleri (`~/.local/state/dlg-v2`, eski işler için `~/.local/state/dlg`), lead'in kendi arka plan işleri, manuel görevler, `gh` ile açık PR'lar ve workflow'lar, `BACKLOG.md`/`TODO.md`/tracker tabloları. Durum (`state.json`, `last-report.md`, `notes.md`) `~/.local/share/progress-watch/<proje>/` altında tutulur; proje dizinine yazılmaz. Zamanlama Claude Code'da oturum içi `CronCreate` ile yapılır; zamanlayıcısı olmayan istemcilerde `once` kullanılır. Önkoşul: GitHub kaynakları için `gh`.

## Yeni skill ekleme ve doğrulama

[CONTRIBUTING.md](CONTRIBUTING.md) yeni plugin/skill sözleşmesini anlatır.

```bash
python3 -m unittest discover -s tests -v
claude plugin validate . --json
agy plugin validate ./plugins/github-maintenance
muse plugins validate ./plugins/pw --json
agy plugin validate ./plugins/pw
```

Bu testler canlı silme yapmaz. Resmi formatlar: [Codex plugins](https://developers.openai.com/plugins/build/plugins), [Claude marketplaces](https://code.claude.com/docs/en/plugin-marketplaces), [Antigravity plugins](https://antigravity.google/docs/plugins) ve [skills](https://antigravity.google/docs/skills).
