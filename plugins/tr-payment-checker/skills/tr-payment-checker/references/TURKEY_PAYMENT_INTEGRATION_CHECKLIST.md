# Subscription and recurring payments in Turkey — shared approval and integration checklist

**Source baseline:** 2026-10-19, inherited from the earlier review; this is not a new verification of every source link.  
**Scope:** One checklist for the 26 reviewed solutions, covering API, hosted payment page, merchant portal, file/SFTP and mobile carrier billing models in Turkey.

Use the supplied live website and GitHub repository together. Compare published user journeys, pricing/packages and sales/contract terms with relevant code and configuration; a repository revision is not proof of what is deployed. This checklist supplies working acceptance criteria whose applicability depends on the provider, product, business model and sales channel. An unchecked box does not establish a defect; each conclusion needs appropriate implementation, website or external evidence.

Items marked **Integration-dependent** apply only when required by the selected provider, product or sales channel. Logos, documents, IP settings, card storage and special payment permissions remain conditional. Card-specific criteria apply to card payments; mobile carrier billing uses the relevant customer, subscription and carrier approval records.

**Use:** Keep the profile and checklist as working notes. Confirm provider-specific conditions through current official documentation, the contract or a written response to the merchant's application. Consult [PROVIDER_SOURCES.md](./PROVIDER_SOURCES.md) and [REGULATORY_SOURCES.md](./REGULATORY_SOURCES.md). Report only code issues and project-manager review items in the two-section format in [AUDIT_REPORT_GUIDE.md](./AUDIT_REPORT_GUIDE.md); use its routing rules for missing external evidence and unresolved decisions.

## 0. Integration profile

| Field | Information to record |
|---|---|
| Provider and product | Brand, product name, documentation version and review date |
| Contracting and payment parties | Legal entity in the contract; any connected bank, POS or payment institution |
| Business and sales channel | Business type; B2B/B2C; web, mobile, payment link or merchant portal |
| Technical channel | API, hosted payment page, merchant portal, file/SFTP or carrier flow |
| Billing model | Fixed/variable amount; interval; duration; first charge and trial period |
| Scheduling and retries | System that manages due dates; system that manages failed payment retries |
| Customer approval and payment method | Initial approval/verification; subsequent automatic charges; card or carrier method |
| Results and reconciliation | Notification, query, portal or result file; source of financial reports |
| Variable requirements | Requested documents, signature/submission method, logo package, IP settings and special product permissions |
| Owners | Application, development, finance and support owners; provider support channel |

## 1. Business model, application and commercial acceptance

- [ ] The integration profile is complete; the provider has confirmed that it can enable the **selected subscription/recurring payment product** for the merchant's business type and activity.
- [ ] The application includes the product/service description, example prices, customer audience, delivery/activation method, estimated volume and average/maximum transaction amount.
- [ ] The application explains the need for **automatic charges** without the customer returning to a payment screen every billing period; initial payment, renewal and cancellation flows have been supplied.
- [ ] The actual seller, invoice issuer, authorized applicant and settlement account are identified; legal name, authority and account details match the structure accepted by the provider.
- [ ] **Integration-dependent — Documents:** The current document list for the business type has been obtained; requested tax, registry/chamber, signature, identity, ownership and IBAN documents are complete. Notarization, wet signatures, original documents or courier delivery have been provided only where required.
- [ ] **Integration-dependent — Additional acceptance:** Where sector permits, marketplace/submerchant arrangements, a connected POS contract, carrier service approval or additional risk review are required, the relevant parties have approved them.
- [ ] Commission, fixed/module fees, any failed-attempt fees, settlement timing (valör), holds/reserves, limits, refunds and applicable chargeback terms have been clarified in writing.

