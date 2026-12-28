# Regulatory and policy sources for a Turkey payment audit

Use this catalog to support the applicability decisions in [TURKEY_PAYMENT_INTEGRATION_CHECKLIST.md](./TURKEY_PAYMENT_INTEGRATION_CHECKLIST.md). Provider documentation and onboarding requirements belong in [PROVIDER_SOURCES.md](./PROVIDER_SOURCES.md).

This catalog identifies research starting points and evidence to collect. It does not establish that a particular merchant, provider account, contract, or application has been approved. Turkish originals govern the meaning of Turkish legal and regulatory sources; the English descriptions below are working summaries.

## 1. Classify the authority behind each finding

| Source class | Use in the audit |
| --- | --- |
| Turkish legislation and regulator decisions | Establish applicable legal duties, authorization scope, restrictions, and effective dates. |
| Regulator or Ministry guidance | Explain the authority's interpretation and locate the governing instruments; distinguish guidance from legislation. |
| Merchant agreement and acquiring instructions | Establish this merchant's underwriting conditions and enabled payment permissions. Public licensing information cannot prove these. |
| PCI SSC standards and payment-brand requirements | Assess the card-payment environment and contractual validation obligations. These are not Turkish statutes. |
| App-store policy and program terms | Determine distribution and payment eligibility for the actual product, storefront, and enrollment. |

Use the source class to establish applicability; mention it in the report only when it changes a specific conclusion. An API capability, regulatory authorization, recurring-payment permission, and app-store approval answer different questions.

## 2. TCMB, banks, and technology-provider roles

**Primary sources**

