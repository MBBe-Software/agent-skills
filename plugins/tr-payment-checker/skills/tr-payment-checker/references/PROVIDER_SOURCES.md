# Official provider sources for Turkey payment audits

This catalog preserves the original 26 solutions and their order. It identifies evidence for product capability, merchant onboarding and integration; it does not certify a merchant account or report completed integration tests. Use [REGULATORY_SOURCES.md](./REGULATORY_SOURCES.md) to verify the contracting entity, current authorization and applicable restrictions. Entries 1–14 concern payment/e-money institution brands, 15–20 concern bank products, and 21–26 concern payment technology or collection platforms. These are not 26 independently licensed payment institutions.

## Source currency and refresh procedure

**Baseline research date: 2026-10-19.** The baseline included official product pages, technical documentation and selected onboarding terms. **Selective package review date: 2026-10-19.** Each entry distinguishes material reread during that review from carried-forward findings. A homepage is a navigation starting point; listing its URL does not mean every page, offer or application requirement was reviewed. Neither date is a provider's publication date or a guarantee of continued validity.

1. Identify the providers actually selected, configured or observed in the supplied live website and GitHub repository. Refresh their relevant sources before making findings; the catalog is a discovery aid for the project's actual integrations.
2. Resolve the exact brand, product, legal counterparty and acquiring bank/payment institution. Follow official navigation to successor documentation when domains or product names change. Similar API families do not establish identical merchant permissions.
3. Read the relevant onboarding terms, recurring/card-storage specification, authorization rules and cancellation/result semantics. Distinguish a provider scheduler, merchant-triggered stored-card charges, bank mandates/files and mobile-operator billing.
4. Use official documentation indexes, Markdown exports, API schemas and document histories where available. Verify that a linked export belongs to the official documentation and covers the merchant's actual environment. Do not promote a beta specification or an example endpoint to production authority.
5. Keep URLs, access dates, document versions and relevant passages in working source notes. A login wall, blank page or failed fetch is an evidence gap, not proof that a feature is absent. Search the official domain or follow its navigation before classifying a source as unavailable. In the report, attach only evidence needed for the affected item.
6. Separate published capability from live merchant entitlement and test evidence. A storefront, API example, issued credential or successful one-off charge does not prove recurring permission. Route material missing approvals or documents to project-manager review under [AUDIT_REPORT_GUIDE.md](./AUDIT_REPORT_GUIDE.md). Source review does not authorize account changes, repository changes or messages to providers.

For card products, an API access token is not necessarily a stored-card token. A tokenized card charge is not necessarily a provider-operated subscription plan. Mobile-operator billing has different consent and identity mechanisms; do not apply card-specific requirements to it.

## 1. iyzico

