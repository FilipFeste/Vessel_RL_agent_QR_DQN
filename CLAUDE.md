# RL-agent for styring av skip med usikkerhetsestimering (mcsimpy)

Kontekst fra planleggingssamtaler 9.–18. nov 2026. Les hele filen før du foreslår endringer.
Brukeren (Filip) må kunne forsvare alle valg og forklare dem for medstudenter uten RL-bakgrunn.
Valg skal begrunnes og ikke endres uten diskusjon. **Enkelt og grunnleggende framfor avansert.**
Svar på norsk. Kode, kommentarer, paper og slides på engelsk.

## Rammer

- **Hovedleveranse: TMR06 Deep Dive.**
  - Paper på 4–6 sider, to kolonner: Abstract, Introduction (med litteratur og motivasjon), Method, Results with discussion,
    Conclusion, References. **Frist onsdag 25. nov kl. 16:00.**
  - Presentasjon på 8 min (problemdefinisjon, metode, resultater, begrensninger) pluss 2–3 min spørsmål.
    Dato: 26. eller 27. nov (foretrukket, framfor 19. nov).
  - 25 % av spørsmålene på muntlig eksamen gjelder metoden i paperet. Paperet teller ikke i karakteren.
  - Innholdet kan gjenbrukes i prosjektoppgaven med referanse.
- **Prosjektoppgaven** (veileder Skjetne, KI-gym for marine fartøy), punkt 4b:
  "Study RL agents for steering of ships. Train and run an RL agent on a vessel found in mcsimpy."
- **Sekundært: TTK28.** Gjenbrukes hvis Bjarne Grimstad godkjenner. Det skal ikke styre designet.
- **Fortelling for paperet:** Kan en RL-agent som styrer et skip, også vite når den er usikker?
  Aleatorisk usikkerhet kommer fra iboende tilfeldighet. Epistemisk usikkerhet kommer fra situasjoner agenten ikke er trent på.

## Status: piloten er ferdig (strøm som usikkerhetskilde)

Se `RESULTS.md`. **Behold piloten urørt**: tag commiten `pilot-current`, og behold `results/` fra piloten i egen mappe.
Kort oppsummert:
- QR-DQN (Discrete(7) giremoment, beslutning hvert sekund) lærer stifølging med Gunnerus i ukjent strøm og slår LOS+PD.
- Usikkerhetsoppdelingen ga ingen respons på spakene. **Hovedårsak: observerbarhet.** σ for strømfluktuasjonene og
  strømretningen er ikke observert, og de henger ikke sammen med noe agenten ser. Nettet predikerer derfor en fordeling
  midlet over σ, og estimatoren gjør ikke noe galt. En svak spak, kort trening og et seed-ensemble bidro også.
- Seed 0 divergerte sent i treningen. Uten en sjekk på verdiskala ville det gitt et falskt positivt resultat.

**Lærdommen er designprinsippet videre:** Kilden til støy kan være skjult, men *hvor mye* usikkerhet det er,
må henge sammen med noe agenten observerer. Både Clements m.fl. (vind bare på kanttilstander i gridworld) og
Hoel m.fl. EQN (sikthindre og ukjent intensjon hos andre biler, der risikoen avhenger av egen posisjon) er bygget slik.
Paperet bruker piloten som første del av fortellingen: uobserverbar støy gir ingen respons, mens en observerbar risikokilde gir respons.

## Status: kryssingseksperimentet er ferdig (oppsett v5, 17. nov 2026)

Det andre fartøyet med skjult intensjon fungerer. Endelig oppsett er **v5**. Full metode, teori og
reproduksjon står i `docs/method_v5.md`. Resultater i `RESULTS_crossing.md` (seksjon «Setup v5, full run»),
utviklingshistorikken v1–v4 i `docs/design_crossing.md`. Reserveplanen er **ikke** nødvendig.
Endelige tall: `results/crossing_v5/summary.md` (50 episoder per sett, 5 seeds × 150k beslutninger).
Kopi av `results/crossing_v5/` ligger utenfor git (Filip). `results*/logs/` er git-ignorert.

