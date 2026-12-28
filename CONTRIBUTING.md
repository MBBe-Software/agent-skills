# Skill ekleme sözleşmesi

Repo geliştirme skill'leri `.agents/skills/` içinde tutulur. `.claude/skills`, `../.agents/skills` hedefine giden Git'te takip edilen göreli symlink'tir. Claude için ayrı kopya oluşturmayın. Marketplace üzerinden dağıtılan skill'ler aşağıdaki plugin yapısını kullanır.

1. `plugins/<plugin-name>/skills/<skill-name>/SKILL.md` oluşturun. Frontmatter en az `name` ve tetiklenme koşullarını açıklayan `description` içersin. Genel yönergeler kısa; gerektiğinde okunan ayrıntılar `references/`, gerçekten çalıştırılan araçlar `scripts/` içinde olsun.
2. Skill'in hedefi, yetki sınırı, önkoşulları ve doğrulanabilir çıktısını belirtin. Sadece raporlama isteyen bir istek mutasyon yetkisi sayılmaz. Destructive adımlar mevcut açık yetki, kesin hedef ve son kontrol gerektirir.
3. Plugin için `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, Antigravity `plugin.json` ve Muse `.muse-plugin/plugin.json` ekleyin. Muse manifesti native şemadadır (`schemaVersion: 1`, `compat.source: native`) ve her skill'i `capabilities.skills` içinde `{id, path}` olarak tek tek listeler; Muse, Claude manifestindeki `"skills": "./skills/"` değerini kabul etmez. `muse plugins validate ./plugins/<plugin> --json` yalnızca çoklu-istemci uyarıları (`ignored-root-manifest`, `multiple-manifests`) vermelidir. Antigravity manifesti yalnızca şemasında desteklenen alanları kullansın. Codex/Claude/Muse sürüm ve kimlikleri eşleşsin.
4. Plugin'i iki marketplace dosyasına aynı isim ve `./plugins/<plugin-name>` kaynak yolu ile ekleyin. README kataloğunu güncelleyin. Skill gövdesini istemcilere göre kopyalamayın.
5. Script eklendiğinde değişen davranışı ölçen tests ekleyin; canlı side-effect testleri varsayılan test paketine girmesin. Marketplace kaynak yolları ve manifestlerin eşleşmesi de test edilir.
6. Değişikliğin etkilediği davranışı ve paket sözleşmesini doğrulayan kontrolleri çalıştırın. Sonuçlar yeterliyse tamamlayın; ek kontrol için yeni hata veya somut belirsizlik olsun. Eksik istemciyi doğrulanmış gibi raporlamayın. Dağıtılan plugin değiştiğinde sürümü güncelleyin; private rapor, secret veya gerçek müşteri verisi commit etmeyin.

Prompt'ları kısa, görev odaklı ve modelin karar verebileceği biçimde yazın: açıklama yalnızca doğru tetiklenmeyi sağlasın; ana metin sonuç ve karar sınırlarını anlatsın; koşullu ayrıntılar gerektiğinde okunan referanslarda bulunsun. Gerçek API/silme güvenlik koşullarını koruyun, genel kontrol listeleri ve varsayımsal hatalarla talimatları büyütmeyin. Kullanıcı talebinin kapsamını tamamlamak ve anlamlı doğrulama sonrası işi teslim etmek esastır.

Mevcut plugin'e yeni skill eklemek de mümkündür; ayrı bir yardımcı alanın bağımsız kurulabilmesi gerekiyorsa yeni plugin açın. Şablon veya gereksiz boş klasör eklemek gerekmez.

Yalnızca 3. parti istemcilere (Codex, Antigravity, Muse) dağıtılan bir plugin `.claude-plugin/` içermez ve yalnızca `.agents/plugins/marketplace.json` kataloğuna eklenir; Claude Code plugin'in `skills/` klasörünü her zaman yüklediği için Claude'un görmemesi gereken bir skill mevcut çok istemcili bir plugin'e konmaz.