**Basis:** Official examples showing differences in application, document and submission requirements: [iyzico](https://www.iyzico.com/isim-icin/sanal-pos), [PayTR](https://www.paytr.com/hizmet-kosullari), [Lidio](https://www.lidio.com/tr/sikca-sorulan-sorular). When using a payment or electronic money institution, check the contracting entity's current authorization status in the relevant [TCMB payment institutions](https://www.tcmb.gov.tr/wps/wcm/connect/tr/tcmb%2Btr/main%2Bmenu/temel%2Bfaaliyetler/odeme%2Bhizmetleri/odeme%2Bkuruluslari) or [electronic money institutions](https://www.tcmb.gov.tr/wps/wcm/connect/tr/tcmb%2Btr/main%2Bmenu/temel%2Bfaaliyetler/odeme%2Bhizmetleri/elektronik%2Bpara%2Bkuruluslari) register and attach the result to the application record. TCMB is the Central Bank of the Republic of Türkiye.

## 2. Sales environment, content and logos

- [ ] The selected sales channel is ready for review; product/service, price, currency, tax and delivery/activation information are visible. Review access is available for areas that require sign-in.
- [ ] The seller's identity and contact details, sales/service terms, cancellation/refund terms and privacy information are accessible to customers; any additional information required for the channel is complete.
- [ ] **Integration-dependent — Website/app:** The domain, HTTPS, pages, catalog/cart, app link or demo account required by the provider are ready; any required website/app review result has been obtained.
- [ ] **Integration-dependent — Logos:** The provider and card brand logos required for the selected product are identified; current official assets are placed according to the specified page, position, size and link rules.
- [ ] **Integration-dependent — Asset changes:** Logos and payment descriptions reflect the active integration; required assets can be updated when the provider changes, and the displayed payment options are actually supported.
- [ ] **Integration-dependent — Channel rules:** The business model's ETBİS registration/notification obligations have been assessed and any required registration completed. For digital sales within a mobile app, the relevant store payment rules and applicable exceptions have been checked.

**Logo rule:** Maintain an **active integration → required assets → display locations** record instead of adding a fixed logo list throughout the project. A decision that no logo is required must also follow the selected product's conditions. For example, iyzico's Sanal POS application page requires particular provider and card brand logos; that requirement does not automatically apply to other products or providers.

**Sources:** [iyzico website and logo requirements](https://www.iyzico.com/isim-icin/sanal-pos), [PaynKolay website acceptance](https://paynkolay.com.tr/sss), [ETBİS — Electronic Commerce Information System](https://etbis.ticaret.gov.tr/), [Apple payment rules](https://developer.apple.com/app-store/review/guidelines/#in-app-purchase), [Google Play payment rules](https://support.google.com/googleplay/android-developer/answer/9858738).

## 3. Subscription information, customer approval and cancellation rights

- [ ] Before approval, the customer clearly sees the first paid date, amount per period or its calculation method, billing frequency, duration, automatic renewal terms and cancellation method.
- [ ] Where applicable, the end of a free/discounted trial, subsequent regular price and effects of price or plan changes are explained; required notification and approval flows are defined.
- [ ] The provider's accepted flow for initial customer approval and subsequent automatic charges is implemented. The instruction's seller, customer, subscription and amount/interval scope are recorded.
- [ ] The approval text version, approval time, subscription reference and required verification evidence are stored so they can be retrieved; access to personal data and retention periods are defined.
- [ ] KVKK privacy information (aydınlatma), explicit consent where required (açık rıza), and the payment instruction are arranged according to their purposes; providing privacy information is not presented as a request for the customer's permission.
- [ ] **Integration-dependent — Consumer contract:** For B2C sales, pre-contract information, withdrawal/termination, renewal and refund rules are applied according to the product type; any required request/approval to extend a fixed-term subscription has been obtained.
- [ ] Customers can submit a cancellation request; receipt of the request, the date subsequent charges will stop and the date service access will end are clearly communicated. For consumer subscriptions, termination does not impose more onerous conditions than those used to establish the subscription.

**Sources:** [KVKK — distinction between privacy information and explicit consent](https://www.kvkk.gov.tr/Icerik/8710/veri-sorumlulari-tarafindan-acik-riza-ve-aydinlatma-metinlerinin-ayri-ayri-duzenlenmesi-gerektigi-hakkinda-kisisel-verileri-koruma-kurulunun-18-02-2026-tarihli-ve-2026-347-sayili-ilke-kararina-iliskin-kamuoyu-duyurusu), [Ministry of Trade — subscription contracts](https://tuketici.ticaret.gov.tr/yayinlar/tuketici-bilgi-rehberi/abonelik-sozlesmeleri-hakkinda-bilgilendirme).

## 4. Product permissions and billing model verification

- [ ] Required capabilities are verified in the selected product's current documentation or the provider's written response; necessary technical documentation and access have been obtained.
- [ ] The live merchant/store/terminal/service account has the required permissions for the selected subscription and billing method; a test account or general POS acceptance is not used as a substitute for this approval.
- [ ] **Integration-dependent — Card permissions:** Initial verification and subsequent merchant-initiated charges have defined methods; card storage, recurring, Non-3D or MO/TO permissions are approved where required. These names are not assumed to represent the same permission in every product.
- [ ] **Integration-dependent — Payment coverage:** For card flows, the intended credit/debit/prepaid cards, brands and foreign-issued cards are verified; for carrier flows, supported carriers and line types are verified. Currency, transaction and billing-period limits are recorded.
- [ ] The systems responsible for scheduling and retries are identified; the provider and application cannot independently initiate uncoordinated charges for the same period.
- [ ] **Integration-dependent — Provider-managed plan:** Where products, packages, plans, customers or instructions must be created at the provider, their creation order and activation conditions are complete; creating these records is not treated as a successful payment.
- [ ] **Integration-dependent — Channel:** The selected API, hosted page, merchant portal, file/SFTP or carrier approval flow works from start to finish; result retrieval, queries and cancellation procedures are defined.

**Basis:** [PayTR recurring payments with a stored card](https://dev.paytr.com/direkt-api/kart-saklama-api/kayitli-kart-tekrarlayan-odeme), [Lidio recurring payment models](https://lab.lidio.com/docs/entegrasyon/odemekanallari_tekrarlayanodeme), [Payguru subscription services](https://docs.payguru.com/mp/tr/api/subscription-services). The permissions and flows in these sources apply to their respective products.

## 5. Technical access and payment data security

- [ ] Access is defined for the accounts in use; credentials and data for any available test environment are separated from production. Secret keys/passwords are kept only in authorized server or operational environments.
- [ ] **Integration-dependent — Access settings:** Required API/portal/SFTP users, permitted outbound IP addresses, domains, HTTPS addresses and protocol versions are configured; access from the production environment is verified.
- [ ] **Integration-dependent — Card data:** The systems through which card data passes are mapped; the merchant's PCI DSS scope and validation obligations are determined with the provider/bank according to the selected payment page, secure fields, API, portal or file flow.
- [ ] **Integration-dependent — Card storage:** Renewals use the provider's approved storage/token model; CVV/CVC is not stored after authorization in databases, logs, error monitoring, files or backups. Access tokens and card tokens are not confused.
- [ ] Payment results are verified through a trusted mechanism for the selected channel; a browser return or a “successful” message on the customer screen alone is not treated as conclusive payment evidence.
- [ ] **Integration-dependent — Notifications:** Where webhooks/callbacks are used, the provider's available signature/hash method, required response format, repeat notifications and out-of-order events are handled. If no signature/hash is available, transactions are verified through a trusted query/result source; if no notifications are available, queries, the portal or result files are used for tracking.
- [ ] Transaction, customer, subscription/instruction, period and any card references are correctly matched; access is permission-controlled, and customer/merchant records do not become mixed.

**Sources:** [Sipay IP restriction example](https://apidocs.sipay.com.tr/ip-restriction-2365343m0), [iyzico webhook documentation](https://docs.iyzico.com/ek-servisler/webhook), [PCI SSC — outsourced payment processing](https://www.pcisecuritystandards.org/faqs/1092/), [PCI SSC — CVV/CVC in recurring transactions](https://blog.pcisecuritystandards.org/faq-can-cvc-be-stored-for-card-on-file-or-recurring-transactions).

## 6. Charges, renewals and error handling

- [ ] The amount field's meaning — **amount per period or total plan amount** — is verified, along with currency, minor/major units (for example, kuruş/TL) and rounding behavior.
- [ ] The first charge date, interval, time zone, month-end/February behavior, holidays, trial period and any final payment count/end date match the selected product's schedule.
- [ ] Application mappings are defined for pending approval, active subscription, pending payment, successful payment, decline, cancellation and refund; service access follows these rules.
- [ ] Duplicate charges for the same period are prevented; repeated requests/notifications, re-uploaded files or concurrent processes do not generate extra payments, service grants or invoices.
- [ ] After a timeout or connection loss, a transaction with an unknown result is queried or reconciled against the authoritative result source before another charge is submitted; the unresolved state is tracked.
- [ ] Retryable error types, maximum attempts, intervals, customer notifications and service suspension conditions are defined with regard to provider/bank limits and the customer's payment instruction.
- [ ] Cancellation stops future charges and the pending retries covered by the cancellation in the system that owns the schedule. Any separate provider plan/instruction is also terminated; handling of concurrently started transactions is defined.
- [ ] **Integration-dependent — Changes:** Where card/payment method updates, price/package/interval changes or pausing are used, the required approvals and effects on subsequent charges are verified.
- [ ] Subscription cancellation, deletion of a stored card where applicable, refunding an earlier payment and ending service access are managed as separate actions; required full/partial refund capabilities and procedures are verified.

This section defines acceptance criteria for the implemented flow; it does not imply that every provider offers identical features. Official examples of amount and scheduling differences: [VakıfBank integration documentation](https://vbassets.vakifbank.com.tr/ticari/pos-uye-is-yeri-hizmetleri/vakifbank-sanal-pos-entegrasyon-dokumani-2.4-versiyon.pdf), [Moka United sale creation](https://developer.mokaunited.com/home.php?page=satis-ekleme).

## 7. Integration acceptance tests

For each test, retain the expected/actual result, date and masked transaction reference. Mark unused features “Not applicable” with a reason.

- [ ] **Initiation:** Customer approval, abandonment and incomplete verification are handled correctly; successful approval/plan creation is distinguished from a successful charge.
- [ ] **First payment and renewal:** The first charge and a subsequent period's charge match the correct customer, amount, date and period; the intended automatic flow does not require the customer to take action again every period.
- [ ] **Scheduling and changes:** Applicable trial, month-end, end-date and price/package change scenarios produce the correct amount and date.
- [ ] **Declines and delays:** Scenarios appropriate to the selected method, including insufficient balance/limit, invalid permission and delayed results, do not produce false success states or uncontrolled retries.
- [ ] **Duplicate processing:** Submitting the same payment request twice, receiving a notification again or reprocessing the same file does not cause duplicate charges or duplicate business records.
- [ ] **Outage and recovery:** If a connection or service fails after payment submission, the actual result can be established; restarting or routing to another POS does not produce a second charge.
- [ ] **Cancellation:** Cancellation before the due date and after a failed payment has been tested, confirming that future charges and relevant retries stop.
- [ ] **Refunds and reconciliation:** The refund type in use is linked to the correct earlier payment; charge, refund, deduction and net settlement reports match the application's records.
- [ ] **Integration-dependent — Provider acceptance:** Required provider test cards/scenarios, screenshots, technical review or production approval are complete; missing permissions and open defects are resolved.

## 8. Production launch and operations

- [ ] The production contract, account and required payment permissions are ready; conditional criteria are satisfied or marked inapplicable with a reason.
- [ ] The first charge is verified through an authorized, controlled transaction in production; required renewal and refund flows are evidenced using an appropriate test/production method. An owner and follow-up date are assigned for the first actual renewal and first settlement to the merchant account.
- [ ] Regular reconciliation is defined for charges, commission, refunds, holds and net settlements; the owner and timing for issuing invoices/documents are established.
- [ ] Monitoring and response owners are ready for failed charges, long-pending results, missed renewals and notification/result-file interruptions.
- [ ] Customer support can access subscription status, cancellation, refund and dispute records; the escalation route to provider/bank/carrier support is defined.
- [ ] A method is ready to stop new subscriptions and automatic charges when necessary; if the provider owns the schedule, the stop procedure also covers that system.
- [ ] The integration profile and relevant conditions are recorded for reassessment when the provider, product, pricing model, API version or sales channel changes.

**Production launch criterion:** No unresolved blocker may remain in business model acceptance, required production product permissions, customer approval, first payment/renewal, duplicate processing control, cancellation or result tracking. Application-specific uncertainty about fees, documents or technical behavior must be resolved through the provider's written response.