Kort oppsummert (skjult intensjon, 50 episoder):
- Kollisjon: ensemble 0,04, LOS-PD 0,84, CPA-regel 0,04. Avkastning: ensemble +42, LOS-PD −100, CPA-regel −130.
  Uten fartøy: |e| 2,8 m som baseline.
- Test 1 som forventet: σ_ale cirka 55 tidlig i møtet, 31–37 rett før CPA, cirka 5 etter passering, 2,1 uten fartøy.
- Test 2 delvis: predikert σ_ale 1,3× empirisk std, Spearman 0,37 (p = 0,017, 40 tilstander).
- Test 3 som forventet: σ_epi 28–35 ved 2–5 m/s, 40–55 ved 6–10 m/s. σ_ale flat. Kollisjoner bare utenfor treningsfarten.
- Test 3b delvis: σ_epi faller uten fartøy og øker kraftig ved 10 m/s med trening, men øker også på treningstilstander
  med fartøy (medlemmene har ikke konvergert til samme unnamanøver etter 150k beslutninger).

### Hva som måtte endres fra den opprinnelige planen (diskutert med Filip)

| Opprinnelig plan | v5 | Hvorfor |
|---|---|---|
| Discrete(7) giremoment hvert sekund | **Discrete(5) endring av kursavvik** {−30, −15, 0, +15, +30}° hvert 5. s, avviket holdes (±60°). Autopilot LOS+PD (baseline-forsterkningene) utfører det | Med giremoment ga ε-grådig utforskning aldri et vedvarende sving. Holdt kursordre gjør et tilfeldig valg til en varig kursendring (som COLREGS_gym og Woo & Kim) |
| Tilfeldig sti, side, vinkel og kryssingspunkt | **Rett sti, fra styrbord, 90°, kryssingspunkt 550 m.** Tilfeldig: om fartøyet finnes (p = 0,8), fart 2–5 m/s, tidsforskyvning ±15 s, skjult intensjon | For stor variasjon for treningsbudsjettet. Kun intensjonen er aleatorisk kilde |
| Observasjon: stifølging + relativ posisjon og hastighet | + **d_CPA og TCPA** (klassiske risikomål) + nåværende avvik. 17 features | Nettet lærte faren for sent fra rå relativtilstand. Gjør risikomengden observerbar (pilotlærdommen) |
| Stor kollisjonsstraff, mild nærhetsstraff | Kollisjon −200, **nærhetsstraff −1,0·(216 − d)/72 per sekund** innenfor 216 m, stibelønning exp(−\|e\|/50) | Kvantil-Huber-tapet ser bare fortegnet når feilen er stor: størrelsen på en sjelden sluttstraff når aldri nettet (−50/−200/−500 ga identiske nett). Tett straff læres |
| Stislutt som suksess (avslutning) | Stislutt = **trunkering** | Agenten ser ikke gjenværende sti (Pardo m.fl. 2018). Ellers inkonsistente verdier og oppblåst σ_epi |
| Beslutning hvert sekund, 300k steg | 5 s per beslutning, 150k beslutninger, sjekkpunkt hvert 50k | Kortere kredittfordeling. Sjekkpunktene brukes i test 3b |

Uendret: QR-DQN (sb3-contrib, 64-64, 32 kvantiler, samme hyperparametre som piloten), K = 5 seeds, beste sjekkpunkt,
verdiskala-sjekk, Clements' usikkerhetsmål (begge epistemiske mål rapporteres), kinematisk fartøy med skjult intensjon,
ingen strøm, ingen COLREG.

### Usikkerhetsmål (Clements m.fl.)

- Aleatorisk: std over kvantilene av *ensemble-gjennomsnittet*.
- Epistemisk: varians *per kvantil* på tvers av medlemmene, midlet over kvantilene (Clements). `epi_q` (std av medlemmenes
  Q-verdier) rapporteres i tillegg. Implementert i `vessel_rl/uncertainty.py`.

### Tester (forventninger skrevet ned før kjøring, rapporteres uansett utfall)

1. σ_ale mot tid til CPA: høy i møtet, lav etter passering og uten fartøy.
2. Kalibrering: fra midt-i-episoden-tilstander, utrullinger med ny skjult intensjon (betinget på at ingen manøver er sett);
   empirisk std mot predikert σ_ale.