- [TCMB payment institutions register](https://www.tcmb.gov.tr/wps/wcm/connect/tr/tcmb%2Btr/main%2Bmenu/temel%2Bfaaliyetler/odeme%2Bhizmetleri/odeme%2Bkuruluslari): legal entities, authorized payment-service scopes, and separate revoked or ended authorization entries.
- [TCMB electronic-money institutions register](https://www.tcmb.gov.tr/wps/wcm/connect/tr/tcmb%2Btr/main%2Bmenu/temel%2Bfaaliyetler/odeme%2Bhizmetleri/elektronik%2Bpara%2Bkuruluslari): electronic-money authorization and payment-service scopes, including status annotations.
- [TCMB payment legislation and decisions index](https://www.tcmb.gov.tr/wps/wcm/connect/tr/tcmb%2Btr/main%2Bmenu/banka%2Bhakkinda/mevzuat/odeme%2Bsistemleri): Law No. 6493, secondary instruments, and dated authorization decisions.
- [TCMB business-model and payment-service guide, September 2022](https://www.tcmb.gov.tr/wps/wcm/connect/5b814310-a57b-4e64-82fe-76e520d0e0b1/%C3%96demeler%2BAlan%C4%B1nda%2BSunulan%2B%C4%B0%C5%9F%2BModellerine%2B%C4%B0li%C5%9Fkin%2BRehber.pdf?MOD=AJPERES): role classification and the limited technical-service exclusion.
- [BDDK banks directory](https://www.bddk.org.tr/Kurulus/Liste/77): official starting point for bank identity and category; access limitation recorded below.

**Applicability and checks.** Resolve the trading brand to the legal contracting entity and identify who acquires the payment, receives or transfers funds, supplies the gateway, and settles to the merchant. For a nonbank payment or electronic-money institution, check the exact entity, relevant service scope, footnotes, and current restrictions. Follow merger and name-change references. A historical license announcement or a provider's “TCMB licensed” badge is insufficient evidence of present authorization for the intended service.

Read later decisions together with the current register. A suspension, revocation, reinstatement, or limitation may affect only particular services. If symbols or annotations are lost during extraction, mark the status unresolved until the official display or decision can be read.

Banks and technology suppliers require different classification. The TCMB guide identifies banks as payment-service providers and discusses technical services that fall outside the statutory payment-service definition under specified conditions. “Gateway” or “orchestrator” branding alone does not establish that exclusion. Map the actual activities and funds flow, and identify the separately authorized payment partner. Treat the 2022 guide as an explanatory starting point and check subsequent instruments.

**Required external evidence:** current entity and scope verification, the contracting/acquiring partner, and merchant-specific recurring/card-on-file permissions. Source code cannot establish these approvals.

## 3. KVKK: privacy information and explicit consent

**Primary sources**

- [KVKK announcement on separate privacy information and explicit-consent texts; Board principle decision 18 February 2026, No. 2026/347](https://www.kvkk.gov.tr/Icerik/8710/veri-sorumlulari-tarafindan-acik-riza-ve-aydinlatma-metinlerinin-ayri-ayri-duzenlenmesi-gerektigi-hakkinda-kisisel-verileri-koruma-kurulunun-18-02-2026-tarihli-ve-2026-347-sayili-ilke-kararina-iliskin-kamuoyu-duyurusu).
- [KVKK public announcement on fulfilling the information obligation](https://www.kvkk.gov.tr/Icerik/6765/AYDINLATMA-YUKUMLULUGUNUN-YERINE-GETIRILMESI-HAKKINDA-KAMUOYU-DUYURUSU).

**Applicability and checks.** Identify the merchant's actual personal-data processing, controller/processor roles, recipients, purposes, and legal grounds. Review the notice shown before collection and its consistency with checkout, billing, support, analytics, and provider integrations.

The 2026 principle announcement separates the information obligation from explicit consent. Where another statutory processing ground applies, it directs controllers to provide the information text without additionally presenting explicit consent for that processing. Where consent is the ground, the notice and consent must be distinguishable; separate headings and declarations can be used on the same page. Acknowledging receipt or understanding of a notice is different from approving its content.

Do not prescribe one mandatory “I consent to KVKK” checkbox for every payment. Keep privacy information, any purpose-specific consent, subscription acceptance, recurring-payment authorization, and marketing choices distinguishable. A copied privacy page is not evidence that the actual processing was assessed. Flag uncertain legal grounds or international transfers for a focused review based on the real data flow.

## 4. Consumer subscriptions, distance contracts, and termination

**Primary sources**

- [Ministry subscription-contract guidance](https://tuketici.ticaret.gov.tr/yayinlar/tuketici-bilgi-rehberi/abonelik-sozlesmeleri-hakkinda-bilgilendirme), displayed update: 15 June 2026.
- [Ministry distance-contract guidance](https://tuketici.ticaret.gov.tr/yayinlar/tuketici-bilgi-rehberi/mesafeli-sozlesmeler-hakkinda-bilgilendirme), displayed update: 17 August 2026.
- [Ministry legislation index](https://etbis.ticaret.gov.tr/tr/Mevzuat), including Law No. 6502 and the Distance Contracts Regulation. Follow governing instruments and effective amendments before making an article-specific legal finding.

**Applicability and checks.** Establish whether the customer acts for consumer or commercial/professional purposes, how the contract is formed, and whether a sector-specific regime applies. Subscription and distance-contract rules can address different aspects of the same purchase. Distinguish ordinary termination, withdrawal, defective-service remedies, refund processing, and cancellation of future card charges.

The subscription guidance addresses fixed-term renewal approval and says termination cannot impose more burdensome methods than contract formation. Audit the actual renewal wording and termination route, durable records of requests, effective termination behavior, and handling of unused prepaid service. Stopping a provider's payment plan alone does not demonstrate that the consumer request and contractual consequences were handled.

For distance sales, review pre-contract identity/contact information, product or service characteristics, total price and additional charges, and applicable withdrawal information. Digital content and immediately performed services require assessment of the precise exception and any required consent; “digital product” alone should not become an unrestricted no-refund rule. Obtain the applicable timing and sector exceptions from the effective instruments instead of copying a universal cancellation or refund deadline into all integrations.

## 5. ETBİS and electronic-commerce scope

**Primary sources**

- [Ministry ETBİS overview](https://www.ticaret.gov.tr/ic-ticaret/elektronik-ticaret/elektronik-ticaret-bilgi-sistemi-etbis).
- [ETBİS legislation index](https://etbis.ticaret.gov.tr/tr/Mevzuat), including the Electronic Commerce Information System and Notification Obligations Communiqué.
- [ETBİS general FAQ](https://etbis.ticaret.gov.tr/tr/SSS?category=/FAQ/genel): merchant identification and transaction-guide information.
- [Official notice: ETBİS QR-code application ended](https://etbis.ticaret.gov.tr/tr/Post/postetbis-karekod-uygulamasi-sonlandirilmistir), dated 2 September 2025.

**Applicability and checks.** Determine the merchant's establishment, sales channels, own website/application, marketplace role, and domestic or cross-border activity. Establish which registration or notification provisions apply to that role. Merchant registration and bank, payment-institution, infrastructure-provider, or intermediary reporting are separate questions. An installed payment SDK does not establish applicability or registration completion.

For an applicable obligation, request registration/notification evidence tied to the correct legal entity and domains. Do not treat ETBİS registration, a trust seal, a provider logo, and acquiring approval as interchangeable. Do not create a universal ETBİS QR-display requirement: the official portal announces that this application ended. Recheck current branding or display instructions independently.

## 6. PCI SSC: card data and outsourced processing

**Primary sources**

- [PCI SSC FAQ 1280: storing card verification codes for card-on-file or recurring transactions](https://www.pcisecuritystandards.org/faqs/1280/).
- [PCI SSC FAQ: merchants outsourcing all payment processing](https://www.pcisecuritystandards.org/faqs/does-pci-dss-apply-to-merchants-who-outsource-all-payment-processing-operations-and-never-store-process-or-transmit-cardholder-data/).

**Applicability and checks.** Apply this assessment to card-payment components and their environment. It is not a Turkish statutory checklist for every bank transfer or carrier-billed transaction.

For merchants, CVV/CVC must not be retained after authorization, including encrypted retention for future recurring charges. Customer permission does not create an exception. Inspect relevant schemas, request handling, logging, caches, and debugging paths without exposing payment secrets or customer data.

Outsourcing can reduce scope but does not remove the merchant's responsibilities. Obtain evidence covering the provider's relevant services, responsibilities, and validation status; confirm the merchant's applicable validation route with the acquirer or payment brand. Do not declare “PCI compliant” merely because checkout redirects, uses an iframe, or receives tokens. Repository review can identify data paths, but cannot prove the deployed environment's complete scope or an external assessment result.

## 7. Apple and Google: conditional mobile-payment policies

**Primary sources**

- [Apple App Review Guidelines, Payments](https://developer.apple.com/app-store/review/guidelines/#payments), particularly sections 3.1.1–3.1.3.
- [Google Play Payments policy](https://support.google.com/googleplay/android-developer/answer/9858738?hl=en).
- [Google Play billing choice program](https://support.google.com/googleplay/android-developer/answer/17161464?hl=en): current program eligibility, markets, enrollment, integration, and operating requirements.

**Applicability and checks.** First record distribution channel, platform, product type, where the purchase is consumed, customer storefront/region, and relevant program enrollment. Digital functionality and subscriptions generally trigger the stores' own billing requirements, with specified exceptions and regional programs. Physical goods, externally consumed services, reader/companion experiences, and enterprise arrangements require their own classification.

Do not infer permission to embed a Turkish PSP in an app from web-checkout approval. Likewise, a rule for the United States or European Economic Area does not establish eligibility in Türkiye. Where alternative billing or external links are available, verify the exact program terms, entitlements/enrollment, required screens, reporting, support/refund responsibilities, and subscription-management flow. Recheck these policies at the audit date; do not freeze a historical country list into implementation requirements.

## 8. Currentness and evidence limits

Keep detailed source metadata and applicability reasoning in working notes. In the final report, attach the necessary source and brief evidence to the affected code issue or project-manager review item, following [AUDIT_REPORT_GUIDE.md](./AUDIT_REPORT_GUIDE.md). Resolve contradictions using the governing effective instrument and later official decisions. State material uncertainty within the affected item; inaccessible pages or incomplete extraction do not prove absence.

**Research access record — 19 October 2026:** the TCMB registers/index/guide, listed KVKK announcements, Ministry consumer guides, ETBİS pages, PCI FAQs, and Apple/Google pages were opened. The BDDK directory failed to load; linked consolidated legal texts on `mevzuat.gov.tr` also failed. The ETBİS QR notice's title and date were readable, but its full body was not extracted. No complete consolidated-law review, individual bank-status verification, merchant permission check, or app-program enrollment verification is claimed.

The package's creation date does not renew these checks. Compare the live website's routes and disclosures with repository evidence. Merchant underwriting, signed terms, enabled recurring permissions, production configuration and actual customer operations need appropriate external evidence. Route material missing business confirmations to project-manager review, identifying the precise evidence needed; they do not establish code defects.
