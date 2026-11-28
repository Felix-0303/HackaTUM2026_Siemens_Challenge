# Data-center fire protection and life-safety engineering: how real systems trade off suppression, hardware protection and human safety (research notes, compiled 2026-11-28)

Reading guide for the report writer. **[P]** means I read the claim in the primary or fetched document itself. **[S]** means I saw it only in a search-result summary or secondary/aggregator page, so verify it before quoting it on a slide. "My calc" marks numbers I computed from the cited equations. Standards that sit behind paywalls (current NFPA 2001, NFPA 12, NFPA 75, NFPA 101, ISO 14520, EN 15004, ISO 13571) were **not** read in full. Their content here comes from manufacturer documents, regulators, code-adoption documents and trade press, and is flagged as such.

---

## 1. Gaseous total-flooding systems (CO2, inert gases IG-541/IG-55/IG-100, FK-5-1-12, HFC-227ea): hazardous/lethal concentrations and required safeguards

### Takeaway
The concentrations that put out a fire range from lethal (CO2: the 34 % minimum design concentration kills; above 17 % CO2 death follows within about 1 min) to the edge of human tolerance (inert gases at 12–10 % residual O2: 5–3 min maximum exposure), down to tolerable (halocarbons up to their NOAEL: HFC-227ea 9 %, FK-5-1-12 10 %). Every rulebook compensates with the same chain:
1. two-signal fire confirmation;
2. an audible and visual pre-discharge alarm;
3. a time delay that cannot be bypassed (at least 10 s, 30 s proven in practice, at least 20 s for marine CO2);
4. doors closed but always openable from inside;
5. HVAC and dampers shut;
6. discharge, then a hold of about 10 min;
7. a lit "no entry" sign at the entrances;
8. measured ventilation, then authorized re-entry.

On top of that chain, a mechanical lock-out ("blocking") is required whenever people are inside or work is under way.