3. σ_epi mot fartøyets fart, intensjon fast: stiger utenfor 2–5 m/s. **3b:** σ_epi over sjekkpunkter 50k/100k/150k.
4. Ytelse: kollisjonsrate, suksess, avkastning, |e|. Usikkerhet i kollisjonsepisoder.

### Begrensninger som skal stå i paperet

Ingen COLREG. Kinematisk punktfartøy, én manøver, ett møte. Fast egen fart (kun sving). Ingen strøm eller bølger.
Kollisjonssjekk med 1 s oppløsning, radius 72 m = 2 × 36 m (Gunnerus total lengde; Lpp 33,9 m, designvalg).
Ensemble kun via seeds (ingen RPF). σ_ale er ikke pålitelig utenfor treningsfordelingen. Kort trening.
Stifølging gjøres av autopiloten i v5, ikke av agenten (agenten bestemmer når og hvor mye den skal vike).
Flere oppsett ble prøvd før v5. Det skal nevnes kort med årsakene (se tabellen over).

## Tidsplan

- Eksperimentene er ferdige. Paperet skrives fra nå. **Frist onsdag 25. nov kl. 16:00.**
- Presentasjon 26. eller 27. nov.
- Fortelling: pilot (uobserverbar strøm → ingen respons) → kryssende fartøy (observerbar risiko → σ_ale følger møtet,
  σ_epi stiger utenfor treningsområdet).

## Neste gang: her tar vi opp tråden (status 18. nov 2026)

**Åpne punkter, i prioritert rekkefølge:**
1. **Ingenting er committet siden piloten** (siste commit `008e148`, tag `pilot-current`). Alt v5-arbeid (env_crossing,
   scenarios_crossing, setups, target, train/evaluate-skript, docs, RESULTS_crossing.md) og endringer i env.py, baseline.py,
   uncertainty.py og train_all.py er ukommittet. Foreslått: commit + tag `crossing-v5`. **Spør Filip først.**
   `results/` er utrackert; bare `summary.md`, figurer og csv bør inn, ikke `logs/`.
2. **Skrive paperet** (TMR06, frist 25. nov 16:00). Ikke startet. Kilde for metode: `docs/method_v5.md` (engelsk, 15 seksjoner,
   teori, kode, versjoner, reproduksjon). Resultater: `results/crossing_v5/summary.md` og figurene der. Pilot: `RESULTS.md`.
3. Presentasjon (8 min) etter paperet.
4. Tilbudt, ikke bekreftet: kommentar om kilden til `L_SHIP = 36` (total lengde, Lpp 33,9 m) i kode og docs.
5. Valgfritt: melde mcsimpy-issue om `eta_dot` med lagret `nu` (punkt 2 under Kjente funn). Kun dokumentere, ikke fikse.

**Svar Filip allerede har fått (ikke gjenta utredningen):**
- Resultatene er gode nok for paper og presentasjon. Det som er «delvis» (test 2, 3b) rapporteres ærlig som begrensning.
- PPO er ikke nødvendig: problemet var handlingsrommet og utforskningen (løst med holdt kursavvik), ikke QR-DQN.
  QR-DQN beholdes fordi kvantilene gir σ_ale direkte.
- Høyere kollisjonsstraff hjelper ikke (kvantil-Huber), tett nærhetsstraff gjør det.
- `GunnerusPathEnv` (`vessel_rl/env.py`) er wrapperen rundt mcsimpy; kryssingsmiljøene arver fra den.

**Praktisk arbeidsmåte:**
- Python: repo-`.venv` (`.venv/Scripts/python.exe`). Versjoner i `docs/method_v5.md`.
- Velg oppsett med `--setup v5` (trening) og miljøvariabelen `SETUP=v5` (evaluering, `evaluate_crossing.py`). `vessel_rl/setups.py` samler alt.
- Lange kjøringer: i bakgrunnen via `scripts/keep_awake.py` (PC-en sovnet ellers). Full evaluering tar over 10 min.
- Skriv patch-/hjelpeskript til fil i stedet for heredoc i én kommando (sitatfeil i Git Bash).
- Kodekommentarer og docs på engelsk, svar på norsk. Commit bare når Filip ber om det.

## Vedtatte rammer (uendret)

