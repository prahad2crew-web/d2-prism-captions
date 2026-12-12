# Marathon reel (D2_marathon_edit_v1_CTA-share.mp4): edit plan v1

Source: 1080x1920, 30 fps, 59.77 s, Tamil/Tanglish speech. The source already has burned-in English captions (Poppins + italic serif) and a "Dr. Praha" lower third.

## Transcript (whisper large-v3, checked against the burned-in captions)

| src time | Spoken (Tanglish) | Meaning |
|---|---|---|
| 1.32–5.48 | Odum podhu thideernu mayakkam pottu vizhundhu uyir vidugiraar | While running he suddenly fainted, fell and died *(this gets replaced by the new hook VO)* |
| 5.48–8.48 | Oru emergency doctor-aa ungalidam naan solla vendum ninaikkiradhu | As an emergency doctor, what I want to tell you |
| 8.48–9.82 | onne onnudhaan | is just ONE thing |
| 9.82–13.38 | Odurappo nenju vali, thalai suthal, kann iruttura maadhiri vandhaa | If you get chest pain, dizziness or blacking out while running |
| 13.38–16.84 | udane oduvadha stop pannunga, help kelunga | stop running right away and ask for help |
| 16.84–19.30 | Yen appadi nadakkudhu? Podhuvaa naalu kaaranam | Why does it happen? Usually 4 reasons |
| 19.76–23.10 | Heat stroke, HOCM, dehydration, rhabdomyolysis | |
| 23.18–27.5 | So physical test-ku prepare panreengana, veyil-la konjam konjamaa odi pazhagikonga | Preparing for the physical test? Train in the heat little by little |
| 27.64–30.90 | Odura annaikku light-aa saapittu thanni kudichittu ponga | On race day eat light and drink water |
| 30.90–36.20 | Family-la yaaraavadhu chinna vayasula irandhurundhaanganaa, oduradhukku munnaadi oru ECG & echo edunga | If anyone in your family died young, get an ECG & echo before running |
| 36.20–42.12 | Odi mudichadhukku apram severe-aana muscle pain, cola colour-la urine pochunna, udane hospital ponga | After the run: severe muscle pain or cola-coloured urine → go to hospital now |
| 42.12–50.60 | Indha test nadathuravangalum ambulance, AED, medical team, thanni, body-ya cool panra vasadhi, ellaame ready-aa vachirukkanum | Test organisers must have ambulance, AED, medical team, water, body cooling all ready |
| 50.66–56.10 | Government velai pala perodu kanavu. Velai mukkiyam dhaan, aana adhai vida unga uyir mukkiyam | A government job is many people's dream. The job matters, but your life matters more |
| 56.10–59.68 | Physical test-ku prepare pannittu irukka unga friend-ku indha video-va share pannunga | Share this with a friend preparing for the physical test |

Please check these: "veyil-la" at 24.98 (whisper heard "bail-la" but the burned caption says "train in the heat"), and "irandhurundhaanganaa" at 32.9 (whisper's text is garbled; the meaning matches the "died suddenly when young?" caption).

## Done in preview v1 (`preview/marathon_hook_preview_v1.mp4`, 10 s)
- 0–2.5 s: running only (src 0–2.5). Body-on-ground shots (src 2.5–5.95, including your 3.8–5.0) are removed.
- Bib blurred on every frame (tracked). **Note: the bib reads 0896, not 0816.**
- The old title "50 METRES FROM THE FINISH / HE NEVER GOT UP" is removed: the blurred background band was regenerated cleanly.
- From 0.3 s: yellow Anton title, top at y=180: FINISH-KU 50 METRE / MUNNAADI ENNA NADANDHUCHU?
- Heartbeat SFX from 0 s (synthesized, so no licensing issue), fading out at about 3 s.
- 2.5 s: cut to the doctor, punch-in 110% → 114% → 125% on "ONE thing". The framing keeps the burned-in "As an emergency doctor," and the lower third inside the frame.
- The doctor shot starts at src 5.95 (the first frame after the black), not 6.3. At 6.3 the audio would start mid-word ("…gency doctor"). His audio comes in 0.55 s before the picture as a J-cut, so "Oru emergency doctor-aa" stays complete and lip sync is preserved.

## Blocked: needs your voice recording
1. **Hook VO** "Government velai-kaaga 10 km odina 28 vayasu paiyan, finish-ku 50 metre munna vizhundhu uyir pochu" (~5 s).
2. **HOCM**: "pirandha mudhal heart-la irukkura prachanai" (~2.5 s).
3. **Rhabdo**: "thasai karainju urine brown" (~2 s).

I can't generate the doctor's voice. Record each line on a phone (quiet room, ~20 cm from the mouth) and upload them. Until then the preview has heartbeat + ambient sound under the running shot.

Timing issue: 2.5 s of running can't hold a 5 s VO. Proposed fix: play src 0–2.5 at 0.5× slow-motion (5 s, dramatic) under the VO, then cut to the doctor. Everything after shifts about 2.5 s.

## Proposed versions
**Main feed (~60 s)**: hook VO + slow-mo, then the doctor, then everything else, plus:
- 19.8–23.1 reasons grid: after "HOCM", freeze or extend the grid for the HOCM VO with the on-screen line "HOCM = PIRANDHA MUDHAL HEART PRACHANAI"; after "rhabdomyolysis", the same for "RHABDO = THASAI KARAINJU URINE BROWN".
- Organiser B-roll 42.1–50.6 (8.5 s) → about 3.5 s: keep "Indha test nadathuravangalum ambulance, AED … thanni", visuals ambulance → AED → water. Cut "medical team", "body cooling" and "all ready".
- Estimated length: 59.8 − 3.45 (hook) − 5 (B-roll) + ~9.5 (new VO) ≈ 61 s.

**Trial (~40 s)**: same as main, minus training tips 23.2–30.9, muscle-pain/cola-urine 36.2–42.1 (the rhabdo explanation already covers it) and the organiser B-roll. Estimated length ≈ 39–40 s.
