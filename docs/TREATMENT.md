# Field treatment guide | India

Reviewed 31 December 2026. This offline reference covers damage patterns in
the four existing models. It cannot diagnose species or determine a need
to spray. Ask a local agricultural specialist to inspect the crop. Opening
a map never endorses a shop or product.

## Decisions

The same treatmentFor function feeds the scan card, spoken result and
Android PDF. It requires a completed result with a valid score, no rejection
and an exact crop, damage and pest combination. Healthy, uncertain,
unsupported, other damage and inconsistent records have no treatment card.
No dose, tank mix, brand or product order is supplied.

An Indian label reference appears only after two unchecked declarations.
The user reports that an expert independently identified the named species
in this field and a local adviser verified current rules, treatment need
and harvest timing. These are user attestations. The app cannot authenticate
an expert. No diagnosis is inferred from checking a crop selector. Each
loaded report starts unconfirmed. The app does not persist the declarations
in scan history or Firebase. A deliberately exported PDF, text or narration
can contain the confirmed reference. Keep exported guidance with its date.

## Evidence register

- **Maize** — [ICAR Kharif 2025](https://icar.gov.in/sites/default/files/2025-10/ICAR-En-Kharif-Agro-Advisories-for-Farmers-2025.pdf#page=196)
  and [PPQS fall armyworm advisory](https://www.ppqs.gov.in/sites/default/files/advisory_on_faw_0.pdf)
  support egg management and parasitoids. The PPQS major uses annex lists
  temporary fall armyworm approvals ending 31 December 2022. They do not
  qualify here.
- **Rice** — [NIPHM rice IPM](https://www.niphm.gov.in/IPMPackages/Rice.pdf#page=23)
  covers collection and parasitoids. Only independently confirmed yellow
  stem borer (Scirpophaga incertulas) qualifies for the
  [PPQS chlorantraniliprole 18.5% w/w SC label](https://ppqs.gov.in/sites/default/files/chlorantraniliprole_18.5_sc93ffmc_india_private_limited_1.pdf#page=12).
  Its rice row specifies 47 days before harvest and 24 hours before re-entry.
- **Soybean** — ICAR advisories on [bird perches](https://www.icar.gov.in/sites/default/files/2023-02/Weekly%20Advisory%20for%20Soybean%20Farmers%201st-8th%20August%202022.pdf#page=4)
  and [cluster inspection](https://www.icar.gov.in/sites/default/files/2023-02/Weekly%20Advisory%20for%20Soybean%20Farmers%2029th%20August%20-%204th%20September%202022.pdf#page=6).
  Only independently confirmed Spodoptera litura qualifies for the
  [PPQS indoxacarb 15.8% EC label](https://ppqs.gov.in/sites/default/files/indoxacarb_15.8_ec_1.pdf#page=12).
  Its soybean row specifies 31 days before harvest and 48 hours before
  re-entry. Exclude use near aquaculture due to fish toxicity. Generic
  chewing and unspecified semiloopers cannot establish this species.
- **Tea** — [Tea Board PPC 19](https://teaboard.gov.in/pdf/PPC_Version_19_April_2026_pdf9891.pdf)
  covers fresh puncture monitoring, predators, region and season constraints,
  residues and plucking intervals. No ingredient is enabled. The app cannot
  verify the estate, export market, season or next plucking date.

## Renewal

Cross-check both formulation rows in [CIB&RC major uses, February 2023](https://ppqs.gov.in/sites/default/files/mup_of_insecticides_up_to_01.02.2023.pdf)
and the exact leaflets. Review [PPQS bans and restrictions, March 2024](https://ppqs.gov.in/sites/default/files/list_of_pesticides_which_are_banned_refused_registration_and_restricted_in_use_0.pdf)
and the [APEDA register](https://farmerconnect.apeda.gov.in/Home/BannedPesticides).
These dated national publications cannot settle every later state order.
Never rely on an old PDF for present permission. Check the current pack,
state rules, market and field conditions before any decision. Suppress a
reference on any conflict. Check formulation, target species, harvest and
entry periods separately. The percentages identify formulations only.

As an application safeguard, label references turn off outside 31 December
2026 through 31 March 2027 by device date. This review window is a project
choice, not a legal expiry. Recheck before extending it. IPM remains offline.
Run flutter test test/treatment_test.dart test/offline_test.dart in mobile
and .venv/bin/python -m ml.flutter_check at the repository root.

## Verifying the development branch

The source after Field 0.3.4+13 cross-checks the recorded score and cosine
similarity against the saved gates when diagnostics are present. A partial,
non-finite or contradictory gate record suppresses the IPM card. A legacy
report with no diagnostic object still uses its completed status, score
and exact crop, damage and pest mapping. These checks do not run inference
again or alter any thresholds.

Keep these cases separate when reviewing a report.

| Observation | Expected behavior |
|---|---|
| Verified mapping with both gates exactly at minimum | IPM guidance remains available |
| A completed record with a score below its saved threshold | No treatment card |
| An eligible species before or after the review window | IPM remains available with a localized date warning |
| An IPM-only crop during or outside the review window | No ingredient or confirmation controls |
| A confirmed label in a software fixture | The announced guidance and exported text contain the same safety and provenance information |

Use test/treatment_test.dart to exercise artificial dates without changing
the phone clock. Check screen-reader playback separately on the target
device. Widget tests cover the text supplied to the platform.
