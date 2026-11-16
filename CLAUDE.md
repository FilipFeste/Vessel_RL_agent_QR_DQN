# RL-agent for styring av skip med usikkerhetsestimering (mcsimpy)

Kontekst fra planleggingssamtaler 9.–16. nov 2026. Les hele filen før du foreslår endringer.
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

## Nytt eksperiment: ett kryssende fartøy med ukjent intensjon

Dette er EQN-designet overført til sjøen, med så få endringer som mulig i dagens kode.

| Element | Beslutning |
|---|---|
| Eget fartøy | Som før: `GunnerusManeuvering3DoF`, Discrete(7) giremoment, fast surge-kraft, beslutning hvert sekund, `M_MAX = 1.5e6` Nm |
| Oppgave | Stifølging som før, pluss ett annet fartøy som krysser stien |
| Strøm | **Fjernes** (U_c = 0). Eventuelt konstant og svak, men ingen fluktuasjoner |
| Statiske hindringer | **Ingen.** Når de er observert, er de deterministiske og gir ingen aleatorisk usikkerhet |
| Det andre fartøyet | Kinematisk modell (punkt med kurs og fart), ikke mcsimpy. Tilfeldig startgeometri slik at det krysser stien foran eget fartøy fra babord eller styrbord |
| Aleatorisk kilde | **Skjult intensjon:** fartøyet holder kurs og fart, eller gjør én manøver (kursendring, for eksempel ±30–60°, eller fartsendring) på et tilfeldig tidspunkt. Intensjonen observeres ikke |
| Observasjon | Dagens stifølgingsfeatures + relativ posisjon og relativ hastighet til det andre fartøyet i body-frame, normalisert. Én fast vektor, ingen sensorstråler. Hvis fartøyet ikke finnes eller er utenfor rekkevidde: tydelig standardverdi (for eksempel stor avstand) |
| Belønning | Dagens stifølgingsbelønning + stor straff ved kollisjon (avstand under en sikkerhetsradius, for eksempel 2 skipslengder; Gunnerus er cirka 36 m) + eventuelt en mild straff for nærhet. Kollisjon avslutter episoden |
| COLREG | **Utenfor omfanget.** Si det eksplisitt i paperet (Dalhaug 2026 dekker det) |
| Algoritme | QR-DQN (`sb3-contrib`) som før. Behold beste sjekkpunkt (`EvalCallback best_model_save_path`) |
| Ensemble | K = 5 seeds. **Ingen RPF nå**, nevnes som videre arbeid. Sjekk verdiskalaen før medlemmer tas med (kriteriet fra piloten) |
| Baseline | LOS+PD som før, kun for stifølging. Ingen klassisk kollisjonsunngåelse kreves |

### Usikkerhetsmål (Clements m.fl.)

- Aleatorisk: varians (eller std) over kvantilene av *ensemble-gjennomsnittet*.
- Epistemisk: varians *per kvantil* på tvers av medlemmene, midlet over kvantilene. Det er Clements' definisjon.
  **Sjekk `uncertainty.py`.** Hvis den bruker std av Q-verdiene (kvantilsnitt) på tvers av medlemmene, rapporter begge eller bytt til Clements' definisjon.

### Tester og forventninger (skrives ned før kjøring, rapporteres uansett utfall)

1. **Aleatorisk, langs episoden:** σ_ale skal være høy når det andre fartøyet nærmer seg og intensjonen fortsatt betyr noe,
   og lav før møtet, etter passering og i episoder uten fartøy. Plott σ_ale mot tid eller avstand til CPA.
   Fasiten er kjent på forhånd, fordi risikoen henger sammen med observerbar geometri.
2. **Aleatorisk, kalibrering:** Fra et utvalg tilstander kjøres M ≈ 30–50 utrullinger med ny tilfeldig intensjon.
   Sammenlign empirisk std av avkastningen med predikert σ_ale.
3. **Epistemisk (EQN-analog):** Det andre fartøyets fart i test er høyere enn treningsspennet, for eksempel trening 2–5 m/s
   og test opp til 8–10 m/s. **Intensjon fast (ingen manøver)** for å holde aleatorisk usikkerhet utenfor. σ_epi skal stige med farten.
4. Ytelse i alle tester: kollisjonsrate, mean |e|, avkastning. Se om høy usikkerhet faller sammen med kollisjoner.

Et negativt resultat er gyldig, men må forklares.

## Tidsplan og reserveplan

- Implementasjon av fartøy, observasjon, belønning og scenariosampler: 1–2 dager. Trening: cirka 11 min per seed på CPU.
- **Reserveplan:** Hvis det nye oppsettet ikke gir brukbare resultater innen **fredag 20. nov**, skrives paperet om piloten alene,
  med den negative konklusjonen og forklaringen om observerbarhet, og fartøysoppsettet som videre arbeid.
- Paperet skrives parallelt fra 21. nov. Frist 25. nov kl. 16:00.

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

Andre fakta: `vessel.integrate(Uc, beta_c, tau)`. RK4 alltid på grenen. Cirka 5 700 steg/s. Ingen bølgelaster i 3DOF-modellen.
Installasjon: `pip install git+https://github.com/NTNU-MCS/mcsimpy.git@3348bf1`

## Relaterte arbeider

- **Clements m.fl. (2019/2020)**, *Estimating Risk and Uncertainty in Deep Reinforcement Learning*, arXiv:1905.09638
  (ICML 2020 UDL-workshop). UA-DQN: QR-DQN + tilnærmet bayesiansk inferens med to nett. Gridworld med vind bare på kanten, og MinAtar.
- **Hoel, Wolff & Laine**, *Ensemble Quantile Networks: Uncertainty-Aware RL with Applications in Autonomous Driving*, IEEE T-ITS.
  IQN + ensemble RPF. Aleatorisk usikkerhet fra sikthindre og intensjon. Epistemisk test med høyere fart på andre biler
  (15 → 25 m/s) der aleatorisk usikkerhet er holdt utenfor. **Hovedforbilde for designet.**
- Meyer, Robinson, Rasheed & San (2019), arXiv:1912.08578. PPO-stifølging og kollisjonsunngåelse, 3DOF, 2×64-nett.
- Meyer m.fl. (2020), COLREG-kompatibel versjon, IEEE Access.
- Woo & Kim (2020), kollisjonsunngåelse for USV med DRL (semi-MDP, PID styrer).
- Dalhaug (2026), MTech, COLREGs_gym på McHorcrux (Roen 2025), CSAD_DP_6DOF i skala 1:90.