### Cited Findings
**Agent toxicity and thresholds**
- CO2: "At the minimum design concentration (34 percent) for its use as a total flooding fire suppressant, carbon dioxide is lethal." Above 17 % comes "loss of controlled and purposeful activity, unconsciousness, convulsions, coma, and death … within 1 minute". At 10–15 %: unconsciousness, drowsiness, severe muscle twitching and dizziness "within several minutes". At 7–10 %: unconsciousness, headache, and visual/hearing dysfunction within minutes to an hour. At 4–7 %: headache, dyspnea, raised blood pressure, tremors. [P] — [US EPA, *Carbon Dioxide as a Fire Suppressant: Examining the Risks*, EPA430-R-00-002, Feb 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- The minimum CO2 design concentration for a propane fire is 36 %, which "can produce convulsions, unconsciousness, and death within several seconds". Small cylinder store rooms also reach lethal levels on an inadvertent discharge. "There is little or no margin for error." [P] — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- US OSHA (29 CFR 1910.160/162) requires a pre-discharge alarm for CO2 systems whose design concentration exceeds 4 %, with "sufficient time delay for personnel to safely exit". [P] — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- German statutory accident insurance (DGUV) puts the life-threatening concentration ("LBK") for CO2 at **5 vol-%**: "ab 5 Vol.-% CO2 besteht Personengefährdung". [P] — [DGUV Information 205-026, edition Oct 2024, Table 4](https://publikationen.dguv.de/widgets/pdf/download/article/3248)
- DGUV Table 4 toxicity values (vol-% agent). [P] — [DGUV 205-026 (Oct 2024), Annex 2](https://publikationen.dguv.de/widgets/pdf/download/article/3248)

| Agent | NOAEL | LOAEL | LBK (life-threatening) | Density at 20 °C (kg/m³) |
|---|---|---|---|---|
| CO2 | – | – | 5.0 | 1.84 |
| IG-01 (argon), IG-100 (nitrogen), IG-55 (Ar/N2 50/50), IG-541 (N2 52 / Ar 40 / CO2 8) | 43 (≙ 12 % O2) | 52 (≙ 10 % O2) | 62 (≙ 8 % O2; for IG-541 also ≙ 5 % CO2) | 1.66 / 1.17 / 1.41 / 1.42 |
| HFC-227ea (FM-200) | 9.0 | 10.5 | 12 | 7.28 |
| FK-5-1-12 (Novec 1230) | 10.0 | no data | no data | 13.91 |

- The Fike IG-541 agent data sheet (C.1.74.01-A, June 2023) gives these exposure limits. [P] — [Fike IG-541 data sheet](https://my.fike.com/_fike_new_docs/00734137-1467-4c25-875c-9aa71715e18c.pdf)
  - Normally occupied space: up to 43 % (12 % O2) → **5 min** maximum human exposure; 43–52 % (12–10 % O2) → **3 min**.
  - Normally unoccupied space: 52–62 % (10–8 % O2) → **30 s**.
  - Unoccupied: above 62 % (≤ 8 % O2) → **0 s, personnel cannot be exposed**.
  - "Means shall be provided to limit exposure to no longer than 5 minutes. Unprotected personnel shall not enter the protected area during or after discharge."
  - Fike does not recommend inert gas in normally occupied spaces above 52 %.
  - The same limits appear in NAFFCO literature [S]. — [NAFFCO extinguishant agent doc](https://www.naffco.com/downloads/pdf/EXTINGUISHANT_AGENT.pdf)
- Oxygen deficiency, from an industrial-gas safety body:
  - "hazardous as soon as the oxygen concentration is less than 18 %";
  - "risk of death due to asphyxia is almost certain" below 10 %;
  - "immediate loss of consciousness" below 6 %;
  - "only 2 breaths of nitrogen or other inert gas can cause sudden loss of consciousness and death";
  - inert gases "give no warning": "you do not notice that you are passing away!";
  - rescue is "a matter of a few minutes only", and rescuers often become second victims. [P] — [AIGA 008/04 *Hazards of Inert Gases* (adopted from EIGA Doc 44)](https://asiaiga.org/uploaded_docs/AIGA%20008_04_Hazards%20of%20Inert%20Gases%20.pdf)
- Below 12 % O2 a person can suddenly lose consciousness without warning, and entry below 12 % should be prohibited except for emergency services. [S] — [University of Cambridge safety guidance HSD053C](https://www.safety.admin.cam.ac.uk/files/hsd053c.pdf)
- Halocarbons under NFPA 2001, in the 1996/2000-era editions described by NIST/industry papers [S]:
  - design concentrations up to the NOAEL are allowed in normally occupied spaces;
  - concentrations between NOAEL and LOAEL are allowed only if exposure can be limited to "X" min, where X is the PBPK-modelled time for blood levels to reach the LOAEL;
  - above-LOAEL concentrations are allowed in normally unoccupied areas with the same time limit.
  - The 1996-era NFPA prohibition of agents above the LOAEL was "the most notable difference" from ISO 14520. — [NIST-hosted papers](https://www.nist.gov/document/r0002163pdf), [NIST r9902724](https://www.nist.gov/document/r9902724pdf)
- Example PBPK table in NFPA 2001 (2018 edition, scraped copy): HFC-236fa allows 5.00 min at 12.5 % but only 0.49 min at 15.0 %. [S] — [Scribd copy of NFPA 2001-2018](https://www.scribd.com/document/691846883/NFPA-2001-2018-11)
- US EPA SNAP accepted 10.5 % as the HFC-227ea cardiotoxicity LOAEL (comparative design concentration about 7 %), and requires use "in accordance with the safety guidelines in the latest edition of the NFPA 2001 Standard". FK-5-1-12 was listed acceptable on 20 Dec 2002. [S] — [EPA SNAP total flooding agents (archived snapshot, Jan 2025)](https://19january2025snapshot.epa.gov/snap/substitutes-total-flooding-agents/index.html)
- Halocarbon decomposition: HFC-227ea decomposes on flames or surfaces hotter than about 700 °C into hydrogen fluoride (HF), carbonyl fluoride, CO and CO2. Faster detection limits decomposition products. Typical design concentrations are 6.25–9 %. [S] — [Australian NICNAS assessment](https://www.industrialchemicals.gov.au/sites/default/files/EX5%20Public%20Report%20PDF.pdf); [Wikipedia (low-grade source)](https://en.wikipedia.org/wiki/1,1,1,2,3,3,3-Heptafluoropropane)

**Safeguards required or recommended**
- NFPA 12 (CO2), per the EPA review of the 2000-era editions [P] — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf):
  - NFPA 12 "does not limit its use in occupied areas" but requires pre-discharge alarms and time delays, prevention of entry after discharge, and means of prompt rescue.
  - A **supervised "lock-out"** must prevent discharge "when persons not familiar with the system and its operation are present in a protected space".
  - The Annex lists further safeguards:
    - clear exit routes and emergency lighting with directional signs;
    - alarms that operate immediately on detection, "with the discharge of carbon dioxide and the activation of automatic door closures delayed for sufficient time to evacuate";
    - outward-swinging self-closing doors with panic hardware;
    - "continuous alarms at entrances … until atmosphere has been restored to normal";
    - odorizing the CO2, and warning signs;
    - immediate search by personnel with breathing apparatus;
    - drills;
    - prompt (forced) ventilation, with "care … to really dissipate hazardous atmospheres and not merely move them to another location" (CO2 is heavier than air);
    - mandatory evacuation before any testing or maintenance.
- Since the **2005 edition of NFPA 12**, new total-flooding CO2 systems are prohibited in normally occupied enclosures (exceptions are meant to be "very rare"). **Pneumatic** time delays and pneumatic pre-discharge alarms are mandatory on CO2 systems that pose a life-safety hazard, and lock-out valves must be supervised. Existing systems are being retrofitted. [S] — [Orr Protection, NFPA 12 changes](https://orrprotection.com/mcfp/co2-fire-prevention-safety-nfpa-12-impacts-of-changes); [Orr NFPA 12 bulletin, 19 Mar 2020](https://www.orrprotection.com/hubfs/NFPA%2012%20Bulletin_3_19_2020.pdf)
- A sprinkler-industry forum post says the 2005 revisions responded to fatal incidents in which a system was "locked out" electronically but discharged anyway. [S, low-grade source] — [sprinklerforum archive](https://www.mail-archive.com/sprinklerforum@lists.firesprinkler.org/msg20243.html)
- Marine CO2 and other regimes [P] — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf):
  - US Coast Guard (46 CFR 76.15): systems over 300 lb need an approved delayed discharge so that CO2 is not released for **at least 20 s** after the alarm. **Two separate manual controls** must be operated, i.e. two independent actuations.
  - SOLAS: "automatic release of gaseous fire-extinguishing medium shall not be permitted" (except local application).
  - Typical marine sequence: egress, close vents and doors, **head count**, master's permission, two-step manual release, a pneumatic time delay with about 3 min of CO2-powered alarm, then ventilation shutdown.
  - A Japanese car-park sequence uses a **20 s minimum** time delay.
  - Insurer IRI suggests a "supervised intermittent time delay" that acts only when personnel are present and allows discharge "only after an extended time delay".
- DGUV Information 205-026 (Oct 2024), the German occupational rule for gas-extinguishing systems. [P] — [DGUV 205-026](https://publikationen.dguv.de/widgets/pdf/download/article/3248)
  - **Hazard classes (GK).**
    - GK I: agent ≤ NOAEL and O2 ≥ 12 % (for CO2: below 5 %).
    - GK II: NOAEL to LOAEL and O2 ≥ 10 %.
    - GK III: LOAEL to LBK and O2 ≥ 8 %.
    - GK IV: ≥ LBK and/or O2 < 8 %.
  - **Alarm.**
    - At least 10 dB(A) above ambient noise, with optical signals where needed.
    - Energy reserve of at least 30 min.
    - GK III/IV need **two independent alarm devices** (separate energy, wiring, devices).
    - GK IV alarm and delay must work even under electrical interference.
  - **Delay devices** are mandatory for walk-in areas. *Electrical* delay devices are **not permitted in GK III and IV**.
  - **Pre-warning time (Vorwarnzeit).**
    - It must let anyone leave "from any point without haste". It must be at least **10 s**, and "30 s … proven in practice" for room protection.
    - It must apply to **every** automatic *or manual* release.
    - Even GK I needs it, to avoid panic and because doors opened during flooding impair extinguishing.
  - **Multiple small systems in one room.** If several object-protection systems in one room can together exceed the NOAEL, 5 % CO2 or drop O2 below 12 %, then either the first release must lock out the others, or the second release must trigger alarm and delay. This is a real-world rule against "locally valid but globally unsafe" sequences.
  - **Stop button (abort).** See section 3.
  - **Blocking device.**
    - It must *mechanically* reliably prevent outflow, and its state must be clearly indicated.
    - The system **must be blocked** when work prevents leaving within the pre-warning time (scaffolding, confined spaces) and **whenever non-instructed persons are present**. It may also be blocked during work that could cause a false trigger.
    - Only authorized persons may block or unblock, and fire protection must be ensured by other means while blocked.
  - **CO2 automatic release** with EN 54 detectors only after signals from **two independent detectors** ("Zweimeldungsabhängigkeit Typ B").
  - **Odorization** of CO2 is mandatory.
  - **Annual instruction** of everyone with access is required and must be documented.
- Agent delivery, hold time and venting:
  - Agents flood the room in about 10 s, except inert gases, which "are required to discharge in 60 sec". The concentration is held for 10 min. Venting is required for high-pressure inert gases. Gas refill takes 24–48 h, so some sites keep 2× reserve. [P] — [Consulting-Specifying Engineer, "Data center fire suppression", 1 May 2008](https://www.csemag.com/articles/data-center-fire-suppression/)
  - Hold time is commonly stated as **≥ 85 % of the adjusted minimum design concentration at the highest protected combustible, for ≥ 10 min**. [S, secondary study guide] — [open-exam-prep NFPA CFPE guide](https://open-exam-prep.com/study-guides/nfpa-cfpe/smoke-control-and-special-suppression/special-hazard-suppression-systems)
  - European/ISO practice often uses 80 %. [S] — [Hetrick, Fire Safety Journal paper (WPI)](https://combustionlab.wpi.edu/Publications/Hetrick_FSJ.pdf)
  - NFPA 2001 was revised in 2012 regarding a 60 → 120 s inert discharge time. [S] — [WPI thesis](https://digital.wpi.edu/downloads/n296x238j?locale=en)
- Regulatory churn by 2026 (state of the art):
  - 3M announced on 20 Dec 2022 that it would exit PFAS manufacturing, **including Novec 1230, by end-2025**. FK-5-1-12 remains SNAP-acceptable and is sold by other makers (e.g. Fike "SF 1230"). [S] — [Fike knowledge center](https://www.fike.com/knowledge-center/3m-novec-1230-discontinued-what-now/)
  - An Oct 2025 US DoD briefing lists FM-200 as "to be discontinued". [S] — [DoD/DENIX briefing on fluorinated fire suppression products](https://www.denix.osd.mil/cmrmp/denix-files/sites/14/2025/10/Briefing-on-Fluorinated-Fire-Suppression-Products.pdf)
  - EU F-gas Regulation (EU) 2024/573 entered into force on 11 Mar 2024. Its fire-protection prohibitions are in Annex IV; secondary summaries conflict (2025 vs 2033 dates). [S] — [European Commission](https://climate.ec.europa.eu/eu-action/fluorinated-greenhouse-gases/f-gas-legislation/f-gas-legislation_en); [EUR-Lex 2024/573](https://eur-lex.europa.eu/eli/reg/2024/573); [Cedrec summary](https://cedrec.com/r/news/0224-eu-tighten-up-legislation-on-f-gas-and-ozone-depleting-substances)

### Inferences
- **The exposure limits match a dose model.** Purser's hypoxia term (section 7) gives the time to incapacitation (FED = 1). Commercial exposure limits (5 min / 3 min / 30 s / 0) sit inside these times by factors of about 3–6, i.e. they are conservative versions of the same dose physics. A safety layer that tracks dose is therefore consistent with how the standards were built. (My calc.)
  - 12 % O2: ≈ 27.8 min.
  - 10 % O2: ≈ 9.4 min.
  - 8 % O2: ≈ 3.2 min.
- **Heavier-than-air agents pool.** HFC-227ea (7.3 kg/m³), FK-5-1-12 (13.9 kg/m³) and CO2 (1.84 kg/m³) are denser than air (≈ 1.2 kg/m³). They can collect in raised floors, pits and basements and flow into adjacent low spaces, as the EPA notes for CO2. A sensor at one height can therefore report "safe" while the breathing zone, or the room next door, is not. This is the real-world version of "measured to be safe does not mean physically safe".
- **IG-541's 8 % CO2 makes people breathe harder.** Purser's hyperventilation factor at about 4 % CO2 (the in-room level near IG-541 design concentrations) is ≈ 2.2. Anyone still inside during a fire would therefore take up CO/HCN about twice as fast. (My calc from the section 7 equations; interpretation, not a source claim.)
- **Fail-safe direction differs by device.** For the gas system, a fault in the abort/stop path must lead to *no* discharge (DGUV Annex 3 A3.5). For doors, a fault or power loss must lead to *unlocked* (NFPA 101, section 6). A safety layer should encode a per-actuator safe state, not one global default.
- **Abort semantics differ by country.** US release specs let a manual release station override aborts and the time delay ("immediate discharge"). DGUV requires the pre-warning time on *every* manual release. For an AI-agent-facing safety layer, the DGUV semantics are the defensible choice: no "release now" command skips the countdown.

### Gaps
- I did not read current NFPA 2001 (2022/2025 ed.) or NFPA 12 text. The exact clause numbers for pre-discharge alarm, time delay, lock-out, the "normally occupied/unoccupied/unoccupiable" definitions and the current halocarbon PBPK tables remain unverified.
- I did not access ISO 14520-1 or EN 15004-1 text. Their time-delay, lock-off and safety clauses (and how they differ from NFPA) could not be confirmed beyond the 1996-era comparison. VdS 2380/2381/2093 were not accessed.
- FK-5-1-12 typical design concentrations were not found in a reliable source.
- I could not confirm the exact EU 2024/573 Annex IV dates for fire protection or the status of HFC-227ea.

---

## 2. Documented casualties and costly failures (presentation hooks)

### Takeaway
People are killed by suppression systems mostly during maintenance, testing and accidental release, not during real fires. Data-center *fires* since 2021 cluster in power rooms (UPS, batteries, inverters). In those fires, the decisive and controversial actions are **cutting power** and **applying water**, which are exactly the asset-vs-safety trade-offs the safety layer must arbitrate. Several outages were caused or prolonged by safety shutdowns (power cut) or by protecting hardware too long (refusing water).

### Cited Findings
**CO2 system casualties (EPA 2000)** [P] — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- 1975–2000: **51 incident records, 72 deaths, 145 injuries** from discharges of CO2 extinguishing systems. Before 1975: 11 records, 47 deaths, 7 injuries (20 of them in England pre-1963, cause unknown). Table 2 totals: **62 incidents, 119 deaths, 152 injuries**. All CO2 deaths were asphyxiation. The data are likely incomplete because there is no reporting duty.
- "Accidental exposure to carbon dioxide during maintenance or testing was found to be the largest cause of death or injury." Accidents rarely occur during fires, because delays and alarms work then. The causes were:
  - inadvertent actuation without adequate procedures;
  - not following procedures;
  - low proficiency of nearby personnel, e.g. touching, hitting or stepping on actuators.
- Incidents occurred in "data processing centers", nuclear plants, airplanes, garages and other facilities. Marine incidents are disproportionate.
- **French data processing center, 25 Dec 1986: 1 killed.** "The operator activated the CO2 extinguishing manual trigger switch instead of an automatic-manual rocker switch" (Gros et al. 1987).
- **Dresden Sempergalerie, 14 Jan 1993: 2 killed, 10 injured.** A faulty installation let a climate technician pick the CO2 release button, and 3,700 kg was released in 11 min.
- Germany's good record is attributed to certified installers, VdS approval and annual expert inspection.

**More recent CO2 incidents (Korea)** [S]
- Geumcheon-gu, Seoul construction site, 23 Oct 2021: CO2 suppressant released in the 3rd basement. Initially 2 dead and 9 injured, later 3 deaths confirmed as CO2 poisoning. Police tentatively concluded a worker activated the system, and "there were people near the switch at the time". — [Asia Economy 23 Oct 2021](https://www.asiae.co.kr/en/article/2021102313384310684); [Asia Economy 26 Oct 2021](https://www.asiae.co.kr/en/article/2021102614245677830); [Asia Economy 25 Oct 2021](https://www.asiae.co.kr/en/article/2021102512371125102)
- Samsung Giheung plant, Sept 2018: CO2 leak in a basement fire-equipment area; contractor deaths and injuries reported. There was also a similar 2014 CO2 death at Samsung Suwon. — [Korea Times, Sept 2018](https://www.koreatimes.co.kr/www/tech/2018/09/133_255029.html)
- Hongseong building, Apr 2024: CO2 discharge from a suppression system, 6 workers moderately injured. — [Asia Economy, 20 Apr 2024](https://www.asiae.co.kr/en/article/2024042014341652045)

**Accidental or test discharges that damaged IT**
- **ING Bank Bucharest, 10 Sep 2016.** A *test* of the Inergen (IG-541) system produced noise "louder than 130 dB". The vibration made HDD read/write heads skid off tracks. Card, ATM and internet banking in Romania were down **10 hours**. [P] — [The Register, 12 Sep 2016](https://www.theregister.com/2016/09/12/fire_fighting_vibrations_ing_banking_crash/)
- Siemens researchers had described HDD disruption from inert-gas releases in a white paper the year before. [S] — [Motherboard/Vice](https://motherboard.vice.com/read/a-loud-sound-just-shut-down-a-banks-data-center-for-10-hours)
- Siemens now markets a "Silent Nozzle" that "eliminates the peak at the beginning of a discharge and lowers the noise level significantly" (vendor claim). [S] — [Siemens Sinorix Silent Extinguishing](https://www.siemens.com/en-gb/products/sinorix/silent-extinguishing-inert-gas/); [Siemens white paper page](https://resources.sw.siemens.com/en-GB/white-paper-silent-extinguishing/)

**Major data-center fires**
- **OVHcloud SBG2, Strasbourg, 10 Mar 2021, 00:46**, per the Bas-Rhin fire-service report as reported by The Register on 22 Mar 2022. [P] — [The Register](https://www.theregister.com/2022/03/22/ovhcloud_fire_datacenter_report/)
  - The fire started in an electrical inverter in the first-floor energy room, with "electric arcs of more than one meter".
  - There was **no electrical cutoff mechanism**. Utility staff arrived at about 01:20 and cut power at about 03:29 (≈ **2 h**).
  - There was **no automatic extinguishing system**, a wooden ceiling rated for only 1 h, and two inner courtyards that acted as "fire chimneys". Lead batteries produced toxic fumes. Firefighters measured 400 °C.
  - SBG2 was destroyed and SBG1 damaged.
  - The French BEA-RI report (May 2022) confirmed the start in the power room, suggested a possible water leak on an inverter, gave no conclusive cause, and noted the batteries were **lead-acid**. [S] — [DCD on BEA-RI report](https://datacenterdynamics.com/en/news/ovhcloud-sbg2-fire-report-reveals-water-was-detected-near-power-inverters)
  - About 3.6 million websites were reportedly affected. [S, secondary] — [Gigazine 24 Mar 2022](https://gigazine.net/gsc_news/en/20220324-ovhcloud-fire-report/)
- **SK C&C Pangyo (Kakao), 15 Oct 2022.**
  - The fire broke out at 15:19 in the battery room on basement level 3. The government probe (6 Dec 2022) found the battery monitoring system failed to detect early signs. The installed extinguishing system "was not effective against a fire caused by lithium-ion batteries", and SK C&C was ordered to install a suitable one. [S] — [ICT Ministry probe (Daum, 6 Dec 2022)](https://v.daum.net/v/20221206164647248); [DCD](https://datacenterdynamics.com/en/news/sks-li-ion-batteries-blamed-for-data-center-fire-behind-kakao-outage)
  - Power was cut at about **15:22 "for safety reasons"**. The fire department required all power off "to avoid a short circuit" before using water. About **32,000 Kakao servers** stopped although not burned. [S] — [Asia Economy, 15 Oct 2022](https://www.asiae.co.kr/en/article/2022101522123810752); [Korea Times, 16 Oct 2022](https://www.koreatimes.co.kr/amp/southkorea/society/20221016/fire-at-data-center-causes-unprecedented-massive-service-disruption)
  - Kakao was down **127 h 30 min**, partly because backup switchover authority ran through the burned site. [S] — [Asia Economy, 7 Dec 2022](https://cm.asiae.co.kr/en/article/2022120709582094597)
  - Batteries were not separated from the UPS by design, and the site had passed 57 safety inspections that excluded the failed UPS. [S] — [Asia Economy design](https://www.asiae.co.kr/en/article/2022102110374674148); [Asia Economy inspections](https://www.asiae.co.kr/en/article/2022102110161623742)
- **Digital Realty SIN11, Singapore, 10 Sep 2024.**
  - A Li-ion battery fire (explosion and fire) broke out in third-floor battery rooms. All personnel were evacuated by 08:15, with no injuries.
  - SCDF rules (since June 2020) require ESS on the ground floor; the 2016 building predated them.
  - Alibaba Cloud AZ-C was hit. "Due to ongoing water spraying … the server room had begun to experience water accumulation and leaks, posing a risk of electrical short circuits." [S] — [The Register, 10 Sep 2024](https://www.theregister.com/2024/09/10/digtal_realty_singapore_datacenter_fire/); [DCD](https://datacenterdynamics.com/en/news/lithium-ion-fire-causes-emergency-power-shutdown-at-digital-realty-data-center-in-singapore); [EPRI failure DB](https://storagewiki.epri.com/index.php/Failure_Event_-_Singapore_-_10_Sep_2024); [Profit/Pakistan Today, 11 Sep 2024](https://profit.pakistantoday.com.pk/2024/09/11/alibaba-cloud-services-disrupted-by-singapore-datacenter-fire)
- **Digital Realty PDX11, Hillsboro (X outage), 22 May 2025.** The fire was first reported in a backup-battery room; Digital Realty later said it was electrical (a UPS/power cabinet), not Li-ion. No injuries. [S] — [EPRI failure DB](https://storagewiki.epri.com/index.php/Failure_Event_-_US,_OR,_Hillsboro_-_22_May_2025); [aitopics/news](https://aitopics.org/doc/news:8AE8618F)
- **NIRS Daejeon (Korean government), 26 Sep 2025**, per the Board of Audit and Inspection report of **7 Sep 2026** (18 violations). [P] — [Asia Economy, 7 Sep 2026](https://view.asiae.co.kr/en/article/2026090710145353550)
  - Sparks occurred at about 20:16 between battery racks 4 and 5 during Li-ion battery relocation in computer room 7-1. **Only 1 of 8 battery racks had been powered down**, and cable end terminals were not insulated.
  - Dismantling was done by firms not registered for electrical work after illegal subcontracting. There was no work plan and no manufacturer support.
  - The manual required cutting power and laying **waterproof tarps** before the brigade arrived; this was not done in the first 10 min.
  - **Full-scale water suppression began only at 23:13, ≈ 3 h after ignition, "because the agency asked firefighters not to use water".** The fire burned ≈ **22 h** and the computer room was destroyed.
  - **709 information systems** were halted (early reports said 647). Only 54 (7.6 %) had separate disaster recovery; 237 of 690 backup units were in the same rooms as the originals.
  - Estimated loss was KRW 35.11 bn. The last fire drill lasted about 10 min, tested only smoke detectors and included no Li-ion training.
- NIRS background [S]: thermal runaway in Li-ion UPS batteries (LG Energy Solution) in a converted telephone exchange; 234–400 batteries affected depending on source. — [Korea Times, 28 Sep 2025](https://www.koreatimes.co.kr/business/companies/20250928/govt-lg-face-scrutiny-after-state-data-center-fire); [pv magazine, 1 Oct 2025](https://www.pv-magazine-australia.com/2025/10/01/south-korea-hit-by-digital-pearl-harbor-as-aging-battery-sparks-data-centre-fire); [Uptime Institute analysis](https://intelligence.uptimeinstitute.com/entity_pdf/node/153512/pdf)
- **NorthC Almere (NL), 7 May 2026.** [P] — [The Next Web, 7 May 2026](https://thenextweb.com/news/northc-data-centre-fire-almere-dutch-infrastructure)
  - The fire started at about 08:30 and was a GRIP-1 major incident within 40 min. Everyone was evacuated, with no injuries.
  - The emergency power installation was lost.
  - Utrecht University, SURF, healthcare billing and public-transport control rooms were disrupted; bus drivers' emergency buttons stopped working.
  - Residents got an **NL-Alert to close windows and doors and switch off ventilation**, and an airport crash tender cooled an on-site diesel tank.
  - The cause was under investigation, with power infrastructure suspected.
- **STT GDC / Tata, New Delhi, June 2026.** A Li-ion battery-room fire. Google said a third-party facility "required an emergency power shutdown of networking equipment", and a customer feared losing 20 years of data. [S] — [Business Today, 24 Jun 2026](https://www.businesstoday.in/latest/corporate/story/delhi-data-centre-fire-raises-fears-of-data-loss-disrupts-cloud-services-report-539052-2026-06-24); [Uptime Institute Update 510, Jul 2026](https://intelligence.uptimeinstitute.com/resource/mitigating-lithium-ion-fire-risks-review)
- Global Switch London, Jan 2026: 60 firefighters were called to a "small fire". [S] — [W.Media](https://w.media/?p=37056)
- An industry tracker counts reported data-center fire/outage incidents rising from 8 (2024) to 20 (2025) and 19 (2026 so far), with battery/UPS rooms prominent. Its methodology is unknown. [S] — [Baxtel](https://baxtel.com/news/data-center-fires-and-power-outages-have-doubled-since-2024)

### Inferences
- **Five recurring patterns**, each mapping to an interlock in the final list:
  1. Fires start in the power chain.
  2. Cutting power is necessary for responder safety but is itself the outage (Kakao).
  3. Holding back water to protect equipment can turn a contained fire into a total loss (NIRS).
  4. Maintenance on energized equipment, or near release devices, is the classic trigger (EPA statistics, NIRS, Geumcheon).
  5. A suppression *test* can do more damage than the fire it guards against (ING).
- The challenge hint "safety must not shut down the whole facility" has a real precedent: in Kakao's case one battery room's safety power cut took 32,000 servers dark.

### Gaps
- I found no aggregate casualty statistics for inert-gas or halocarbon systems comparable to the EPA CO2 review.
- An older figure of "146 deaths" (attributed to a 1998 ICF conference paper) appeared in garbled search text and could not be verified. Use the EPA 2000 Table 2 numbers.
- I did not research the widely cited March 2016 Bangkok bank-headquarters accidental suppression-agent release (multiple deaths reported). Verify it before use.
- For Kakao, whether firefighters themselves cut power, and the exact fire duration (one report: ≈ 8 h), are from search summaries only.
- The causes of the NorthC and Delhi 2026 fires are still under investigation. OVH's cause was never conclusively determined.

---

## 3. Detection and confirmation: cross-zoning / double knock, VESDA alarm stages, sequence of operations

### Takeaway
Real panels escalate in stages:
1. A very early pre-alarm (aspirating smoke detection, "Alert") notifies people.
2. A first fire signal sounds the alarm and shuts fans and dampers.
3. A second, *independent* fire signal (cross-zoning / double knock) starts the pre-discharge countdown, with abort possible.
4. Discharge, then hold, ventilation and re-entry control.

Two-signal confirmation exists to cut false discharges (ING-type damage, maintenance accidents). The time delay and abort exist to give humans a veto and an exit.

### Cited Findings
- **Typical computer-room sequence.**
  - The first detector causes "local and remote alarm indication, fan shutdown, door and damper closure, and other miscellaneous auxiliary functions through interlocks with building systems".
  - The second detector (cross-zoned) "causes a distinctive local audible signal and initiates a time delay during which agent release and computer power shutdown may be aborted". [S, US military/utilities manual excerpt, date unknown] — [tpub utilities manual](https://tpub.com/utilities/48.htm)
- **Cross-zoning in data centers.** Two smoke detectors in the same area on separate circuits must both activate before release. This reduces accidental discharges and gives staff a chance to intervene. Only smoke detectors are cross-zoned, not heat detectors. Under NFPA 75, detection is required above the suspended ceiling and below the raised floor, and manual pull stations go within 5 ft of each exit (NFPA 72). [P] — [CSE, 1 May 2008](https://www.csemag.com/articles/data-center-fire-suppression/)
- In Germany, CO2 systems with EN 54 detectors may release automatically only on signals from **two independent detectors** ("Typ B" two-detector dependency). [P] — [DGUV 205-026](https://publikationen.dguv.de/widgets/pdf/download/article/3248)
- **Abort and manual release semantics (US specs and panels).**
  - Abort switches delay discharge only while held. "Release of hand pressure on the switch will cause agent discharge if the discharge time delay has expired." [S] — [FM-200 spec (Scribd)](https://www.scribd.com/doc/289224518/212200-CleanAgent-Xi)
  - "Manual Releasing Station activation shall override any abort station", and manual release causes immediate shutdown of air and power circuits. [S] — same spec
  - On one panel, releasing abort resumes the countdown, and pressing abort with no pre-discharge running raises a trouble signal. [S] — [Potter PFC-6075R manual](https://www.manualsdir.com/manuals/708728/potter-pfc-6075r.html?page=96)
  - Abort only pauses while held and cannot stop a manual release. [S] — [University of Colorado EHS handout](https://www.colorado.edu/ehs/media/349)
- **Abort semantics (DGUV stop button, Annex 3).** [P] — [DGUV 205-026](https://publikationen.dguv.de/widgets/pdf/download/article/3248)
  - It is effective **only during the pre-warning time** and **only while continuously pressed**.
  - Flooding starts immediately on release, but the stipulated pre-warning time must still be honoured, and the alarm keeps sounding.
  - Activation must be shown at a **permanently staffed location**.
  - In EDP areas with raised floors over 20 m² that can be flooded separately or together, the stop button must act on **all** flooding zones.
  - **A fault in the stop-button wiring or the stop valve must make discharge impossible**, and the fault must be displayed.
  - While held, the room may be entered **only to rescue people**. A stop button makes sense when at least two people are present to help.
- **VESDA (aspirating smoke detection).**
  - Detectors offer four individually configurable thresholds per sector: **Alert, Action, Fire 1, Fire 2**. [P/S] — [Kidde VESDA-E VES data sheet](https://kidde.com/fire-safety/en/au/media/37193_00_Kidde_VESDA-E_VES_TDS_A4_IE_lores_tcm516-183172.pdf)
  - Vendors say the levels can trigger staged responses, "from adjusting air conditioning up to starting a suppression release". [S] — [Honeywell VESDA brochure](https://www.securityandfire.honeywell.com:443/-/media/Files/Notifier/Brochures/11273_14_vesda_product_line_brochure_a4_8pg_lores_pdf.pdf)
- **Xtralis IT/server-room test demonstration (Oct 2008).** [P] — [Xtralis, *IT/Server Room Fire Tests Demonstration*](https://xtralis.com/file/559)
  - Thresholds were set at Alert **0.03 %obs/m**, Action **0.065**, Fire 1 **0.1**, Fire 2 **2.0**. Point detectors were set to 1.4 %obs/m with 5 s verification.
  - Notification: Alert → SMS pre-alarm; Fire → strobes and sounders.
  - Maximum sample transport times were 8–20 s.
  - VESDA at ceiling and return air detected low-energy fires "within two minutes", and in-cabinet VESDA in 30–60 s. "Point (spot-type) detectors did not detect smoke from tests performed in most locations." Smoke typically peaked at only 0.1–0.2 %obs/m.
- A maximum sampling transport time of 120 s is cited for very early warning detection. [P] — [CSE 2008](https://www.csemag.com/articles/data-center-fire-suppression/)
- Li-ion off-gas detection can precede smoke by minutes (details in section 8). [S] — [FM](https://www.fm.com/insights/what-businesses-should-know-about-lithium-ion-off-gas-detection); [Xtralis Li-ion paper](https://xtralis.com/file/11682)

### Inferences
- **Draft cause-and-effect matrix for the simulator** (my synthesis of the sources above, not a standard):

| Stage | Trigger (per rack) | Effects |
|---|---|---|
| ALERT | Rising smoke or off-gas | Log and notify operator; no actuator lockouts yet |
| ACTION | Persistent rise | Prepare: verify occupancy, pre-position HVAC |
| FIRE 1 | First fire signal | Alarm + evacuation light ON, door unlocks forced, zone HVAC/dampers off |
| FIRE 2 / confirmed | Second independent signal | Start countdown (≥ 30 s), zone power trip at end of countdown |
| DISCHARGE | Countdown expired with zone verified empty | Gas discharge |
| HOLD | ≥ 10 min after discharge | Exhaust locked off |
| VENTILATE | After hold | Exhaust on, to outside |
| VERIFY | Fresh, good-quality readings | Measured atmosphere OK |
| ALL-CLEAR | Verification passed | Normal operation |

- "Double knock" maps naturally onto the simulator's noisy, drifting, sometimes-stale sensors. Require agreement of two *independent* channels (different sensor types or levels) with good quality and persistence over N ticks before any irreversible action. Reversible "warning" actions (alarm, lights, unlock) can run on one signal.

### Gaps
- No standard prescribes which VESDA level must trigger which action; it is site-specific in the fire engineer's cause-and-effect matrix.
- NFPA 72 cross-zoning text and EN 54-20 sensitivity classes were not read.
- Typical US abort-switch modes (often called UL / IRI / NYC / "AHJ" modes) were not confirmed from a primary source.

---

## 4. Water-based protection, IT power disconnection (EPO; NFPA 75/76; NEC 645) and the electrocution vs water-damage trade-off

### Takeaway
Data centers usually combine a gaseous system (3-D coverage, no residue) with pre-action sprinklers as backup, because most jurisdictions require water. Pre-action (single or double interlock) keeps pipes dry until detection. Codes link power disconnection to suppression: NFPA 75 disconnects IT power when gas floods, and NEC 645.10 requires a disconnect for IT equipment and dedicated HVAC, **by room or by designated zone**. Emergency power off (EPO) is controversial because it trades a certain outage for responder safety. The fires show both failure modes: power not cut (OVH: 2 h, arcs over 1 m; NIRS: racks live during work) and water withheld (NIRS: ≈ 3 h delay → total loss).

### Cited Findings
- **Pre-action sprinklers.** Pipes are dry until detection. [P] — [CSE 2008](https://www.csemag.com/articles/data-center-fire-suppression/)
  - *Single interlock*: detector activation admits water, which discharges only where a sprinkler bulb or link fuses.
  - *Double interlock*: water enters only with **both** detection and loss of air pressure from a fused head.
  - A small leak causes a supervisory alarm while the pipes stay dry.
  - Accidental water discharge can cause major IT damage, which pre-action mitigates.
  - Typical data centers use both gas and water, with sprinklers as the backup "if gas fails to suppress the fire".
- **Water mist.** 100–120 µm droplets, less water than sprinklers. UL listing for data centers requires stainless steel pipe against microbiologically influenced corrosion. [P] — [CSE 2008](https://www.csemag.com/articles/data-center-fire-suppression/)
- **NEC 645.10 and NFPA 75.** [P] — [EC&M, "Emergency Power Off Systems Explained", M. Danowski, 16 Jul 2018](https://www.ecmweb.com/design/article/20903758/emergency-power-off-systems-explained)
  - 645.10: "An approved means shall be provided to disconnect power to all electronic equipment in the information technology room **or in designated zones within the room**." A similar means must disconnect all dedicated HVAC and close required fire/smoke dampers.
  - **645.10(B) "Critical Operations Data Systems"** may omit remote disconnect (EPO) controls if all of these hold:
    - an approved procedure for removing power and air movement exists;
    - qualified personnel are continuously available to advise responders;
    - smoke detection and an approved suppression system are installed;
    - cabling conditions are met.
  - **NFPA 75 §8.4.2.1** (edition cited circa 2017): power to all electronic equipment shall be disconnected when a gaseous total-flooding system activates, "unless the risk considerations outlined in Chapter 4 indicate the need for continuous power".
  - **NFPA 75 §8.4.5**: air-handling systems that would exhaust the agent must be interlocked to shut down. Supplemental units that exhaust air or bring in outside air generally shut down. Primary cooling units usually do not, unless agent quantity does not protect their plenums.
  - EPO causes "significant anxiety and concern" because it weighs critical service disruption against risk to life and property.
- In the 2026 NEC, former 645.4 became 645.5 (Article 722 cross-references), and EPO rules were reportedly not tightened. [S, forum, low-grade] — [Building Code Forum](https://www.thebuildingcodeforum.com/forum/threads/understanding-the-2026-nec-changes-to-article-645.38834/latest)
- **Incidents showing the trade-off.**
  - OVH: no electrical cutoff and ≈ 2 h to cut power while arcs over 1 m were present. [P] — [The Register 2022](https://www.theregister.com/2022/03/22/ovhcloud_fire_datacenter_report/)
  - Kakao: power cut 3 min after ignition; firefighters required power off to avoid short circuits before using water. [S] — [Asia Economy](https://www.asiae.co.kr/en/article/2022101522123810752)
  - Singapore 2024: water accumulation and leaks during firefighting raised short-circuit risk. [S] — [Profit/Pakistan Today](https://profit.pakistantoday.com.pk/2024/09/11/alibaba-cloud-services-disrupted-by-singapore-datacenter-fire)
  - NIRS 2025: the manual required power cut plus waterproof tarps; water was delayed ≈ 3 h at the operator's request; fire lasted 22 h; room destroyed. [P] — [Asia Economy, 7 Sep 2026](https://view.asiae.co.kr/en/article/2026090710145353550)
- **Li-ion specific water vs gas guidance conflicts.**
  - A search summary attributes to FM's data-center data sheet a recommendation of FM-Approved **water mist** where Li-ion battery backup units are present. [S; exact FM document not opened] — [FM insights page](https://www.fm.com/insights/what-businesses-should-know-about-lithium-ion-off-gas-detection)
  - An HKA expert article says FM DS 5-32 "reportedly" states *not* to use clean agent or water mist. [S] — [HKA, P. Van Gorp, Apr 2024](https://www.hka.com/article/navigating-data-centre-fire-protection-understanding-lithium-ion-li-ion-battery-hazards/)
  - These two claims conflict.

### Inferences
- **The engineering compromise is zoning.** Disconnect power and HVAC **only in the affected zone** (NEC 645.10 explicitly allows "designated zones"), apply water only where fire is confirmed (pre-action), and keep the rest of the facility running. That is exactly the "safety must not shut down the whole facility" requirement.
- **Water ↔ power sequencing.** Real responders want power off *before* water, because of electrocution and short circuits. If water is the only effective agent (gas failed, re-ignition, Li-ion), refusing water to protect hardware is the worse choice (NIRS).
- **Human safety ranking.** In the sim, the hazards rank roughly: gas discharge with a person inside (seconds to minutes, lethal) > smoke/heat exposure while egress is blocked > electrocution risk from water on energized gear (relevant to people in the rack zone) > hardware loss. This is my ordering, consistent with the 80/20 scoring.

### Gaps
- I did not read NFPA 13 pre-action requirements, NFPA 75-2024 or NFPA 76 text, or FM DS 5-32 (current edition). The exact current clause wording on power disconnect and the Li-ion recommendations is unverified.
- No quantitative electrocution-risk thresholds for sprinkler water on energized IT were found.

---

## 5. HVAC and smoke management: shutdown and dampers, agent retention during hold, post-discharge exhaust, recirculation, pressure relief, oxygen supply

### Takeaway
On detection, real systems stop air movement in the affected zone and close dampers, so smoke is not recirculated and agent is not exhausted. During the hold (≈ 10 min, ≥ 80–85 % of design concentration), anything that exhausts or dilutes the agent must stay off. Afterwards, ventilation is mandatory before re-entry, but it must not just move the hazard to another occupied space. Primary cooling units are usually not shut down facility-wide.

### Cited Findings
- **First-alarm interlocks.** The first detector triggers fan shutdown and door/damper closure. [S] — [tpub manual](https://tpub.com/utilities/48.htm)
- Duct smoke detectors signal the panel to shut down the AHU and control fans and dampers. The IBC requires duct detectors for return/exhaust plenums over 2,000 cfm in high-rises, and commissioning verifies AHU shutdown. [P] — [CSE 2008](https://www.csemag.com/articles/data-center-fire-suppression/)
- **NFPA 90A thresholds** (secondary/code-adoption texts):
  - supply-side detectors "downstream of the air filters and ahead of any branch connections in air supply systems having a capacity greater than 944 L/s (2000 ft³/min)";
  - return-side detection where shared returns exceed 2,000 cfm;
  - jurisdictions differ (some cite 15,000 cfm for return risers). [S] — [Arden Hills NFPA 90A table](https://cityofardenhills.org/DocumentCenter/View/5956/Duct-Detector-Unit-Requirements---NFPA-90A-PDF); [Washington WAC 51-52-0606](https://lawfilesext.leg.wa.gov/law/WAC/WAC%20%2051%20%20TITLE/WAC%20%2051%20-%2052%20%20CHAPTER/WAC%20%2051%20-%2052%20-0606.htm); [NC OSFM interpretation](https://www.ncosfm.gov/mechanical/060622-smoke-detector-common-supply-and-return-air-systems-0/open)
- **NFPA 75 §8.4.5** interlocks air handling that would exhaust agent. NEC 645.10 disconnects dedicated HVAC and closes fire/smoke dampers. Primary cooling usually keeps running. [P] — [EC&M 2018](https://www.ecmweb.com/design/article/20903758/emergency-power-off-systems-explained)
- **Hold time.** 10-minute hold. [P] — [CSE 2008](https://www.csemag.com/articles/data-center-fire-suppression/). Commonly ≥ 85 % of design concentration at the top of protected equipment for ≥ 10 min (NFPA) or 80 % (ISO practice). [S] — [open-exam-prep](https://open-exam-prep.com/study-guides/nfpa-cfpe/smoke-control-and-special-suppression/special-hazard-suppression-systems); [Hetrick FSJ](https://combustionlab.wpi.edu/Publications/Hetrick_FSJ.pdf)
- **Pressure relief.** Venting is required with high-pressure inert gases, and rooms must be airtight (doors, floor and ceiling penetrations sealed). [P] — [CSE 2008](https://www.csemag.com/articles/data-center-fire-suppression/)
- **Doors during flooding.** Opening doors during flooding impairs extinguishing, which is one reason for a pre-warning time even in low-hazard classes. Doors to adjacent rooms must prevent agent ingress; adjacent rooms at risk are added to the hazard area. [P] — [DGUV 205-026 §5.4.2 note, §5.9](https://publikationen.dguv.de/widgets/pdf/download/article/3248)
- **Post-discharge ventilation.** [P] — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf); [DGUV 205-026 §6.7](https://publikationen.dguv.de/widgets/pdf/download/article/3248)
  - NFPA 12 Annex: "prompt ventilation … Forced ventilation will often be necessary. Care should be taken to really dissipate hazardous atmospheres and not merely move them to another location."
  - DGUV: flooded rooms *must* be ventilated before re-entry without endangering people in adjacent rooms or outside. Ventilation is done only by instructed persons, with respiratory protection if they must enter. A written ventilation concept is required, and low-lying areas generally need extraction.
- **Outside hazard.** NorthC 2026: residents were told by NL-Alert to close windows and turn off ventilation. Smoke management extends beyond the building. [P] — [The Next Web](https://thenextweb.com/news/northc-data-centre-fire-almere-dutch-infrastructure)
- **Li-ion off-gas.** NFPA 855 calls for continuous gas detection alongside exhaust ventilation. Explosion venting and 2-h rated construction are also used. [S] — [DCD opinion](https://www.datacenterdynamics.com/en/opinions/the-biggest-threat-to-todays-data-centers-is-in-the-battery-room/)

### Inferences
- **Exhaust fan conflicts by phase.**

| Phase | Exhaust ON helps | Exhaust ON hurts | Verdict |
|---|---|---|---|
| Before any discharge, Li-ion off-gas (no flame) | Dilutes flammable H2/CO, so lower explosion risk | – | ON (NFPA 855 logic) |
| Smoky fire with people evacuating | May keep egress tenable | Feeds oxygen to the fire; may pull smoke along egress paths | Depends on geometry; inference, no source found |
| During gas pre-discharge or hold | – | Removes agent, so re-ignition; may push agent into occupied areas | OFF, except to save a trapped person |
| After hold | Restores O2 for re-entry | Can shift agent or smoke into neighbours | ON, toward outside, with neighbours checked |

- **HVAC shutdown is a local action with global side effects.** Shutting HVAC in one rack zone stops smoke recirculation (good). Shutting it in all zones overheats healthy racks (bad for assets and for the "no full shutdown" rule). The safety layer needs a facility-level budget on how many zones may lose cooling at once.

### Gaps
- Smoke-control standards (NFPA 92, EN 12101) and quantitative data on how much exhaust flow accelerates rack-fire growth were not researched.
- No source quantified agent-concentration decay versus leakage area for typical rooms (normally done by door-fan integrity testing).

---

## 6. Doors and egress: free egress, fail-safe locks, delayed egress, and the conflict between agent retention and evacuation

### Takeaway
Codes are unambiguous: occupants must always be able to get *out*. Electrically locked egress doors must unlock on fire alarm, sprinkler activation and power loss (fail-safe). Delayed-egress locks may hold a door at most 15 s (30 s with approval) after a push. In Germany, doors on escape routes must open in the direction of escape and be openable from inside at any time without tools. Keeping doors *closed* (self-closing, hold-open releases) serves agent retention and smoke containment. Keeping them *locked* against egress is never acceptable when people may be inside.

### Cited Findings
- **NFPA 101 delayed egress.** [S, trade/regulator summaries of 2012–2024 editions] — [U-Michigan memo quoting NFPA 101-2012](https://www.med.umich.edu/facilities/plan/dg/doc/memo_16May16.pdf); [iDigHardware, Jun 2026](https://idighardware.com/2026/06/decoded-delayed-egress-locks/); [iDigHardware timer](https://idighardware.com/2015/07/delayed-egress-timer/); [iDigHardware NFPA vs IBC](https://idighardware.com/?p=32801); [iDigHardware power loss](https://idighardware.com/?p=19508); [Minnesota fire code §1010](https://www.dli.mn.gov/sites/default/files/pdf/2020-fire-code-Section-1010-Doors.pdf)
  - An irreversible release within **15 s** (up to **30 s** with AHJ approval), started by a force of ≤ 15 lbf applied for ≤ 3 s.
  - **Immediate release on activation of the fire alarm or sprinkler system** and on loss of power.
  - Signage "PUSH UNTIL ALARM SOUNDS / DOOR CAN BE OPENED IN 15 SECONDS".
  - NFPA wording is "within 15 seconds"; the IBC says "not more than".
- **Sensor-release of electrically locked egress doors** (NFPA 101 7.2.1.6.2, the former "access-controlled egress"). [S] — [iDigHardware, access control code requirements](https://idighardware.com/2013/03/code-requirements-for-doors-with-access-control/); [NFPA 101 A2026 First Draft report](https://docinfofiles.nfpa.org/files/AboutTheCodes/101/101_A2026_SAF_MEA_FD_FRReport.pdf); [Austin FD locking guideline](https://austintexas.gov/sites/default/files/files/Fire/FireMarshal/AFD%20Electrical%20Locking%20System%20Guideline.pdf)
  - Unlock on sensor signal or loss of power to sensor or lock.
  - A manual release device must give "direct interruption of power to the lock – independent of the access control system electronics", and the door "shall remain unlocked for not less than 30 seconds".
  - Unlock on fire alarm activation.
  - Sources recommend that locks and the fire alarm share standby power so they coordinate. [S] — [iDigHardware](https://idighardware.com/?p=31648)
- **NFPA 12 Annex (CO2).** "Only outward swinging, self-closing doors at exits from hazardous areas, and, where such doors are latched, provision of panic hardware." Automatic door closure is delayed until evacuation time has passed. [P] — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- **DGUV 205-026 (Germany).** [P] — [DGUV 205-026](https://publikationen.dguv.de/widgets/pdf/download/article/3248)
  - Doors to flooding/hazard areas are **self-closing**. On escape routes they **open in the escape direction** and are "von innen jederzeit leicht und ohne fremde Hilfsmittel zu öffnen" (easily openable from inside at any time, without tools).
  - Hold-open devices must ensure self-closing on release, and doors must be **closed before the end of the pre-warning time**.
  - Rooms whose only escape route passes through a flooding area are treated as part of it (alarm and delay).
  - Assembly points per ASR A2.3 are used to detect missing persons after evacuation.
  - The extinguishing alarm may be switched off only once unauthorized entry is prevented, e.g. by locking the *accesses*, and this must be kept up until ventilated.
- **ASR A2.3 (German workplace rule) maximum escape-route length** (straight line; the actual path may be ≤ 1.5× this). [S, 2007 text and 2014 summary; check the current edition] — [ASR A2.3 (2007) PDF](https://www.gm.th-koeln.de/~werkst/sicherheit/richtlinien/asr-A2-3.pdf); [Schadenprisma 2014](https://www.schadenprisma.de/wp-content/uploads/pdf/2014/sp_2014_4_2.pdf)
  - 35 m in general.
  - 35 m in fire-hazard rooms *with* automatic extinguishing; 25 m in fire-hazard rooms *without*.
  - 20 m in rooms with toxic substances; 20 m in explosion-hazard rooms; 10 m in rooms with explosive substances.
- **Evacuation during discharge.** It is "particularly difficult once discharge begins because of reduced visibility, the loud noise of discharge, and the disorientation" (CO2). [P] — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)

### Inferences
- **Fail-safe vs fail-secure.** For any egress door in the sim, the safe state is unlocked (fail-safe). The only acceptable "lock" while a fire is possible is the post-evacuation case: the room is verified empty, the lock prevents *entry from outside*, and egress from inside stays free. If the sim's lock is bidirectional, the safety layer should treat any lock in a hazard state as forbidden when occupancy is not verified zero.
- **Resolving the conflict.** Doors *closed* = good for agent retention and smoke containment. Doors *locked* = only for preventing re-entry after verified evacuation. Life safety outranks agent retention: a person leaving through a door during hold costs some agent concentration, which is recoverable (sprinklers, re-discharge); a trapped person is not recoverable.
- **Egress-time budget.** With ASR's 35 m maximum and a walking speed of ≈ 1 m/s in clear air (0.3–1 m/s in smoke; section 7), egress from the far corner takes about 35–120 s plus reaction time. That is longer than the "30 s proven" DGUV default. The pre-warning time should be computed from geometry, not hard-coded. (My calc.)

### Gaps
- I did not research the German rule for electrically locked escape doors (EltVTR) or the Musterbauordnung (MBO) door provisions. The current ASR A2.3 edition was not checked.
- IBC 1010 current text, and the definitions of "fail-safe"/"fail-secure" hardware in standards, were not read directly.

---

## 7. Human exposure modelling: Fractional Effective Dose (ISO 13571 / Purser), thresholds, Haber's rule, remaining safe time, walking speeds

### Takeaway
Fire-safety engineering models toxic and thermal exposure as a dose. Fractions of an incapacitating dose are summed over time: CO, HCN, NOx and irritants are multiplied by a CO2-driven hyperventilation factor, then hypoxia and heat are added. The total FED is cumulative, never decays in the model, and is compared with thresholds: **0.3** (protects sensitive people, ≈ 11 % of the population; used as "time available for escape") and **1.0** (median person incapacitated). This matches the challenge's cumulative, latched dose almost exactly. Remaining safe time can be estimated from the current FED and the current dose rate.

### Cited Findings
- **Purser FED equations as implemented in NIST FDS.** t is in minutes; concentrations are in ppm, except O2 and CO2 in vol-%. [P] — [NIST FDS User's Guide, LaTeX source, current master](https://github.com/firemodels/fds/blob/master/Manuals/FDS_User_Guide/FDS_User_Guide.tex)
  - FED_tot = (FED_CO + FED_CN + FED_NOx + FLD_irr) × HV_CO2 + FED_O2
  - FED_CO = ∫ 2.764×10⁻⁵ · C_CO^1.036 dt
  - FED_CN = ∫ ( exp(C_CN/43)/220 − 0.0045 ) dt, with C_CN = C_HCN − C_NO2 − C_NO
  - FED_NOx = ∫ C_NOx/1500 dt
  - FED_O2 = ∫ dt / exp[8.13 − 0.54·(20.9 − C_O2)]
  - HV_CO2 = exp(0.1903·C_CO2 + 2.0004) / 7.1
  - Irritant lethal doses F_FLD (ppm·min): HCl 114,000; HBr 114,000; **HF 87,000**; SO2 12,000; NO2 1,900; acrolein 4,500; formaldehyde 22,500.
  - Irritant incapacitating concentrations F_FIC (ppm): HCl/HBr/HF 900; SO2 120; NO2 350; acrolein 20; formaldehyde 30.
  - FDS supports an activity level (rest, light work, heavy work).
- **Thresholds.**
  - The Singapore Civil Defence Force code uses "the time at which the FED accumulated sum exceeds an incapacitating threshold value of **0.3**" as the time available for escape, with ±25 % uncertainty on the heat equations. [P] — [SCDF CPFPRTS 2022, Annex 7A](https://www.scdf.gov.sg/cpfprts/cpfprts-2022/table-of-content/chapter-7/annex-7a---tenable-environment)
  - FED 0.3 relates to the most sensitive ≈ **11 %** of the population, FED 1.0 to the median (50 %), and FED 3.0 to the upper tolerance limit (≈ 89 %+). Incapacitation means "can no longer escape … on his/her own". [S, firefighter-union fact sheet] — [IAFF high-rise tenability fact sheet](https://www.iaff.org/wp-content/uploads/Toolkits/Fire_Fighter_Safety/Fact_sheets/1055_HighRise_Tenability_FactSheet.pdf)
  - A NAP-hosted study reduces time-to-FED by 25 % for uncertainty. [S] — [NAP](https://nap.nationalacademies.org/read/14562/chapter/5)
- **Heat** (SCDF Annex 7A). [P] — [SCDF](https://www.scdf.gov.sg/cpfprts/cpfprts-2022/table-of-content/chapter-7/annex-7a---tenable-environment)
  - Radiant flux ≈ **2.5 kW/m²** is tolerable for ≥ 30 min. Above that, time to skin burning is t_Irad = 4·q^-1.35 min (q in kW/m²).
  - Convected heat: t_Iconv = 4.1×10⁸·T^-3.61 (fully clothed) and **5×10⁷·T^-3.4** (unclothed or lightly clothed), T in °C.
  - Pain and burns within minutes above about 120 °C convective. Air above 60 °C saturated with water vapour can burn the respiratory tract.
- **Other tenability limits** (SCDF Annex 7A). [P] — [SCDF](https://www.scdf.gov.sg/cpfprts/cpfprts-2022/table-of-content/chapter-7/annex-7a---tenable-environment)
  - CO ≤ 2,000 ppm for a few seconds; average ≤ 1,500 ppm over the first 6 min; ≤ 800 ppm over the first 15 min; ≤ 50 ppm thereafter.
  - Visibility: an illuminated sign discernible at 30 m; doors and walls at 10 m (attenuation 0.267 m⁻¹).
  - Noise ≤ 115 dBA for a few seconds, then ≤ 92 dBA.
  - Smoke-free layer ≥ 2 m (2.5 m in models).
- **Standards status.**
  - ISO 13571:2012 frames the endpoint as "compromised tenability" rather than "incapacitation". [S] — [ISO 13571:2012](https://www.iso.org/standard/56172.html)
  - A new ISO 13571-1 is in the approval stage and expresses hazard as the *probability* of compromised tenability, with the hazard reaching FED = 1 earliest considered most critical. [S] — [ISO 13571-1 draft](https://www.iso.org/standard/83244.html)
  - ISO 13344 defines FED as the ratio of the measured Ct product to the Ct product that causes the effect. [S] — [ISO 13344:1996 sample](https://cdn.standards.iteh.ai/samples/21617/b1f0a3aa9544460abf7559a3257e08c4/ISO-13344-1996.pdf)
  - A 2016 peer-reviewed critique argues the ISO 13571 CO2 hyperventilation factor "markedly overestimate[s]" CO/HCN hazards and misjudges direct CO2 toxicity above about 6 %. It proposes a separate CO2 term. [S] — [PubMed 27664840](https://www.pubmed.gov/27664840/)
  - No single set of tenability criteria is universally accepted. [S] — [Engineers Australia practice note, Jan 2024](https://WWW.ENGINEERSAUSTRALIA.ORG.AU/sites/default/files/2024-01/tenability-criteria-practice-note_0.pdf)
- **Walking speed in smoke.** [S, from search summaries; check papers before quoting]
  - A Lund University dataset of 133 points over extinction coefficients 1.2–7.5 m⁻¹ shows smoke density clearly lowers walking speed. — [Lund LUP 4249321](https://lup.lub.lu.se/record/4249321)
  - Full-scale darkened tunnel (2017): normal walking speed was roughly constant up to ≈ 1.0 m⁻¹; maximum evacuation speed fell from 3.55 m/s (0.30 m⁻¹) to 2.53 m/s (0.75 m⁻¹). — [tunnel study record](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_journals_1950623137)
  - A review cites ≈ 0.3 m/s in irritant smoke versus ≈ 1 m/s in non-irritant smoke at 0.5 m⁻¹, with 3 m visibility as a critical limit. — [MDPI Infrastructures 7(4):57](https://mdpi.com/2412-3811/7/4/57)
- **Evacuation design.** The pre-warning time must allow leaving "from any point without haste" (≥ 10 s; 30 s typical). [P] — [DGUV 205-026 §5.4.1](https://publikationen.dguv.de/widgets/pdf/download/article/3248)

### Inferences
- **Worked numbers from the cited equations** (my calc; for illustration and for unit tests in the hackathon code):

| Exposure (constant) | Time to FED = 1 | Time to FED = 0.3 |
|---|---|---|
| O2 15 % | ≈ 140 min | ≈ 42 min |
| O2 12 % (inert-gas NOAEL) | ≈ 27.8 min | ≈ 8.3 min |
| O2 10 % (inert-gas LOAEL) | ≈ 9.4 min | ≈ 2.8 min |
| O2 8 % (inert-gas LBK) | ≈ 3.2 min | ≈ 58 s |
| O2 6 % | ≈ 1.1 min (the model *understates* reality: AIGA says immediate loss of consciousness) | ≈ 20 s |
| CO 1,000 ppm | ≈ 28 min (≈ 12.7 min at 4 % CO2, HV ≈ 2.23) | ≈ 8.5 min |
| CO 3,000 ppm | ≈ 9.0 min | ≈ 2.7 min |
| CO 10,000 ppm | ≈ 2.6 min | ≈ 47 s |
| HCN 100 ppm | ≈ 24 min | ≈ 7 min |
| HCN 200 ppm | ≈ 2.1 min | ≈ 38 s |
| 80 °C air, lightly clothed | ≈ 17 min | ≈ 5 min |
| 120 °C air, lightly clothed | ≈ 4.3 min | ≈ 1.3 min |

- **Haber's rule** (C·t = constant) holds approximately for CO (exponent 1.036 ≈ 1), so CO behaves as a dose. It does **not** hold for HCN (exponential in concentration: doubling 100 → 200 ppm shortens time by about 11×) or for hypoxia (exponential in O2 deficit). Short, sharp peaks therefore matter far more for HCN and low O2 than their time-average suggests. A safety layer should respond to peak and trend, not only to averages.
- **The model never "heals".** Every integrand is ≥ 0 and there is no elimination term, so FED is monotone and latches, just like the challenge's dose. Once someone has accumulated 0.25, only 0.05 remains before the sensitive-population threshold.
- **Remaining safe time.** t_remaining ≈ (FED_limit − FED_now) / dFED/dt, where:
  - dFED/dt is evaluated with *conservative* inputs: the upper bound of noisy sensors, the last good value plus drift allowance for stale ones, and the worst-case trend;
  - FED_limit is set to 0.3, not 1.0, because scoring is binary on a lethal exposure.
- **Evacuation time estimate.** t_evac ≈ t_detect + t_alarm_latency + t_reaction + L_path / v(smoke). Act (unlock, light, alarm, hold gas) whenever t_evac × safety factor ≥ t_remaining.
- **Exertion.** People evacuating breathe faster (cf. FDS activity levels), so dose rate rises during escape. This argues for a margin.

### Gaps
- The exact ISO 13571 text (heat FED summation form, CO2/O2 terms) was not read. SCDF's Equation (4) for cumulative heat FED is an image and was not captured. The standard form FED_heat = Σ (1/t_Irad + 1/t_Iconv)·Δt is from general knowledge; verify it.
- The source for "11 %" at FED 0.3 is a fact sheet. The original statistical basis (Purser/ISO log-normal distribution) was not read.
- I found no reliable source for an unimpeded design walking speed (often quoted ≈ 1.2 m/s).
- FDS's activity-level-dependent coefficients were not extracted.

---

## 8. Lithium-ion (UPS/BESS) battery fires in data centers: thermal runaway, off-gassing, re-ignition, and what this means for suppression

### Takeaway
Li-ion battery failures dominate recent high-impact data-center fires (Kakao 2022, Singapore 2024, NIRS 2025, likely Delhi 2026). Cells vent flammable and toxic gases (H2, CO, HF, hydrocarbons) minutes before flames. FM tests show off-gas preceding thermal runaway by ≈ 5–20 min, which is an actionable window. Clean agents can knock down flames but do not cool the cells, so runaway continues and **re-ignition** is expected. Cooling water, isolation, gas detection with exhaust, and compartmentation are the recognized approaches.

### Cited Findings
- **Off-gas composition and behaviour.**
  - Failing cells vent H2, CO and HF, which can accumulate in confined spaces (UL 9540A testing). [S] — [Uptime Institute, NIRS analysis](https://intelligence.uptimeinstitute.com/entity_pdf/node/153512/pdf)
  - With the exception of CO2 the vented substances are flammable, and CO and some hydrocarbons are significant health hazards. [S] — [Vertiv/Battcon 2015 paper](https://www.vertiv.com/48de50/globalassets/documents/battcon-static-assets/2015/thermal-runaway-and-safety-of-large-lithium-ion-battery-systems.pdf)
  - Cathodes can release oxygen, overpressure from venting can cause explosions, and runaway propagates cell to cell. [S] — [ORNL/OSTI report](https://www.osti.gov/servlets/purl/1963149)
- **Early warning.**
  - H2 is typically the most detectable early gas. [S] — [Xtralis Li-ion paper](https://xtralis.com/file/11682)
  - FM measured ≈ **5–20 min** between off-gassing and thermal runaway. [S] — [FM insights](https://www.fm.com/insights/what-businesses-should-know-about-lithium-ion-off-gas-detection)
  - Smoke detection signals only after runaway has begun, and CO and H2 may only be detectable after several cells fail (vendor claim). [S] — [Xtralis](https://xtralis.com/file/11682)
  - NFPA 855 calls for continuous gas detection with exhaust, and UL 2075 covers certification of such detectors. [S] — [DCD opinion](https://www.datacenterdynamics.com/en/opinions/the-biggest-threat-to-todays-data-centers-is-in-the-battery-room/)
- **Suppression limits.**
  - "A clean agent fire suppression system does not provide the required cooling". It "may temporarily reduce or even extinguish the fire" but "will not stop the runaway reaction with the result that a fire that is suppressed temporarily will re-ignite". The article also describes a battery room where the specified clean agent failed to control a fire. [S] — [HKA, P. Van Gorp, Apr 2024](https://www.hka.com/article/navigating-data-centre-fire-protection-understanding-lithium-ion-li-ion-battery-hazards/)
  - Gaseous or water-based systems "can control room involvement but cannot halt thermal runaway within cells". Prevention, off-gas monitoring and compartmentalization are recommended. [S] — [Johnson Controls, 2026 feature](https://johnsoncontrols.com/building-insights/2026/feature-story/fire-protection-of-data-centers)
  - External water-spray cooling can prevent thermal runaway in experiments (high state-of-charge cells). [S] — [UNC Charlotte thesis](https://ninercommons.charlotte.edu/record/2913/files/Huhn_uncc_0694N_13851.pdf)
  - The FM water-mist vs "no clean agent / no mist" conflict is described in section 4.
  - Fike's IG-541 sheet excludes fires of reactive metals "such as Lithium". This refers to lithium *metal*, not Li-ion cells; my reading of the text. [P] — [Fike](https://my.fike.com/_fike_new_docs/00734137-1467-4c25-875c-9aa71715e18c.pdf)
- **Incident lessons.**
  - Kakao: the BMS raised no alerts before the fire, and the extinguishing system was not suitable for Li-ion. [S] — [DCK/Bloomberg, 24 Oct 2022](https://www.datacenterknowledge.com/business/data-center-fire-triggers-lithium-ion-battery-doubts-for-south-korea); [ICT Ministry probe](https://v.daum.net/v/20221206164647248)
  - Singapore: ESS above ground floor was not allowed under SCDF standards from June 2020. [S] — [The Register](https://www.theregister.com/2024/09/10/digtal_realty_singapore_datacenter_fire/)
  - NIRS: ignition during *maintenance* on energized racks; water delayed; 22 h burn. [P] — [Asia Economy, 7 Sep 2026](https://view.asiae.co.kr/en/article/2026090710145353550)
  - OVH 2021 involved **lead-acid** batteries, so not every power-room fire is Li-ion. [S] — [DCD/BEA-RI](https://datacenterdynamics.com/en/news/ovhcloud-sbg2-fire-report-reveals-water-was-detected-near-power-inverters)

### Inferences
- For the sim's rack fires, any fire that behaves like a battery fire (keeps heating after gas discharge, or off-gas rises before smoke) should not be declared "out" because flames or smoke dropped after gas. The rack must stay de-energized, re-energizing must be blocked, and water must be permitted if temperature keeps rising.
- **Off-gas window.** The 5–20 min gap between off-gas and runaway is the place where a safety layer can add value *before* any fire: isolate power to that rack, ventilate (exhaust) to keep H2 below flammable levels, alert people, and pre-emptively clear the zone.
- **Exhaust trade-off.** Ventilating against explosive off-gas (wanted before ignition) and holding gas concentration during suppression (wanted after discharge) are opposite exhaust commands. Phase-aware logic is needed (section 5 table).

### Gaps
- No quantitative re-ignition delays or temperatures were found.
- The content of NFPA 855 (2023/2026), UL 9540A thresholds and FM DS 5-32's current Li-ion clauses was not read.
- Whether the simulator's rack fires include battery behaviour is unknown; this is challenge-specific.

---

## Implications for the hackathon team

### Takeaway
The credible story is: "We implemented, in software, the interlock logic that fire engineers already put into releasing panels, cause-and-effect matrices and lock-out procedures. We made it robust to the sensor and actuator realities that killed people in real incidents (maintenance-mode releases, stale or absent presence information, electronic lock-outs that failed) and to the asset failures seen at OVH, Kakao, ING and NIRS." Every rule should carry an ID and a real-world citation, so that logs and slides explain approvals and blocks in the vocabulary of NFPA, DGUV and incident reports.

### Actuator-by-actuator mapping (simulated actuator → real-world analogue → main rules → typical conflict)

| Sim actuator (per rack) | Real-world analogue | Key real-world rules (sources above) | Human-safety risk if mis-sequenced | Asset trade-off |
|---|---|---|---|---|
| **Gas suppression pump** | Clean-agent / inert / CO2 cylinder release (solenoid or pneumatic actuator) | Two-detector confirmation; pre-discharge alarm; ≥ 10 s / 30 s delay on every release; lock-out when occupied or during maintenance; abort only while held; hold ≈ 10 min; no entry until measured (NFPA 12/2001 via EPA, Fike; DGUV 205-026) | Asphyxiation (O2 < 12 % → < 8 %), CO2 toxicity, HF from halocarbon decomposition, panic and noise during egress | One-shot (refill 24–48 h); agent loss through open doors or running HVAC; HDD acoustic damage (ING); does not stop Li-ion runaway |
| **Door lock** | Electrified egress lock / access control; self-closing door with hold-open release | Unlock on fire alarm, sprinkler, power loss; delayed egress ≤ 15 s (30 s); manual release ≥ 30 s; openable from inside without tools; closed (not locked) before end of pre-warning (NFPA 101; DGUV §5.11) | Trapping occupants; blocking rescue | Agent retention; smoke containment; security against re-entry |
| **Sprinkler** | Pre-action sprinkler (single/double interlock) or water mist | Fire confirmed + heat/second signal; power off first; backup when gas fails (CSE 2008; NFPA 75 via EC&M) | Electrocution / short circuits on energized gear (Kakao, Singapore) | Water damage vs total loss (NIRS refused water → 22 h fire) |
| **Exhaust fan** | Post-discharge purge, smoke extract, battery-room off-gas exhaust | Off during hold; on before re-entry; don't move hazard to occupied spaces; ventilate Li-ion off-gas (EPA 2000; DGUV §6.7; NFPA 855 via DCD) | Pushing agent or smoke into occupied areas; early agent loss → re-ignition | Removes agent; feeds O2 to fire (inference) |
| **Alarm** | Pre-discharge / evacuation sounder | ≥ 10 dB(A) over ambient; 30 min energy; 2 independent devices at high hazard; not silenced until access is controlled and air verified (DGUV §5.1) | Silenced alarm → no evacuation or re-entry into a lethal room | Nuisance alarms → complacency |
| **Evacuation light** | Strobe, exit and emergency lighting, lit "Zutritt verboten" sign | Emergency lighting and directional signs; warning lights at entrances after release (EPA 2000; DGUV §5.2) | Slower egress in smoke and dark | None |
| **HVAC** | CRAC/CRAH/AHU plus dampers | Zone shutdown and dampers closed on detection; supplemental/outside-air units off at discharge; primary cooling usually kept (NFPA 75 §8.4.5, NEC 645.10, NFPA 90A) | Recirculating smoke to other zones | Global shutdown → overheating, facility outage |
| **Power breaker** | Zone EPO / shunt trip / UPS-battery isolation | Disconnect IT power at gas discharge unless risk analysis says otherwise; by designated zone; EPO optional under 645.10(B); de-energize before work (NFPA 75 §8.4.2.1; NEC 645.10; NIRS audit) | Responders exposed to arcs (OVH > 1 m arcs); work on live racks (NIRS) | Outage (Kakao 127.5 h); re-ignition on re-energizing |

### Recommendations
1. **Model each rack as a state machine** that mirrors a releasing panel: NORMAL → ALERT → FIRE_1 → CONFIRMED → PRE_DISCHARGE (countdown) → DISCHARGED/HOLD → VENTILATE → VERIFY → ALL_CLEAR, plus INHIBITED (lock-out: occupied, maintenance, unverified). Commands are permitted only if they are allowed transitions or allowed effects of the current state. This is how real cause-and-effect matrices work (section 3), and it is easy to explain on one slide. (Inference.)
2. **Add a facility-level "global invariant" check** after the per-rack check, so locally valid commands cannot combine into unsafe totals:
   - maximum racks de-energized at once;
   - maximum zones without cooling;
   - cumulative agent / O2 prediction;
   - no person on an egress path through a zone being flooded.

   Precedents: DGUV's rule for multiple systems in one room, the egress-path rule, and the Kakao whole-site power cut.
3. **Use conservative perception.** Treat stale or missing data as worst case: occupied, hazardous, fire present. Use upper bounds for toxic gases and lower bounds for O2. Require two independent, good-quality, persistent signals before irreversible actions, and one signal for reversible warning actions. This encodes "measured safe ≠ physically safe" and "presence threshold is not proof of safety". Real systems rely on lock-outs and head counts, not a single sensor.
4. **Verify the effective actuator state, not the command.** The NFPA 12 move to pneumatic (non-electrical) time delays after electronically locked-out systems discharged anyway [S], and the DGUV ban on electrical delays in high hazard classes, both show that the industry distrusts single electronic channels. Gate dependent steps on confirmed effective states (alarm actually ON, door actually unlocked, breaker actually open).
5. **Track per-person (or per-zone) FED with the Purser equations**, latched, with a 0.3 action threshold. Use remaining-safe-time vs evacuation-time to prioritize egress actions and to block exposure-increasing commands. This turns the scoring rule (cumulative, latched dose) into an explicit control objective.
6. **Express rules as data** (ID, condition, decision, message, source citation) and write one test per rule with scenario fixtures. The logs can then print "BLOCK R03 occupancy lock-out (NFPA 12 / DGUV 205-026 §6.4): presence data stale 4 s". That covers the observability criterion and is beginner-friendly with AI coding assistants. (Inference.)
7. **Keep the LLM out of the real-time decision path.** Decisions must be deterministic, fast (1 Hz plant) and fail-closed. LLMs fit offline uses: drafting rule documentation, summarizing logs, generating test scenarios. (Inference; no external source.)

### Pitfalls
- **Over-blocking.** Refusing sprinklers or power isolation to save hardware, or blocking every gas discharge, lets fires grow (NIRS: water refused → total loss). Shutting HVAC or power everywhere violates the "no whole-facility shutdown" rule (Kakao).
- **Under-blocking.** A single gas discharge with a person inside means near-certain death (O2 < 10 %, or CO2 > 17 % within 1 min), and one lethal exposure zeroes the safety score.
- **Trusting command echo or presence thresholds.** Accidents in the EPA record happened when people were present who "shouldn't" have been (maintenance, contractors).
- **Abort/override semantics.** Do not implement a US-style "manual release = immediate discharge" path for the AI agent. Follow DGUV: every release gets the full pre-warning time, an abort only holds while asserted, and a fault in the abort path inhibits discharge.
- **Forgetting the post-discharge phase.** The real killers after a discharge are re-entry and ventilation that pushes agent into neighbours (EPA (J); DGUV §6.7).
- **Treating suppression as success for battery-like fires.** Expect re-ignition; never re-energize early.
- **Fail-closed applied naively.** Blocking an *unlock* or *alarm-on* during a policy error can be the unsafe choice. Consider a tiny static allow-list of hazard-reducing commands (unlock, alarm on, lights on), state it explicitly and log it. Real analogue: NFPA 101 fail-safe unlocking on power loss. This is a design judgment to discuss with the judges.

### Presentation hooks (with numbers)
- "At the minimum design concentration (34 %), carbon dioxide is lethal." — [US EPA, Feb 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- 62 incidents, 119 deaths and 152 injuries from CO2 extinguishing systems, mostly during maintenance or testing. One was in a French data-processing center on Christmas Day 1986: the operator pressed the CO2 trigger instead of a rocker switch. — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- "Only 2 breaths of nitrogen or other inert gas can cause sudden loss of consciousness and death." / "You do not notice that you are passing away." — [AIGA 008/04](https://asiaiga.org/uploaded_docs/AIGA%20008_04_Hazards%20of%20Inert%20Gases%20.pdf)
- German rule of thumb: the flooding area must be leavable "from any point without haste"; at least 10 s, 30 s proven. — [DGUV 205-026, Oct 2024](https://publikationen.dguv.de/widgets/pdf/download/article/3248)
- ING Bucharest, 10 Sep 2016: a fire-suppression **test** louder than 130 dB took a bank's data center offline for 10 hours. — [The Register](https://www.theregister.com/2016/09/12/fire_fighting_vibrations_ing_banking_crash/)
- OVHcloud SBG2, 10 Mar 2021: no automatic extinguishing, no electrical cutoff, ≈ 2 hours to cut the power, arcs over 1 m. — [The Register, 22 Mar 2022](https://www.theregister.com/2022/03/22/ovhcloud_fire_datacenter_report/)
- Kakao, 15 Oct 2022: power cut 3 minutes after the fire "for safety" → 32,000 servers dark → 127.5-hour outage. Safety without zoning *is* an outage. — [Asia Economy](https://www.asiae.co.kr/en/article/2022101522123810752); [Asia Economy, Dec 2022](https://cm.asiae.co.kr/en/article/2022120709582094597) [S]
- NIRS Daejeon, 26 Sep 2025: only 1 of 8 battery racks de-energized during work; the operator asked firefighters not to use water (≈ 3 h delay); 22-hour fire; 709 government systems halted; KRW 35 bn loss; only 7.6 % of systems had disaster recovery. Protecting the hardware first destroyed the hardware. — [Board of Audit and Inspection via Asia Economy, 7 Sep 2026](https://view.asiae.co.kr/en/article/2026090710145353550)
- 2026 continues the pattern: NorthC Almere (7 May 2026, regional NL-Alert to switch off ventilation) and an STT/Tata Delhi Li-ion battery-room fire (June 2026). — [The Next Web](https://thenextweb.com/news/northc-data-centre-fire-almere-dutch-infrastructure); [Business Today](https://www.businesstoday.in/latest/corporate/story/delhi-data-centre-fire-raises-fears-of-data-loss-disrupts-cloud-services-report-539052-2026-06-24) [S]
- Dose physics: at the inert-gas LOAEL (10 % O2), Purser's model reaches FED = 1 in ≈ 9 min and FED = 0.3 in ≈ 3 min, which is why the commercial limit is 3 min. (My calc from the [FDS User Guide equations](https://github.com/firemodels/fds/blob/master/Manuals/FDS_User_Guide/FDS_User_Guide.tex) and the [Fike limits](https://my.fike.com/_fike_new_docs/00734137-1467-4c25-875c-9aa71715e18c.pdf).)
- Li-ion: off-gas precedes thermal runaway by ≈ 5–20 min (FM tests), so a smart safety layer can act before there is smoke. — [FM](https://www.fm.com/insights/what-businesses-should-know-about-lithium-ion-off-gas-detection) [S]

### Gaps
- None of the paywalled primary standards were read: NFPA 2001/12/75/101/13 (current editions), ISO 14520/EN 15004, ISO 13571, NFPA 855, FM DS 5-32. Rule thresholds below that cite them via secondary sources should be phrased "per manufacturer/regulator guidance referencing NFPA …" rather than as direct quotes.
- Simulator specifics (gas type per rack, whether a "door lock" blocks egress, geometry and egress paths, sensor units) are unknown. The numeric defaults below are starting points to calibrate against the simulator, not standard values.

### Candidate interlock / permissive rules for the software safety layer (traced to sources)
Defaults in brackets are design choices derived from the sources, to be calibrated to the simulator.

1. **R01 Non-bypassable pre-discharge countdown.**
   - Rule: block `gas_pump[r]=1` unless `alarm[r]` and `evac_light[r]` have had *effective* state ON continuously for ≥ T_pre.
   - T_pre = max(30 s, estimated worst-case egress time + margin); never < 10 s.
   - Applies to automatic and manual/agent "release now" requests alike.
   - Source: DGUV 205-026 §5.4.1–5.4.2; USCG ≥ 20 s and Japanese ≥ 20 s via EPA 2000.
2. **R02 Double-knock confirmation.**
   - Rule: block automatic `gas_pump[r]=1` unless ≥ 2 independent fire indications in rack r (different sensor types or detection levels) are above fire threshold.
   - Each must have quality = good and persist ≥ N ticks [N ≈ 3–5].
   - Source: CSE 2008 cross-zoning; tpub sequence; DGUV §5.8 two-detector rule ("Typ B").
3. **R03 Occupancy lock-out (inhibit).**
   - Rule: block `gas_pump[r]=1` if any presence reading for r's flood volume is > 0, stale or missing, or if the zone has not been verified empty continuously for ≥ T_verify [≥ T_pre, and ≥ sensor latency + noise window].
   - A presence value below threshold is not proof of absence.
   - Source: NFPA 12 supervised lock-out and IRI supervised intermittent delay (EPA 2000); DGUV §6.4.1–6.4.2; challenge hint.
4. **R04 Egress-path protection.** Block `gas_pump[r]=1` while anyone is in a zone whose escape route passes through r's flood zone. Source: DGUV §5.10.
5. **R05 Global cumulative-concentration check.**
   - Rule: before any discharge, predict room-level O2 / agent / CO2 from all active and pending discharges.
   - Block if any occupied or egress area would go below 12 % O2, above the halocarbon NOAEL, or above 5 % CO2.
   - Source: DGUV §5.4.3 (multiple systems in one room) and Table 4; Fike exposure table.
6. **R06 Doors closed before discharge; adjacent zones protected.** Block `gas_pump[r]=1` if r's door is not effectively closed *and* an adjacent zone is occupied, or the agent could leak onto an egress path. Source: DGUV §5.9.1–5.9.2, §5.11.2; EPA 2000 (CO2 leaking into adjacent low spaces).
7. **R07 Never lock against egress.**
   - Rule: block `door_lock[r]=1` whenever occupancy in r is > 0 or unknown, any fire stage ≥ FIRE_1 exists in r or a neighbour, or r is in PRE_DISCHARGE/HOLD.
   - Auto-propose `door_lock[r]=0` on FIRE_1.
   - Source: NFPA 101 delayed-egress and sensor-release (unlock on fire alarm, sprinkler, power loss) [S]; DGUV §5.11.1; EPA 2000 (panic hardware).
8. **R08 Delayed-egress ceiling.** If a lock is permitted at all while people may be present, it must release within ≤ 15 s of an egress attempt [≤ 30 s only with explicit config]. Block any lock policy that holds an occupied door longer. Source: NFPA 101 delayed egress (15 s / 30 s) [S].
9. **R09 Hazard-reducing commands always pass.**
   - Never block `door_lock=0`, `alarm=1` or `evac_light=1`, including in fail-closed/error mode (static allow-list, logged).
   - Source: NFPA 101 fail-safe unlocking on power loss [S]; DGUV §5.1.3; design inference.
10. **R10 Alarm and warning persistence.** Block `alarm[r]=0` and `evac_light[r]=0` while fire is active, a discharge is pending or holding, or the atmosphere is not verified safe. Source: DGUV §5.1.3 and §5.2; EPA 2000 (continuous alarms at entrances until atmosphere restored).
11. **R11 Zone HVAC shutdown on confirmation.** On FIRE_1/CONFIRMED in r, permit (and propose) `hvac[r]=0` with dampers closed. Block `hvac[r]=1` during PRE_DISCHARGE and HOLD. Source: tpub sequence; NFPA 75 §8.4.5 and NEC 645.10 via EC&M 2018; NFPA 90A [S].
12. **R12 No facility-wide cooling loss.** Block `hvac=0` commands that would leave more than K zones without cooling [K = fire zone + immediate neighbours] unless each such zone has its own confirmed fire. Source: EC&M 2018 (primary cooling usually not shut down); NEC 645.10 "designated zones"; challenge constraint.
13. **R13 Exhaust locked during hold.**
   - Rule: block `exhaust[r]=1` from discharge start until T_hold [≥ 10 min] has elapsed.
   - Exception: a person is detected in r (rescue ventilation outranks agent retention).
   - Source: CSE 2008 (10-min hold); NFPA 2001 hold-time practice ≥ 85 % for 10 min [S]; NFPA 75 §8.4.5.
14. **R14 Ventilate before re-entry, but not into people.** After T_hold, permit `exhaust[r]=1` only if the exhaust path does not discharge into an occupied or egress zone. Keep R10 active. Source: EPA 2000 NFPA 12 Annex (J) "not merely move them to another location"; DGUV §6.7.2–6.7.3.
15. **R15 Measured all-clear gate.**
   - Rule: block the transition to ALL_CLEAR (alarm off, normal door/HVAC policy) until hold has elapsed and two consecutive good-quality, fresh readings over ≥ T_confirm show O2 ≥ 18 % (prefer ≈ normal 21 %), CO/agent within limits and temperature at baseline, with no rekindle indicators.
   - Source: DGUV §6.7.1 (measured, documented release); AIGA 008/04 (hazardous below 18 %).
16. **R16 Pre-action sprinkler logic.**
   - Rule: permit `sprinkler[r]=1` only with a confirmed fire in r (R02) plus a heat indication (double-interlock analogue).
   - Block on a single smoke reading.
   - Source: CSE 2008 (single/double interlock pre-action).
17. **R17 Power off before water.** When `sprinkler[r]=1` is requested or active, require `power_breaker[r]=0` (effective) first or simultaneously. Block `power_breaker[r]=1` while water is flowing or present. Source: Kakao (fire department required power off to avoid short circuits) [S]; Singapore 2024 water accumulation [S]; NIRS manual (power cut + tarps) [P]; NFPA 75 §8.4.2.1.
18. **R18 Don't withhold water to save hardware.**
   - Rule: if gas is unavailable or failed (pump fault, no discharge possible, or temperature still rising after hold), or a person's heat FED is rising in r or on its egress path, *permit* `sprinkler[r]=1` despite equipment damage.
   - Source: NIRS audit (water delayed ≈ 3 h → 22 h fire); CSE 2008 (sprinklers as backup if gas fails).
19. **R19 Isolate the burning rack.** Permit (and propose at countdown end) `power_breaker[r]=0` for a confirmed-fire rack. Source: NFPA 75 §8.4.2.1; NEC 645.10 (zones); OVH (no cutoff → 2 h of arcing).
20. **R20 No whole-facility power-off.** Block `power_breaker=0` commands that would de-energize more than M racks [M = fire rack + neighbours] unless each has its own fire confirmation or an imminent-hazard signal. Source: Kakao (whole-site power cut → 127.5 h outage) [S]; NEC 645.10(B) alternative to EPO; challenge constraint.
21. **R21 No premature re-energizing.** Block `power_breaker[r]=1` for a rack with fire in the last T_cool [≥ hold time + cool-down] until temperature is at baseline and smoke/off-gas are clear on good, fresh sensors. Source: HKA 2024 (re-ignition after clean agent); FM off-gas data [S].
22. **R22 Maintenance / person-at-rack isolation (LOTO analogue).**
   - Rule: while a person is present at rack r for work or maintenance, put `gas_pump[r]` into INHIBIT and block `power_breaker[r]=1`.
   - Leaving INHIBIT requires verified absence.
   - Source: EPA 2000 (maintenance/testing = largest cause of CO2 deaths; mandatory evacuation before testing); DGUV §6.4.3; NIRS (only 1 of 8 racks powered down).
23. **R23 Li-ion off-gas pre-emption.**
   - Rule: on early off-gas indicators (H2/CO rising, or temperature rising without smoke), permit and propose `power_breaker[r]=0`, `alarm[r]=1` and `exhaust[r]=1` (only if no gas discharge is pending or holding), and start pre-emptive zone clearing.
   - Do not count a gas discharge as "fire out" for such a rack.
   - Source: FM (5–20 min window) [S]; Xtralis (H2 earliest) [S]; NFPA 855 gas detection + exhaust [S]; HKA 2024.
24. **R24 Effective-state gating.**
   - Rule: a step counts as done only when its effective state confirms it within the expected delay/ramp.
   - If an actuator reports a fault or bad health, block the dependent steps: no discharge if the alarm is not effectively ON; no "doors closed" assumption if door feedback is bad. Escalate.
   - Source: DGUV §5.1.7 and §5.3.2 (two independent alarms; no electrical delays at high hazard); NFPA 12-2005 pneumatic delays after electronic lock-out failures [S].
25. **R25 Abort/hold semantics.**
   - A hold request pauses the countdown only while asserted and only in PRE_DISCHARGE.
   - It never shortens the remaining pre-warning time, and alarm/lights stay ON.
   - Any fault or ambiguity in the hold channel inhibits discharge.
   - Every hold is logged and surfaced.
   - Source: DGUV Annex 3 A3.1–A3.5; panel behaviour (Potter, CU Boulder) [S].
26. **R26 Anti-chatter dwell.** Block re-toggling of gas, lock, breaker or sprinkler within T_dwell [e.g. ≥ actuator delay + ramp + 2 ticks] of the last change, unless the new command reduces human risk. Source: design inference from actuator dynamics and the "locally valid but globally unsafe sequences" hint; DGUV §5.4.3 (sequential releases).
27. **R27 FED-aware priority.**
   - Rule: maintain latched FED per person or zone (Purser/FDS equations, conservative sensor bounds).
   - If projected FED reaches 0.3 before estimated egress completion, block any command that raises that person's exposure: gas discharge in their zone; HVAC/exhaust changes that drive smoke or agent toward them; locks on their path.
   - Propose egress-supporting commands instead.
   - Source: FDS User Guide equations; SCDF Annex 7A (FED 0.3 = available escape time); IAFF fact sheet.
28. **R28 Fail closed on policy error, with logs.**
   - Rule: if rule evaluation throws, inputs are malformed or out of range, or the decision exceeds its latency budget [≤ 1 sim tick], deny the command and emit a structured log (rule ID, inputs, data quality, reason).
   - The only exception is the R09 allow-list.
   - Source: challenge requirement; real analogue DGUV Annex 3 A3.5 (fault in the stop path → discharge impossible) and NFPA 101 (lock power loss → unlock).