**Identity:** Payment/e-money institution brand; İyzi Ödeme ve Elektronik Para Hizmetleri A.Ş. [Homepage](https://www.iyzico.com/).

**Sources:** [Subscription integration](https://docs.iyzico.com/urunler/abonelik/abonelik-entegrasyonu), [subscription operations](https://docs.iyzico.com/urunler/abonelik/abonelik-entegrasyonu/abonelik-islemleri), [webhooks](https://docs.iyzico.com/ek-servisler/webhook), [merchant onboarding](https://www.iyzico.com/isim-icin/sanal-pos). The official [llms.txt](https://docs.iyzico.com/llms.txt) indexes Markdown pages, including current and explicitly beta documentation branches.

**Model and applicability:** Provider-managed products, payment plans and subscriptions. The integration guide limits this subscription product to credit cards and describes separate sandbox enablement and live add-on activation. It documents retry support; this does not establish an unlimited automatic retry policy. Webhook signature activation and the applicable subscription signature format require attention. General iyzico card acceptance must not override the subscription product's card restriction.

**Source history:** Baseline 2026-10-19; subscription guide and documentation index reread on 2026-10-19. Onboarding and webhook details carried from baseline.

## 2. PayTR

**Identity:** Payment/e-money institution brand; Paytr Ödeme ve Elektronik Para Kuruluşu A.Ş. [Homepage](https://www.paytr.com/).

**Sources:** [Direct API access](https://dev.paytr.com/direkt-api), [stored-card recurring payment](https://dev.paytr.com/direkt-api/kart-saklama-api/kayitli-kart-tekrarlayan-odeme), [notification integration](https://dev.paytr.com/direkt-api/direkt-api-2-adim), [service terms and merchant documents](https://www.paytr.com/hizmet-kosullari).

**Model and applicability:** The merchant triggers Non-3D charges using customer/card references, including `utoken` and `ctoken`; the cited API does not supply a complete subscription scheduler. Direct API, Non-3D and applicable recurring permissions require approval. `recurring_payment` controls the response/notification flow, including `wait_callback`; a successful browser return is insufficient payment evidence. Check the current callback specification rather than treating every synchronous response as final.

**Source history:** Baseline 2026-10-19; stored-card recurring specification reread on 2026-10-19. Other listed sources carried from baseline.

## 3. Sipay

**Identity:** Payment/e-money institution brand; Sipay Elektronik Para ve Ödeme Hizmetleri A.Ş. [Homepage](https://sipay.com.tr/).

**Sources:** [Recurring API section](https://apidocs.sipay.com.tr/recurring-6263014f0), [3DS recurring specification](https://apidocs.sipay.com.tr/3d-secure-recurring-payment-31339735e0), [environment setup](https://apidocs.sipay.com.tr/getting-started-1699520m0), [IP restriction](https://apidocs.sipay.com.tr/ip-restriction-2365343m0), [merchant onboarding](https://sipay.com.tr/odeme-cozumleri/online-odeme-cozumleri/sanal-pos/).

**Model and applicability:** Recurring payment requests configure a payment count and interval with `order_type=1`. The specification separates the initial sale webhook from later recurring webhooks. Card storage, recurring processing and NonSecure permission are distinct capabilities. Static egress IP registration and the merchant's actual sandbox/production configuration matter. Resolve cancellation status values and retry behavior from the current specification or account documentation rather than inventing them from an `ACTIVE` example.

**Source history:** Baseline 2026-10-19; 3DS recurring specification reread on 2026-10-19. Onboarding, environment and IP findings carried from baseline.

## 4. Moka United

**Identity:** Payment/e-money institution brand; Moka United Ödeme Hizmetleri ve Elektronik Para Kuruluşu A.Ş. [Homepage](https://mokaunited.com/).

**Sources:** [Developer portal](https://developer.mokaunited.com/), [onboarding/IP FAQ](https://developer.mokaunited.com/home.php?page=sss), [schedule creation](https://developer.mokaunited.com/home.php?page=zaman-ekleme), [sale/recurring configuration](https://developer.mokaunited.com/home.php?page=satis-ekleme).

**Model and applicability:** Customer, product, card, schedule and sale records drive automatic collection. `Amount` describes each collection; an omitted end date allows continued collection until the documented stopping condition. `HowManyTrial` concerns additional retry days, not a general unlimited-retry authorization. The sale specification also describes collection-result posting. Obtain the current merchant document list and enabled service scope; the technical portal is not a complete company-type onboarding checklist.

**Source history:** Baseline 2026-10-19; sale/recurring specification reread on 2026-10-19. Authentication, TLS, IP and schedule details carried from baseline.

## 5. Paratika

**Identity:** Payment institution; Paratika Ödeme Hizmetleri A.Ş. [Homepage](https://www.paratika.com.tr/).

**Sources:** [API documentation](https://vpos.paratika.com.tr/paratika/api/v2/doc?language=tr), [onboarding and NonSecure FAQ](https://www.paratika.com.tr/sikca-sorulan-sorular/).

**Model and applicability:** Provider-side plans use `RECURRINGPLANADD` and `RECURRINGPLANEDIT`, with card tokens and explicit recurrence parameters. The FAQ distinguishes ordinary merchant approval from risk approval for NonSecure processing. Identify whether first-payment options affect immediate collection or only plan creation. Similar Payten-family API action names at other providers do not prove identical enabled features, endpoints, permission settings or retry policies. Refresh the merchant's actual production specification before interpreting plan status or cancellation effects.

**Source history:** Baseline sources read on 2026-10-19; carried forward without a new package content review.

## 6. PaynKolay / N Kolay

**Identity:** PaynKolay merchant payment product; N Kolay Ödeme ve Elektronik Para Kuruluşu A.Ş. [Homepage](https://www.paynkolay.com.tr/).

**Sources:** [Recurring payment API](https://paynkolay.com.tr/entegrasyon/16-recurring-payment.php), [merchant documents and site-readiness FAQ](https://paynkolay.com.tr/sss).

**Model and applicability:** Mandate creation, listing and cancellation are documented. Creation returns a `LINK` and `INSTRUCTION_NUMBER`; neither proves that the customer completed consent or that collection succeeded. The FAQ addresses company-specific documents, digital contracting and rejection of closed or unfinished sales sites. Clarify the customer's link-completion flow, recurrence codes, notification authentication and card replacement. The product name should not be confused with a general banking relationship or another N Kolay service.

**Source history:** Baseline sources read on 2026-10-19; carried forward without a new package content review.

## 7. ZiraatPay

**Identity:** Payment/e-money institution brand; Ziraat Finansal Teknolojiler Elektronik Para ve Ödeme Hizmetleri A.Ş. [Homepage](https://www.ziraatpay.com.tr/).

**Sources:** [API documentation](https://vpos.ziraatpay.com.tr/ziraatpay/api/v2/doc?language=tr), [POS onboarding FAQ](https://www.ziraatpay.com.tr/sss/pos).

**Model and applicability:** Provider-managed recurring plans, card tokens and plan-status updates are documented. The POS FAQ supplies merchant documents and sales-site expectations. ZiraatPay is the specific application counterparty; do not substitute a Ziraat Bank account or unrelated bank POS approval. Product enablement, NonSecure requirements, first-payment behavior, notifications and retry policy remain merchant-specific. A plan creation result or `INACTIVE` update requires the appropriate transaction/status evidence to establish its practical effect.

**Source history:** Baseline sources read on 2026-10-19; carried forward without a new package content review.

## 8. VakıfPayS

**Identity:** Payment/e-money institution brand; Vakıf Elektronik Para ve Ödeme Hizmetleri A.Ş. [Homepage](https://www.vakifpays.com.tr/).

**Sources:** [API documentation](https://pos.vakifpays.com.tr/vakifpays/api/v2/doc), [corporate FAQ](https://www.vakifpays.com.tr/FAQ).

**Model and applicability:** Recurring plan creation/editing, card association and queries are documented. Card-token or hosted-page integration must match the enabled merchant model. The technical specification distinguishes newer `sdSha512` verification from a deprecated `SD_SHA512` example. The corporate FAQ encountered a security challenge during baseline research, so a complete current merchant-document list was not established. Personal wallet registration and VakıfBank's separate bank POS product do not establish VakıfPayS merchant approval.

**Source history:** API read on 2026-10-19; corporate FAQ access limited on that date. Both findings carried forward; no new package review.

## 9. Paytrek

**Identity:** Payment institution; Paytrek Ödeme Kuruluşu Hizmetleri A.Ş. [Homepage/application](https://www.paytrek.com.tr/).

**Sources:** [REST API](https://www.paytrek.com.tr/api-docs.html), [merchant agreement and document annex](https://www.paytrek.com.tr/terms/odeme-hizmeti-sozlesmesi.pdf).

**Model and applicability:** Recurring plans require a pre-created panel package and its `package_token`. The API distinguishes created plans from paid transactions and restricts synchronous same-day first collection where 3DS is required. A later start date is not a substitute for valid initial authorization. The agreement annex includes Findeks information and criminal-record/invoice alternatives alongside conventional documents; applicable items and thresholds require merchant-specific confirmation. No minimum credit score should be invented. Webhook security and automatic retry policy remain separate questions.

**Source history:** Baseline API, agreement and application sources read on 2026-10-19; carried forward without a new package content review.

## 10. Elekse / EsnekPOS

**Identity:** EsnekPOS product associated with Elekse Ödeme Kuruluşu A.Ş.; current developer pages use the name “hoppa.” [Homepage](https://www.esnekpos.com/).

**Sources:** [Recurring product](https://www.esnekpos.com/cozumlerimiz/duzenli-odeme), [onboarding article](https://www.esnekpos.com/blog/sanal-pos-nasil-alinir), [API setup](https://developer.esnekpos.com/hoppa-gelistirici-ortami/baslangic), [recurring collection](https://developer.esnekpos.com/hoppa-gelistirici-ortami/tekrarli-odeme-servisi/odeme-alma-servisi), [official Markdown index](https://developer.esnekpos.com/llms.txt).

**Model and applicability:** Panel scheduling and a `RecurringPayment` API are documented. The request includes repeat/retry counts, start date and per-collection notifications; recurrence-interval mapping needs clarification. Initial card/CVV fields do not justify retaining CVV for future payments. Match the product branding to the actual contract. The index lists cancellation and card-management pages; a failed individual fetch does not establish absence of support.

**Source history:** Baseline pages read on 2026-10-19; documentation index reread on 2026-10-19, without revalidating every indexed service.

## 11. Lidio

**Identity:** Payment institution; Lidio Ödeme Hizmetleri A.Ş. [Homepage](https://www.lidio.com/).

**Sources:** [Recurring models](https://lab.lidio.com/docs/entegrasyon/odemekanallari_tekrarlayanodeme), [onboarding FAQ](https://www.lidio.com/tr/sikca-sorulan-sorular), [integration start/live setup](https://lab.lidio.com/docs/entegrasyon/entegrasyon_nasilbaslarim), [authentication/IP rules](https://lab.lidio.com/docs/entegrasyon/entegrasyon_apierisimi).

**Model and applicability:** Either the merchant schedules charges or Lidio Scheduled Payments manages them. The recurring page acknowledges incomplete documentation. Baseline onboarding requirements include company/sole-trader distinctions, all partners' identity documents for companies and submission of signed originals; confirm the current contract process. Production IP authorization is explicit. A merchant-scheduled integration may have no provider subscription record to cancel; establish ownership of the schedule before auditing cancellation.

**Source history:** Baseline 2026-10-19; recurring-model page reread on 2026-10-19. Onboarding and authentication findings carried from baseline.

## 12. MoneyPay

**Identity:** Payment/e-money institution brand; Moneypay Ödeme ve Elektronik Para Hizmetleri A.Ş. [Homepage](https://moneypay.com.tr/).

**Sources:** [Sanal POS and onboarding](https://moneypay.com.tr/moneypay-sanal-pos), [payment links, Masterpass and recurring collection](https://moneypay.com.tr/moneypay-link-ile-odeme).

**Model and applicability:** Official pages describe automatic periodic collection using stored cards and Masterpass. The link product can work through a merchant panel; a public dedicated subscription REST specification was not established. Sanal POS documentation is described as available after approval. The FAQ distinguishes a couriered signed merchant agreement from other documents submitted electronically and allows risk-based 3DS requirements. Confirm the actual unattended renewal service and its limits; one-click payment or repeated link delivery alone is insufficient.

**Source history:** Baseline product/onboarding sources read on 2026-10-19; carried forward without a new package content review.

## 13. Ödeal Cepte POS / Sanal POS

**Identity:** Payment institution; Ödeal Ödeme Kuruluşu A.Ş. [Homepage](https://odeal.com/).

**Sources:** [Cepte POS product](https://odeal.com/cepte-pos/), [Sanal POS overview](https://docs.odeal.com/sanalpos/tr/guide/genel-bakis), [Non-3D request schema](https://docs.odeal.com/sanalpos/tr/api/payment/init-non-3d), [test/live acceptance](https://docs.odeal.com/sanalpos/tr/guide/test-ve-canli-ortamlari), [API authentication token](https://docs.odeal.com/sanalpos/tr/guide/token-islemleri).

**Model and applicability:** Public Sanal POS documentation exists and mentions subscription use. However, `init-with-card` requires card details and CVV; it does not prove CVV-free stored-card renewal or a subscription scheduler. Cepte POS's product page does not independently prove those features either. Distinguish API authentication tokens from card tokens. The bank-approved unattended path and merchant limits need explicit evidence; mandatory integration scenarios precede production activation.

**Source history:** Baseline 2026-10-19; Non-3D request schema reread on 2026-10-19. Other findings carried from baseline.

## 14. Payguru / Trend Ödeme

**Identity:** Mobile-operator payment brand; Trend Ödeme Kuruluşu A.Ş. [Homepage](https://payguru.com/).

**Sources:** [API overview](https://docs.payguru.com/mp/tr/api), [subscription services](https://docs.payguru.com/mp/tr/api/subscription-services), [hosted payment/consent flow](https://docs.payguru.com/mp/tr/akislar/cpp), [merchant application](https://report.payguru.com/create-account).

**Model and applicability:** Customer consent occurs through the approved Payguru/operator flow; Payguru triggers renewals against the operator bill or balance. Subscription query/cancellation services are documented, but direct `Request Subscription` is explicitly unavailable to merchants under the stated risk policy. Card storage and card-token requirements are inapplicable. Operator/service approval, permitted content and limits require confirmation. Older HTTP examples require current secure endpoints and notification-authentication instructions, not verbatim production reuse.

**Source history:** Baseline 2026-10-19; subscription service restrictions reread on 2026-10-19. Application and hosted flow carried from baseline.

## 15. Garanti BBVA Sanal POS

**Identity:** Bank acquiring product; Türkiye Garanti Bankası A.Ş. [Homepage](https://www.garantibbva.com.tr/).

**Sources:** [Merchant application](https://garantibbvapos.com.tr/sanal-pos-basvuru), [Non-3D recurring sale](https://dev.garantibbva.com.tr/sanalpos-satis-sabit-tutarli-tekrarli-3dsiz), [3D recurring sale](https://dev.garantibbva.com.tr/sanalpos-satis-sabit-tutarli-tekrarli-3dli), [permission/error codes](https://dev.garantibbva.com.tr/hata-kodlari).

**Model and applicability:** The bank documents recurring-sale flows, not every feature of a SaaS subscription manager. Error `0756` means missing terminal recurring permission; MO/TO, currency and registered-IP restrictions have separate codes. Ordinary terminal activation therefore cannot prove all required entitlements. Use the exact selected integration model for credential roles, amount units, response authentication and first/subsequent collection behavior. Clarify long-running plans, price changes and cancellation semantics.

**Source history:** Baseline 2026-10-19; permission/error documentation reread on 2026-10-19. Application and sale specifications carried from baseline.

## 16. VakıfBank Sanal POS

**Identity:** Bank acquiring product, separate from VakıfPayS; T. Vakıflar Bankası T.A.O. [Homepage](https://www.vakifbank.com.tr/).

**Sources:** [Merchant application](https://www.vakifbank.com.tr/tr/ticari/kobilere-ozel/posuye-is-yeri-hizmetleri/uye-isyeri-basvurusu), [integration PDF](https://vbassets.vakifbank.com.tr/ticari/pos-uye-is-yeri-hizmetleri/vakifbank-sanal-pos-entegrasyon-dokumani-2.4-versiyon.pdf), [management-panel PDF](https://vbassets.vakifbank.com.tr/ticari/pos-uye-is-yeri-hizmetleri/sanal-pos-yonetim-paneli.pdf).

**Model and applicability:** XML recurring collection requires explicit permission. The guide's recurring example divides a total across periods: TRY 1,200 over twelve monthly payments yields TRY 100 per month. Do not assume the input is a monthly fee. The PDF's document history dates version 2.4 to 2023-10-06; obtain the currently applicable bank version rather than labeling it the latest. Query/update support does not establish that cancelling one collected transaction stops future mandates.

**Source history:** Baseline 2026-10-19; integration PDF history and amount semantics reread on 2026-10-19. Application evidence was partially search-index based.

## 17. QNB Tahsilat Kolay

**Identity:** Bank collection product; specifically the periodic “Düzenli Tahsilat Kolay” use case. [Homepage](https://www.qnb.com.tr/).

**Sources:** [Product](https://www.qnb.com.tr/isim-icin/kobi/kobi-pos-cozumleri/tahsilat-kolay), [general merchant/Sanal POS application](https://www.qnb.com.tr/sanal-pos), [collection-file schema](https://vpos.qnb.com.tr/Help/cposPatternFormat), [sFTP channel](https://vpos.qnb.com.tr/Help/cposSftp).

**Model and applicability:** Baseline official technical search results described interface, sFTP and file-API channels. The sFTP model processes files from `In` and returns results through `Out`; upload is operational submission rather than a harmless preview. This is not proof of a complete subscription-resource REST API. Establish the bank-enabled channel, file schema, row-level results and mandate cancellation. Full-card files require their own data-handling assessment.

**Source history:** Baseline 2026-10-19, with technical details from official-domain search results. The sFTP URL was reopened on 2026-10-19 but returned no readable body; content was not newly verified.

## 18. Akbank POS Net

**Identity:** Bank collection/Mail Order product. [Homepage](https://www.akbank.com/).

**Sources:** [POS Net](https://www.akbank.com/kurumsal/uye-isyeri-pos/pos-cozumleri/pos-net), [general POS application](https://www.akbank.com/kurumsal/uye-isyeri-pos/diger-pos-cozumleri/pos-basvuru), [bank integration portal](https://sanalpos.akbank.com/).

**Model and applicability:** Customer mandates support scheduled and batch collection through manual entry or Excel/text files. Integration documentation follows application approval. A description aimed at high-volume businesses is not a published numerical minimum turnover. Confirm POS Net/Mail Order permission and whether the required programmatic channel is available; a general Sanal POS portal does not settle that question. Define remaining-mandate cancellation separately from voiding or refunding a past sale.

**Source history:** Baseline sources reviewed on 2026-10-19; integration portal content was login/JavaScript limited. Carried forward without a new package content review.

## 19. Türkiye İş Bankası İş’te Tahsilat

**Identity:** Bank collection product; Türkiye İş Bankası A.Ş. [Homepage](https://www.isbank.com.tr/).

**Sources:** [İş’te Tahsilat](https://www.isbank.com.tr/is-ticari/iste-tahsilat), [merchant onboarding](https://www.isbank.com.tr/is-ticari/pos), [separate e-commerce/card-reference services](https://www.isbank.com.tr/is-ticari/e-ticaret).

**Model and applicability:** Bank web application and batch files carry card, start-date, period and optional alternative-card details. The product FAQ excludes Bankamatik/debit cards. Do not import generic Sanal POS card acceptance into this product. Separate online-shopping card-storage/reference services may support a different integration, but do not prove that İş’te Tahsilat exposes a public subscription REST API. Confirm product access, current pricing and the specific programmatic service if automation beyond files is required.

**Source history:** Baseline 2026-10-19; product page and debit-card restriction reread on 2026-10-19. General onboarding and separate service findings carried forward.

## 20. DenizBank Inter-CPOS

**Identity:** Bank batch/periodic collection product. [Homepage](https://www.denizbank.com/).

**Sources:** [Sanal POS/Inter-CPOS product](https://www.denizbank.com/isim-icin/kurumsal-ve-ticari-bankacilik/uye-isyeri-ve-pos-islemleri/pos-urunleri/sanal), [merchant agreement and POS notification form](https://www.denizbank.com/medium/document-file-8780.vsf).

**Model and applicability:** Cardholder mandates support periodic collection, data transfer and reporting; the CPOS product excludes debit cards. The agreement/form distinguishes CPOS and transaction modes such as 3DS, E-com/Non-Secure and MO/TO. An unspecified transaction mode defaults to 3DS in the reviewed form, so unattended permission cannot be inferred. Confirm accepted mandate evidence, account limits and the actual automation channel. Public panel/data-transfer support does not establish a public subscription REST API.

**Source history:** Baseline product and agreement sources reviewed on 2026-10-19; carried forward without a new package content review.

## 21. Paywall PayRepeat

**Identity:** Payment orchestration/subscription technology; the reviewed terms name Intranet Technology Yazılım Anonim Şirketi. [Homepage](https://paywall.one/).

**Sources:** [PayRepeat](https://paywall.one/cozumler/payrepeat/), [service terms](https://paywall.one/wp-content/uploads/2025/09/Intranet-Hizmet-Kosullari-V1.1.pdf), [developer portal](https://developer.paywall.one/).

**Model and applicability:** PayRepeat schedules collection through the merchant's connected POS providers. Published features include finite/ongoing plans, configurable retry count and spacing, callbacks, multiple cards and package-price propagation. The underlying bank/payment institution still supplies collection permission. Resolve the contract's actual enabled modules, notification authentication and effects of package changes on existing subscribers. Product descriptions are not a substitute for the current API contract; the developer portal required login during baseline review.

**Source history:** Baseline 2026-10-19; product and service terms reread on 2026-10-19. Developer-portal access status carried from baseline.

## 22. Craftgate

**Identity:** Payment orchestration technology; Craftgate Teknoloji A.Ş. [Homepage](https://craftgate.io/).

**Sources:** [Gateway/legal-role explanation](https://craftgate.io/urunler/odeme-gecidi), [closed-loop card storage](https://craftgate.io/urunler/kapali-devre-kart-saklama), [payment retry](https://craftgate.io/urunler/odeme-tekrar-deneme), [developer portal](https://developer.craftgate.io/).

**Model and applicability:** Connected PSPs and tokenized cards support repeated collection. Craftgate explicitly states that it does not supply Sanal POS or participate in fund flows and is not a licensed PSP under Law 6493. A provider-operated subscription scheduler was not established by the cited evidence; identify schedule ownership. Retry/failover support does not authorize blind resubmission of an unresolved charge. Direct provider agreements and their recurring permissions remain material.

**Source history:** Baseline 2026-10-19; gateway and card-storage pages reread on 2026-10-19. Developer portal was login-limited in baseline review.

## 23. Klogs

**Identity:** Payment integration/gateway platform; reconcile the contracting entity with its current agreement. [Homepage](https://klogs.com.tr/tr).

**Sources:** [Registered Payment API](https://docs.klogs.io/tr/rp/), [recurring operations](https://docs.klogs.io/tr/rp/recurring.html).

**Model and applicability:** The API describes owner registration, future payment orders and recurring creation/query/update. Pending owner confirmation and pending card storage are distinct from active/paid status. The recurring schema documents daily/monthly/yearly frequency, interval 1–30 and monthly/yearly day-of-month 1–30. Confirm February/month-end behavior, enabled payment systems and merchant permissions. A card-storage-completion webhook is not inherently a charge-result webhook. Example development-domain URLs do not establish the merchant's production endpoint.

**Source history:** Baseline 2026-10-19; overview and recurring specification reread on 2026-10-19.

## 24. Tahsilat.com

**Identity:** Collection/subscription software platform using connected payment infrastructure. [Homepage](https://www.tahsilat.com/).

**Sources:** [Subscription product and workflow](https://www.tahsilat.com/urunler/abonelik/), [platform/integration overview](https://www.tahsilat.com/).

**Model and applicability:** The product page describes a recurring product, subscription link, initial 3DS payment, token-based later collection, retries, notification and cancellation. It mentions sandbox and webhooks, but a publicly usable subscription REST schema was not established. Determine whether the merchant needs the panel/link workflow or an application API, and obtain the latter's current contract if required. Identify the actual acquirer/payment institution; software signup alone does not prove regulated payment acceptance.

**Source history:** Baseline 2026-10-19; subscription product page reread on 2026-10-19. No new subscription REST specification was established.

## 25. Tahsildar

**Identity:** Corporate collection software with connected bank/POS services. [Homepage](https://tahsildar.com.tr/).

**Sources:** [Automatic/periodic collection](https://tahsildar.com.tr/online-odeme-alma), [Sanal POS connections](https://tahsildar.com.tr/sanal-pos), [service FAQ](https://tahsildar.com.tr/sikca-sorulan-sorular).

**Model and applicability:** Product pages describe stored cards, due-date scheduling and failed-collection retry configurations. A public subscription REST schema was not established. Confirm the licensed/acquiring counterparty, software package, panel/file/API channel, customer mandate evidence and ERP responsibilities. Multi-POS collection must retain the same receivable identity and resolve uncertain results before another charge. A collection record or payment receipt does not establish who must issue the customer's tax invoice.

**Source history:** Baseline official sources reviewed on 2026-10-19; carried forward without a new package content review.

## 26. Payten Payment Gateway

**Identity:** Payment gateway/technology product connecting acquiring banks and payment institutions. [Homepage](https://paytenpaymentgateway.com/).

**Sources:** [MSU API documentation](https://entegrasyon.asseco-see.com.tr/msu/api/v2/doc), [card storage and recurring product](https://paytenpaymentgateway.com/urunler/kart-saklama-tek-tikla-odeme-tekrarlayan-odemeler/), [bank/payment-institution integration](https://paytenpaymentgateway.com/urunler/sanal-pos-odeme-kurulusu-entegrasyonu/).

**Model and applicability:** The gateway documents card tokenization and provider-side recurring plans, including add/edit/delete and card association. `RECURRINGPLANDELETE` is restricted to plans for which no transactions have been processed; it is not a universal cancellation operation for an active, previously billed subscription. Establish the current status/edit mechanism, pending-attempt behavior and underlying POS permissions. Shared API ancestry does not make Payten, Paratika, VakıfPayS and ZiraatPay interchangeable contractual services.

**Source history:** Baseline 2026-10-19; API and deletion restriction reread on 2026-10-19. Product and acquiring-integration pages carried from baseline.