| Valg | Beslutning | Begrunnelse |
|---|---|---|
| Simulator | `mcsimpy`, gren `preprocessor-integration`, festet til commit `3348bf1` | Grenen veileder ønsker. Ikke flettet til master |
| Modifikasjoner | Ingen i mcsimpy. Alt i egen wrapper | Minimalt inngrep |
| Fartøy | `GunnerusManeuvering3DoF` | Eneste Gunnerus-modell for transittfart. `RVG_DP_6DOF` er en DP-modell |
| Miljø-API | Gymnasium, egen tynn wrapper | McGym er ikke `gymnasium.Env` og hardkoder strøm til 0 |
| Rendering | Matplotlib-baneplott, `rgb_array` for video. Ingen pygame | Nok til paper og slides |
| Integritet | Flere seeds, testscenarioer som ikke er brukt i trening, læringskurver med spredning, forventninger skrevet ned før kjøring | |

## Kjente funn i mcsimpy

1. **Strømresponsen er fysisk:** Munk-momentet (m22 − m11)·u_r·v_r fra `Ca(nu_r)` får det uregulerte fartøyet til å snu,
   og Gunnerus-parametrene er retningsustabile. Mistanken om `Crb(nu)` var feil. Med kursregulator oppfører modellen seg riktig.
2. `eta_dot = Rz(eta[2]) @ self._nu` bruker lagret `nu` i RK4-trinnene. Gir liten unøyaktighet. Bør meldes som issue.
3. Med generaliserte krefter er giremomentgrensen et designvalg. 4e5 Nm var for lavt (Munk-momentet dominerte), 1.5e6 Nm fungerer.

Andre fakta: `vessel.integrate(Uc, beta_c, tau)` (definert i basisklassen `Vessel`, `mcsimpy/simulator/vessel.py`). RK4 alltid på grenen.
3DOF-modellen har ingen hoveddimensjoner; `L_SHIP = 36` m settes i `env_crossing.py`. Cirka 5 700 steg/s. Ingen bølgelaster i 3DOF-modellen.
Installasjon: `pip install git+https://github.com/NTNU-MCS/mcsimpy.git@3348bf1`

## Relaterte arbeider

- **Clements m.fl. (2019/2020)**, *Estimating Risk and Uncertainty in Deep Reinforcement Learning*, arXiv:1905.09638
  (ICML 2020 UDL-workshop). UA-DQN: QR-DQN + tilnærmet bayesiansk inferens med to nett. Gridworld med vind bare på kanten, og MinAtar.
- **Hoel, Wolff & Laine**, *Ensemble Quantile Networks: Uncertainty-Aware RL with Applications in Autonomous Driving*, IEEE T-ITS.
  IQN + ensemble RPF. Aleatorisk usikkerhet fra sikthindre og intensjon. Epistemisk test med høyere fart på andre biler
  (15 → 25 m/s) der aleatorisk usikkerhet er holdt utenfor. **Hovedforbilde for designet.**
- Meyer, Robinson, Rasheed & San (2019), arXiv:1912.08578. PPO-stifølging og kollisjonsunngåelse, 3DOF, 2×64-nett.
- Meyer m.fl. (2020), COLREG-kompatibel versjon, IEEE Access.
- Woo & Kim (2020), kollisjonsunngåelse for USV med DRL (semi-MDP, PID styrer). Samme struktur som v5.
- Dalhaug (2026), MTech, COLREGs_gym på McHorcrux (Roen 2025), CSAD_DP_6DOF i skala 1:90. MaskablePPO, girrate-kommando
  integrert til kursreferanse, 5 s beslutninger. Kode lokalt i `Masterprosjekt_cloned/COLREGS_gym_thesis`. Inspirerte v5-handlingen.
- Larsen m.fl. (2021), *Comparing DRL Algorithms' Ability to Safely Navigate Challenging Waters*, Front. Robot. AI.
  Off-policy-metoder feiler når kompleksiteten øker; støtter forenklingen av scenarioet.
- Pardo m.fl. (2018), *Time Limits in Reinforcement Learning*, ICML. Begrunner trunkering ved stislutt.
- Dabney m.fl. (2018), *Distributional RL with Quantile Regression* (QR-DQN).