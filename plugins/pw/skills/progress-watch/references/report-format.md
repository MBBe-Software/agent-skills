# Report format and state

Write in Turkish. Times are GMT+3: `HH:MM`, or `dd.MM HH:MM` when not today. Durations: `N dk` / `N sa M dk`. Percentages use a decimal comma (`%33,3`).

## Shape

```markdown
**Çalışma zamanı: 05.10.2026 14:30 (GMT+3)**

**Hedef:** <goal, only when set>

| Aşama | Görev | Durum | Başlangıç | Bitiş | Süre | Agent | Not |
|---|---|---|---|---|---|---|---|
| **Sıradaki** | Sürüm notlarını yaz | ⏳ Sırada | — | — | — | Backlog | TODO.md |
|  | PR #42 Login düzeltmesi | ⏳ Sırada | 13:05 | — | 1 sa 25 dk | GitHub CI | kontroller 5/5, birleştirilmeyi bekliyor |
| **Mevcut** | API testlerini onar | ❌ Hata | 13:40 | 14:10 | 30 dk | Codex (sol-medium) | 2 test hâlâ kırmızı |
|  | Ödeme akışı refaktörü | 🔄 Çalışıyor | 14:02 | — | 28 dk | Muse | servis katmanı taşınıyor |
| **Tamamlanan** | Lint uyarıları | ✅ Bitti | 13:10 | 13:32 | 22 dk | AGY |  |
| … | 3 kayıt gizlendi | — | — | — | — | — | 3 tamamlanan |

**Özet:** 2 sırada, 1 çalışıyor, 1 hata, 4 bitti. Toplam ajan süresi ≈ 2 sa 5 dk.

**Δ Son rapordan (14:20 raporundan beri, 10 dk):**
- ✅ Bitti: Lint uyarıları
- ❌ Hata: API testlerini onar
- ▶ Başladı: Ödeme akışı refaktörü
- ➕ Eklendi: PR #42 Login düzeltmesi
- ➖ Listeden çıktı: Eski deneme (son durum 🔄 Çalışıyor)
- İlerleme Δ (TODO.md): +1 madde, +5,0 puan

**İlerleme:**
- TODO.md: 7/20 DONE (%35,0); ulaşılabilir 7/18 (%38,9); ağırlıklı %40,0 — sıradaki: Sürüm notlarını yaz

**Uyarılar:** Codex 'API testlerini onar' ❌ Hata

<!-- pw: active=true changed=true idle_streak=0 new_alerts=["Codex 'API testlerini onar' ❌ Hata"] -->
```

## Table rules

- Order top to bottom: **Sıradaki** (queued, blocked, open PRs awaiting merge) → **Mevcut** (running, stalled, failed, orphaned; problems first) → **Tamamlanan** (newest first). The `Aşama` cell is filled only on a group's first row.
- Statuses: ⏳ Sırada, ⛔ Engelli, 🔄 Çalışıyor, ⚠️ Sessiz, ❌ Hata, ⚪ Yarım kaldı, ✅ Bitti.
- 5 to 10 rows, the hidden-rows line included. Fewer than 5: add open tracker items as Sıradaki, then work finished in the last 7 days as Tamamlanan. If the sources hold fewer rows, show what exists. More than 10: hide the oldest finished rows first, then the furthest queued ones, keep current work and at least one row per non-empty group, and add one `… N kayıt gizlendi` line.
- Omit **Hedef**, **İlerleme** and **Uyarılar** when they are empty.
- Notes are one short phrase (≤ 90 chars, no `|`), the most useful fact about that row.

## Δ section

Always present. Compare current rows with `rows` in `state.json` by task title:

- new or changed status → ✅ Bitti / ❌ Hata / ⚠️ Sessiz / ⚪ Yarım kaldı / ▶ Başladı / ➕ Eklendi / 🔁 `<önceki> → <şimdiki>`;
- a previous row that is gone and was not finished → ➖ Listeden çıktı;
- one `İlerleme Δ` line per tracker: items and percentage points against the previous measurement (`(önceki ölçüm yok)` the first time).

Without a previous report write `**Δ Son rapordan:** önceki rapor yok, bu ilk ölçüm.`; with no task changes write `- Görevlerde değişiklik yok.` and still list the progress lines. Do not re-explain unchanged rows.

## Marker

Last line, for the lead: `active` = any running or queued work (open PRs alone do not count); `changed` = any row status or progress changed; `idle_streak` = previous value + 1 when neither active nor changed, else 0; `new_alerts` = failures, stalls (> `stall_min`) and orphans from the last hour and failing CI that were not in the previous `alerts`.

## State files

`state.json` (create when missing; keep unknown keys):

```json
{
  "config": {"model": "sonnet", "stall_min": 10, "workspaces": [], "repos": [], "backlog": [], "milestone": null},
  "cron_id": null,
  "at": "2026-10-05T11:30:00+00:00",
  "rows": {"API testlerini onar": "failed", "Lint uyarıları": "done"},
  "progress": {"TODO.md": {"done": 7, "total": 20}},
  "alerts": ["Codex 'API testlerini onar' ❌ Hata"],
  "idle_streak": 0
}
```

Row statuses: `next`, `blocked`, `running`, `stalled`, `failed`, `orphaned`, `done`. After each report update `at`, `rows`, `progress`, `alerts` and `idle_streak`, and overwrite `last-report.md` with the report.

`notes.md`:

```markdown
## Hedef
<goal text>

## Görevler
- [ ] Başlık | agent | durum | başlangıç | not
- [x] Biten başlık | agent | done | 05.10 13:10 → 05.10 13:40 |

## Backlog
- [ ] madde
```
