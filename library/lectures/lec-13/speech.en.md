---
lecture: 13
title: "AI in Logistics and Transportation"
module: 3
duration_min: 90
audience: "3rd-year engineering students (general, not domain specialists)"
status: draft
version: 2
created: 2026-05-22
updated: 2026-12-05
issue: 363
branch: issue-363-lec-13-deck-rebuild
type: speech
length_words_target: ~6.8k (matches RU visible body)
derived_from: [chapter.md, chapter-part2.md, chapter-part3.md, deck.yaml, slides/*]
keystone_axis: "The measured park triple (1,000,000 warehouse robots / ~10 Aurora / 3,067 Waymo) — a five-order-of-magnitude spread explained by environment structure, not technology release date"
pacing_target: "~88.3 minutes by summing duration_min in deck.yaml v2 — fits within the revised 90-minute slot (Lecture 7 precedent) with buffer; presentation-designer's cut-order is cancelled; conversational pace ≈70-85 words/minute in Russian (speech translated 1:1 from RU, EN delivery pace may differ)"
strict_in_share: ">50% (failure cases + criteria + alternatives distributed across §1-§4)"
bridge_phrases: "4 dividers — each 'Section N of five'; soft bridge to Lecture 14"
slides_covered: [s01..s47]
notes: "Full rebuild to match deck.yaml v2 (issue #363, rework/architecture.md) — 47 slides instead of 41: keystone reform (cumulative map instead of the full ladder), 2 new groundings (s07, s37), 3 splits (s29/s30, s31/s32, s44/s45), 3 cumulative closing maps replacing failure matrices (s13, s23, s35), a new throughline-count slide (s46). Direct translation of the RU speech.md rewrite — same structure, timings, and numbers."
---

# Lecture 13. AI in Logistics and Transportation — Lecturer's Speech

**Duration:** ~88.3 minutes by summing `duration_min` in `deck.yaml` — target slot 90 minutes (Lecture 7 precedent), no further cutting needed, buffer retained.
**Slides:** 47 (38 content + 4 dividers + cover + lecture-map + glossary + keystone + Q&A pair + closing hero).
**Source of truth:** chapter v2 (3 parts) + `deck.yaml` v2-deckkit-rebuild + `slides/*.md` (47 files).

---

## Lecturer's Preparation (before the lecture)

### What to keep in mind

The main idea is no longer "a five-level ladder, revealed all at once" but **a spread across three numbers that the lecture explains as it goes**: a million warehouse robots, about ten Aurora trucks, three thousand sixty-seven Waymo vehicles. The keystone (s05) does not reveal the ladder — it poses the question. The full ladder only comes together at the close of each section through a cumulative map (s13, s23, s35), converging at s46-s47.

The tone is "trust but verify." More than half the content is about failures. Cruise is now split across two slides (s31 the event, s32 the price) without the "centerpiece case" framing — it is no more important than Uber Tempe or the Houthis. Uber Tempe (s33) opens with the number 5.6 seconds, not with the chronology — a deliberate rhythm break. UPS ORION (s15) and the decision framework (s42) are the main anti-hype moments.

### What to verify the day of

- Waymo press: `https://waymo.com/press/` — rides per week and fleet size.
- NHTSA SGO: `https://www.nhtsa.gov/laws-regulations/standing-general-order-crash-reporting` — confirmed Tesla fatalities.
- Pony.ai 6-K: `https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=PONY` — Guangzhou first, Shenzhen second.
- Aurora press: `https://aurora.tech/news/` — route status and fleet size.
- KamAZ press: `https://kamaz.ru/press/` — unit count on the M-11, expansion onto the M-12.
- Tesla Robotaxi tracker: `https://nationaltoday.com/us/tx/austin/news/` — crash count and miles driven.
- Read slides 1, 5, 15, 18, 31-32, 38, 42 aloud with a stopwatch.

### 30 minutes before

Projector. Presentation in presenter mode. Bottle of water. Phone on silent.

### If something goes wrong

- Data has changed — say so verbally, don't argue with the slide.
- Projector fails — printed key slides (1, 5, 15, 31-32, 38, 42).
- Q&A drifts into marketing — gently steer back: "let's look at this from the engineering side."

---

## s01 — Hook · Three pictures side by side · 3 min

Hello. Before we say the first word about AI in logistics — look here.

[pause 3 seconds]

Three business-press headlines over eighteen months. Three pictures that are changing our understanding of where autonomous transportation systems work, and where they don't.

[pointing at the left panel]

**December 2024.** General Motors shuts down Cruise after eight years of investment. Ten billion dollars in operating losses. Less than five hundred million in revenue over its entire history. For every dollar of revenue — twenty dollars of burned capital. The cause — a single incident on October 2, 2023, in San Francisco.

[center panel]

**March 2026.** Waymo. Five hundred thousand paid rides per week. Three thousand sixty-seven vehicles. More than ten US cities. Over nineteen months — a tenfold growth. And yet the company does not publicly report profitability per ride.

[right panel]

**February 2026.** Tesla Robotaxi in Austin. Launched June 22, 2025. Fourteen crashes over eight months. About eight hundred thousand paid miles. The first public statistics for a vision-only stack, without lidar and without an HD map.

[pause, lower your voice]

Three pictures pose one question.

**Why did Waymo survive, Cruise go bankrupt, and Tesla is only just beginning?**

[pause 2 seconds]

If it were only about technology — all three use similar sensor stacks. If it were only about capital — Cruise had GM's ten billion, Waymo had Alphabet's practically infinite capital. If it were only about regulation — both operated in the same cities under the same DMV.

It's about **the environment** and about the discipline of what we will today call the operational design domain — **ODD**. In what environment do you work — and what follows from that for your AI stack? This is the question I will keep returning to for the next hour and a half, and the answer will come together at the very end — by name, for each of the three pictures.

[Transition to s02]

---

## s02 — Cover · 1 min

Lecture thirteen. AI in logistics and transportation. Part of the course's third module.

Today — where AI works in this industry, where it doesn't, and how an engineer should decide. Three goals: name the levels of environment structure, and for each — the dominant AI tools of 2026; critically assess the vendor's "our autonomous transport will replace X percent of drivers"; describe the regulatory landscape and formulate criteria for "AI isn't needed or doesn't work."

Before we look at companies — we'll work through the grounding: how each stage was solved classically, long before any trained model. This isn't a digression, it's a mandatory part of every section.

[Transition to s03]

---

## s03 — Lecture route · 1 min

The route — five sections, each with its own grounding before the examples and a cumulative map at the close.

First — the **controlled environment**: warehouse, port, rails.

Second — the **semi-structured highway**: opened not by a startup, but by UPS ORION.

Third — the **urban street of robotaxis** and the last mile: Waymo survived, Cruise went bankrupt — in two slides.

Fourth — the **black swan and the decision framework**: here AI is blind by definition.

Fifth — the **closing**: the throughline count and the ring-back.

This is a heavy lecture. More than half of it is about failures. That is intentional.

[Transition to s04]

---

## s04 — Ten acronyms · 2 min

Ten acronyms without which we can't go further. They'll recur throughout the whole lecture.

**SAE J3016** — the standard, six levels of automotive autonomy from zero to five. The key ones for us are L3 "you can take your eyes off the road" and L4 "driverless within a defined domain."

**ODD** — Operational Design Domain. A formal description of the conditions under which the system was designed to operate. The most important engineering concept of the lecture.

**AV** — Autonomous Vehicle. **AMR** — Autonomous Mobile Robot, warehouse-type.

**OR** — Operations Research. Mathematical optimization: linear programming, the traveling salesman problem, the vehicle routing problem. **This is not AI in the modern sense**, and for cleanly defined tasks it is often better.

**HD map** — a detailed map of the road, accuracy about ten centimeters. Tesla rejected it; the others use it.

**EOQ** — Economic Order Quantity. The optimal order size, a 1913 formula, three parameters, it works.

**TSP** and **VRP** — the traveling salesman problem and the vehicle routing problem.

**HITL, HOOL, HOTL** — human-in-the-loop, human-on-the-loop, human-out-of-the-loop. Three levels of human participation.

Remember **ODD** and **OR** — the two key words of the lecture.

[Transition to s05]

---

## s05 — Keystone: three parks, a thousandfold difference · 2 min

Here are three numbers I'll start with, and I deliberately won't explain them right now.

[pointing at the blocks]

First — more than a million warehouse robots in the Amazon Robotics network, as of summer 2025. Second — about ten Aurora trucks on commercial routes, as of the end of 2025. Third — three thousand sixty-seven fifth-generation Waymo vehicles, per the NHTSA disclosure as of December 2025.

[pause]

The same investment horizon, the same level of technology — and a five-order-of-magnitude spread in deployment scale. A million versus ten.

I'm deliberately leaving this spread unexplained — the answer to it is tonight's question: in what environment do you work, and what follows from that for your AI stack. The full ladder will come together over sections one through four; we'll return to these numbers at the close.

[lower your voice]

This is where the keystone's second row was supposed to go — my own personal testimony on logistics. I don't have one for this lecture's material, and I won't invent one just to make the slide symmetrical. You're seeing a gap, not a fabrication.

The line to carry into the first section: three parks, a thousandfold difference. It's not about the technology's release date — it's about how structured the environment is.

[Transition to s06]

---

## s06 — Section 1 divider · 0.5 min

**Section one of five.** The controlled environment: warehouse, port, rails.

The level where AI works maturely. The cost of error here is pennies from a misplaced warehouse pallet. It will grow with every section from here.

[Transition to s07]

---

## s07 — Grounding: how warehouses and ports were solved classically · 1.5 min

Before we look at Symbotic, Amazon Robotics, and the AMR stack — let's work through the stage itself: what the warehouse and the port actually solve, and how that was solved classically.

The stage's data — item position, order status, bin availability. The question — where to put what arrived, and in what order to pick what needs to ship.

Three classical methods. **WMS routing**: the warehouse management system keeps a bin directory and assigns a picker's route by deterministic rules. **Barcode and RFID**: item identification without a camera and without a model. **Conveyor PLC logic**: controllers sort the flow by hard-coded physical rules — weight, size, chute code.

None of the three require perception in the computer-vision sense. When a model does appear at this stage — it's added ON TOP of this foundation, not in place of it.

The stage's decision — pick, pack, ship. The stage sits after receiving, not instead of it.

[Transition to s08]

---

## s08 — Symbotic + Walmart · 2 min

The canonical example of warehouse integration in 2024-2025 is Symbotic with Walmart. In January 2025, Walmart committed to deploying Symbotic across four hundred accelerated-fulfillment centers. **A backlog of more than five billion dollars** — about four years of Symbotic's revenue, in advance.

What Symbotic does technically — full warehouse automation: palletizing, depalletizing, picking, sorting. Under the hood — classical industrial robots plus mobile platforms plus computer vision for recognizing SKUs. It's not one machine-learning model, but an integrated system where ML handles recognition while the control logic stays deterministic — the same classics we just walked through.

And here's this case's honest gap. Neither Symbotic nor Walmart names the cost of a comparable classical fulfillment center in the same currency as this backlog. Five billion is a number about demand for the product, not about the economics of the installation against an alternative.

The main risk is capital intensity: tens of millions per center, small retailers can't afford it. The second risk is single-vendor lock-in. The engineer's lesson — ask about the exit strategy in a long-term contract.

[Transition to s09]

---

## s09 — Amazon Robotics · 2 min

Amazon chose a different strategy — not buying from a vendor, but building in-house. In June 2025, Amazon announced it had surpassed **one million robots** in its own network. That's the first number from today's triple.

Four main models. **Sparrow** — a picker with a vacuum grip and vision, 2022. **Sequoia** — mobile storage. **Proteus** — a fully autonomous mobile robot, working alongside people. **Vulcan** — the most interesting: a **tactile sensor** added to vision, 2024-2025.

The lesson of Sparrow-to-Vulcan. Vision-only works for typical objects, but soft packaging and transparent bottles need tactile information. Over three years, Amazon took a disciplined path from "vision solves everything" to "we need a tactile sensor."

And we can already compare the parks: a million Amazon robots against ten Aurora trucks — a hundred-thousandfold difference. Against three thousand Waymo vehicles — a hundredfold difference. Autonomy in the controlled environment is already massive. Autonomy on the road is still narrow.

[Transition to s10]

---

## s10 — AMR: Locus + GreyOrange · 2 min

AMR is a category of warehouse robotics where the robot moves along the floor in cooperation with a human picker.

**Locus Robotics** — more than five billion picking operations, more than three hundred fifty deployments, partners FedEx, GXO, DHL. **GreyOrange Butler** works differently: the shelf itself moves to the workstation. **Geek+** — the Chinese counterpart, the leader in Asia.

Baseline: without AMR — fifty to a hundred picks per hour per worker, with AMR — a hundred to two hundred fifty. A two-to-threefold increase.

Important — AMR isn't plug-and-play. Deployment in a legacy warehouse takes three to nine months.

And here's the first failure bucket of level one. Unions in the UK and the US in 2023-2024 raised the alarm: after AMR deployment, the picker's pace is imposed by the robot. This resonates with the Toyota Jidoka principle from lecture eleven — AI should augment the worker, not turn them into an attachment of the conveyor. The unions flag this boundary, and the engineer should understand it in advance.

[Transition to s11]

---

## s11 — Port automation · 2 min

Port automation is the next category. Fully automated terminals exist: Maasvlakte II in Rotterdam, Long Beach LBCT, Yangshan in Shanghai. Vendors — ABB, Konecranes, ZPMC, with the latter holding about seventy percent of the STS-crane market.

The technology works. The container unloads automatically, rides a cart, and stacks automatically.

But in October 2024 there was an ILA strike — the International Longshoremen's Association, about eighty-five thousand workers. The main demand — stop further automation of East Coast ports. The potential damage from a prolonged strike — up to five billion dollars a day.

**The technology is ready. It's economically advantageous. But labor politics blocks it.**

This is an important lesson: technological readiness doesn't equal adoption. The same technology, different outcomes across continents — in Europe individual countries negotiate with unions in advance. Adoption depends on the environment in the broad sense — not only the physical one, but the social one too.

[Transition to s12]

---

## s12 — KONUX rail + boundaries of level 1 · 2 min

Closing out level one. **KONUX** — predictive maintenance of railway switches on Deutsche Bahn. Vibration and temperature sensors, ML predicts when a switch will need maintenance. A mature use case, but adoption is slow — the same pilot purgatory as lecture eleven: the technology works, adoption is limited by the customer's bureaucracy.

Now, three boundaries of level one.

**First. Humanoid hype.** Tesla Optimus, Figure 02, UBTech Walker S1. By 2026 — all at the stage of pilots on tens of units, not production operation. Counterfactual: Amazon Sparrow and Vulcan do millions of picks a day at fifty to a hundred fifty thousand per unit, against a hundred to three hundred thousand for a humanoid. A specialized robot for a specialized task gives a better ROI.

**Second. Capital intensity.** Tens of millions per installation.

**Third. The "lights-out warehouse" myth.** A fully unstaffed warehouse for a broad assortment is a myth. A real broad-SKU warehouse needs a human for edge cases.

[Transition to s13]

---

## s13 — Closing section 1: cumulative map · 1.5 min

Closing out section one — we're putting together a short cumulative map. Level one of the environment ladder is closed: the most controlled part of the transport-and-logistics chain, and here AI in 2026 works most maturely. The level's representative — a park of more than **a million** warehouse robots.

But maturity doesn't mean an absence of boundaries. Four questions to keep in your pocket.

First boundary — capital intensity: tens of millions per center, billions per terminal. The level is only accessible to large players. Second — OEM lock-in: what's the exit strategy, what does migration cost ten years from now? Third — the lights-out myth: what percentage of SKUs is handled without a human? Fourth — the seasonal distribution shift: what's the error rate at peaks, who pays for retraining?

The section's verdict: the environment is structured — AI works maturely, ROI is measurable. But capital needs are large, lock-in is real, and lights-out is a myth for a broad assortment.

Next — section two, the highway, where environment structure is already weaker, and the cost of error is a whole truck's cargo, not pennies from a warehouse misplacement.

[Transition to s14]

---

## s14 — Section 2 divider · 0.5 min

**Section two of five.** The semi-structured highway.

A step up the ladder. Weather, speed, emergent situations. The cost of error — a whole truck's cargo. Here the startup story is brutal.

[Transition to s15]

---

## s15 — UPS ORION: grounding section 2 · 3 min

Before we look at Aurora, Mobileye, and KamAZ — I want to open section two not with a startup, but with the canonical example of how highway routing was solved classically. UPS ORION.

[pause]

The numbers. UPS saves about a hundred million miles of driving per year across the whole fleet — about a hundred twenty-five thousand vehicles. Ten million gallons of fuel. **Three to four hundred million dollars saved per year.**

What's under the hood. This is operations research — integer programming plus heuristics plus the vehicle routing problem, VRP. **Not deep learning. Not reinforcement learning. Not generative AI.** The tools are Gurobi, CPLEX, Google OR-Tools. The algorithms date to the 1950s-60s.

[slowly, emphasize]

Let me repeat. A hundred million miles saved a year. Three to four hundred million dollars. Without machine learning. Classical 1950s math.

This is section two's grounding: ORION itself is a classical mode, scaled up to where deep learning is usually expected. The stage's decision — a driver's route for the day, assigned by integer programming, not a neural network.

Three questions for an ML routing vendor. First — what's the comparison against an OR baseline? No comparison — a red flag. Second — what's your VRP solver? "End-to-end deep learning" — ask about explainability and edge cases. Third — is demand stationary? For stationary demand, EOQ plus safety stock work no worse than ML — these are 1913 formulas.

UPS ORION isn't the only example — FedEx, Maersk, ZIM use the same class of methods. Take this with you: when a vendor says "our AI optimizes by twenty-five percent" — ask about the comparison to an OR baseline.

[Transition to s16]

---

## s16 — Aurora Dallas-Houston · 2.5 min

Aurora Innovation — the first company in the US to launch a fully driverless commercial freight run on the highway. May 1, 2025. The Dallas-Houston route, about two hundred forty miles of the I-45.

The fleet by the end of 2025 — about ten vehicles. The PACCAR Peterbilt platform plus the Aurora Driver software stack. Expansion in 2026 — Fort Worth-El Paso, Phoenix.

The main thing that sets Aurora apart from the ones that didn't survive — **crawl-walk-run**. Crawl — years of tests with a safety operator, 2018-2024. Walk — Dallas-Houston with an operator, 2023-2024. Run — the driverless commercial launch of May 2025 on a single route, worked out over years.

This is engineering discipline. Aurora doesn't promise "we'll replace X percent of drivers." It doesn't expand ODD aggressively.

[pause]

Remember: **ten vehicles**. That's the second number from our triple. Everyone else promised thousands and didn't make it. Aurora promised ten and got there.

[Transition to s17]

---

## s17 — Mobileye + KamAZ · 2 min

Alongside Aurora — two other highway programs.

**Mobileye** — spun off from Intel in 2022, public on NASDAQ. **SuperVision** — a camera-only stack, about three hundred thousand consumer vehicles by 2025. **Chauffeur** — the next level, L3 eyes-off, on premium European models: Polestar 4, Audi Q6 e-tron, Volkswagen Touareg.

A different business model than Aurora's. Aurora — ten L4 trucks on one route. Mobileye — a million L3 passenger cars.

**The Russian context.** The KamAZ-54901 with the Cognitive Pilot stack has operated on the M-11 "Neva" since June 2023. By the end of 2024 — forty-three units in total, about ten of them in commercial operation. The 2025 plan — a hundred units, expansion onto the M-12 and the TsKAD.

The Russian model is a state pilot under an experimental legal regime. The M-11 is a specially designated highway. The Russian survivor pattern: not the most technically advanced, but crawl-walk-run, state support, no overpromise.

Cognitive Pilot also makes autonomous combines — five hundred ninety thousand tons of grain over a hundred thirty thousand hectares. A different environment — the field — but the same logic of a controlled environment plus crawl-walk-run.

[Transition to s18]

---

## s18 — AV-bankruptcy timeline · 3 min

Now the heaviest part. Five points on one timeline.

**March 2020 — Starsky Robotics.** The first wave of casualties, about twenty million burned. Founder Stefan Seltz-Axmacher writes an honest post-mortem — we'll come back to it in a few slides.

**October 2022 — Argo AI.** The biggest failure. Seven billion burned over five years: Ford more than five, VW two point six. On October 26, 2022, Ford announced the wind-down, more than two thousand employees laid off. **The lesson.** Even when two OEMs with practically infinite capital simultaneously decide to wind down — the project falls apart instantly.

**March 2023 — Embark Trucks.** Sixteen months from a SPAC IPO with a target capitalization of five point one six billion, to bankruptcy. A canonical SPAC collapse.

**2023 — Waymo Via.** Alphabet shut down its own freight division. If even Alphabet couldn't find a profitable model — a structural signal for the whole industry.

**January 2024 — TuSimple.** Delisting from Nasdaq, transfer of assets to Chinese structures, more than ninety-one percent of shareholder value lost.

The common pattern. Capital intensity without revenue. One to seven billion burned before the first commercial dollar. The SPAC bubble. The sim-to-real gap. Carriers wanted dedicated lanes plus a safety operator, not full autonomy.

[Transition to s19]

---

## s19 — Cumulative $20B+ · 2 min

The aggregate picture. Argo — seven billion. Cruise — ten. TuSimple — about a billion plus the IPO. Embark — three hundred million. Starsky — about two hundred.

**More than twenty billion dollars total**, just on the ones that didn't survive, from 2017 to 2024. Broaden the scope — up to fifty billion.

Compare with lecture eleven: there, ninety-five percent of GenAI pilots never reach production, the median pilot — tens or hundreds of thousands of dollars. In autonomous transport, a failure is a company that burned one to ten billion. The AV industry is thousands of times more expensive per single failure.

Of the thirty-plus serious AV startups of 2015-2020, three or four survived. This slide isn't an argument against AVs as such — survivors work, there are just fewer of them than it seemed in 2018-2020.

[Transition to s20]

---

## s20 — Survivor consolidation · 2 min

Of the thirty-plus — three or four survived. Who, and why?

**Waymo** — Alphabet's patient capital, crawl-walk-run, Sun-Belt-only ODD. **Aurora** — one route, ten vehicles. **Mobileye** — doesn't do L4 robotaxi at all, a narrow bet, narrow survivability. **Apollo Go** — a Baidu subsidiary, patient capital, the Chinese market.

What's common? First — a patient-capital parent, willing to wait ten to fifteen years; Argo didn't have one. Second — ODD discipline. Third — the absence of overpromise. Fourth — respect for the regulator.

Remember these four traits — this is the survivor pattern, the sole carrier of the **ten-to-one** ratio in this lecture, and we'll see the same pattern again in section three.

[Transition to s21]

---

## s21 — Trucker shortage false framing · 2 min

You'll often hear the argument: "driverless trucks will solve the trucker shortage." Let's work through the arithmetic together.

**The ATA figures.** The peak shortage — **seventy-eight thousand drivers in 2022**. About sixty thousand for 2023.

**Aurora's fleet on commercial routes** — about ten vehicles.

[pause, slowly]

Seventy-eight thousand shortage. Ten vehicles. **The math doesn't work.**

What actually works against the shortage? Recruiting policy, programs for foreign drivers, retraining, wages, working conditions.

**The lesson for the engineer.** When a vendor uses a macro argument like "we'll solve the labor shortage" — check the arithmetic. If the deployment doesn't scale to the size of the problem — that's marketing, not engineering.

[Transition to s22]

---

## s22 — Starsky sim-to-real · 1.5 min

Before we move to the city — one quote.

March 2020. Stefan Seltz-Axmacher, founder of Starsky Robotics, writes the essay "The End of Starsky Robotics." Verbatim:

[slowly, as if reading]

**"Supervised machine learning doesn't live up to the hype. The sim-to-real gap has very real limits."**

[pause]

The first person in the industry to openly admit: ML doesn't do what was promised. Not a journalist — the founder and CEO of the company that shut down.

When you read optimistic forecasts about autonomous driving — come back to this quote. Seltz-Axmacher wrote it in March 2020 and predicted everything that would happen to Argo, Embark, TuSimple in 2022-2024. This essay is required reading for every AV engineer.

[Transition to s23]

---

## s23 — Closing section 2: cumulative map · 1.5 min

Closing out section two with a cumulative map. Level one closed at the last closing, park — a million. Level two closes now: the semi-structured highway, park — about **ten** Aurora trucks. A hundred-thousandfold difference from level one.

Four causes AV-trucking startups recurrently break on. First — capital intensity without revenue: if revenue is less than five percent of burned capital, that's a flag. Second — regulatory uncertainty: how many crash reports, what's in the investigation pipeline? Third — SPAC collapse: a pre-revenue merger without five years of history — don't invest. Fourth — the sim-to-real gap: only simulation without public roads — a red flag.

The survivors apply crawl-walk-run against all four causes.

The section's verdict: the environment is semi-structured, discipline wins, not technology. The park at this level remains five orders of magnitude smaller than the warehouse's.

Next — section three, the city and the last mile, where the cost of error is no longer a truck's cargo, but a pedestrian's life.

[Transition to s24]

---

## s24 — Section 3 divider · 0.5 min

**Section three of five.** The urban street of robotaxis and the last mile.

Another step up. Pedestrians, cyclists, emergence. The cost of error — a pedestrian's life. Before we look at Waymo — classical taxi dispatching, long before AVs. And here — the most expensive failure in robotaxi history.

[Transition to s25]

---

## s25 — Waymo survivor · 3 min

Before we look at Waymo itself — classical taxi and delivery dispatching. **Zone dispatch**: a taxi fleet distributes vehicles by zone, a dispatcher assigns the nearest one. **Fixed-route vans**: schedules and fixed stops — predictability instead of flexibility. **Courier networks**: a dispatcher plus radio. All three are not AI, just operational logistics. This is the classical foundation on which Waymo builds its stack.

Waymo — the canonical robotaxi survivor. The numbers as of March 2026: five hundred thousand paid rides per week, **three thousand sixty-seven fifth-generation vehicles** — the third number of our triple — more than ten cities: Phoenix, San Francisco, Los Angeles, Austin, Atlanta, Miami, Dallas, Houston, San Antonio, Orlando. A tenfold growth over nineteen months.

The choice of cities — a deliberate Sun-Belt ODD: no snow, no ice. This is an engineering decision about the boundaries of ODD, not chance.

Waymo's stack — full-sensor, no compromises: HD map, lidar, cameras, radar, remote operators — not driving, but assistance in edge cases. And a formal safety case — a regulatorily auditable document.

What Waymo doesn't publish — profitability per ride. Any skeptic assumes it's "still negative."

Waymo's survivor pattern — crawl-walk-run, Alphabet's patient capital, a narrow ODD, no overpromise. This isn't algorithmic superiority. Cruise used a similar stack but violated ODD discipline and went bankrupt — more on that in a few slides.

[Transition to s26]

---

## s26 — China robotaxi · 2 min

Alongside Waymo — three major players in China.

**Apollo Go (Baidu).** The leader by absolute volume: two hundred forty million autonomous kilometers globally, more than seventeen million orders across twenty-two cities.

**Pony.ai.** Three hundred seventh-generation vehicles, the goal — a thousand by the end of 2025. The only one with a license in all four tier-one cities: Beijing, Shanghai, Guangzhou, Shenzhen. More on the next slide.

**WeRide.** Public on Nasdaq. Revenue up seven hundred sixty-one percent year over year.

Goldman Sachs forecasts the Chinese robotaxi market at forty-seven billion dollars by 2035 — a seven-hundred-fold growth, bull-case, treat it skeptically.

By 2026 the industry had split into two non-overlapping markets: the Western and the Chinese. A geopolitical feature worth considering in career planning.

[Transition to s27]

---

## s27 — Pony.ai unit economics · 2 min

One detail the press often gets confused about.

**In November 2025, in Guangzhou** — the **first city** — Pony.ai reached positive operating profit per vehicle for the first time. The first publicly confirmed case of positive unit economics in the entire robotaxi industry.

**In February 2026, in Shenzhen** — the **second city** — a repeat of the pattern. Three hundred thirty-eight yuan of daily net revenue per vehicle, twenty-three orders a day.

[pause, slowly]

Remember the sequence. **Guangzhou first. Shenzhen second.** Not the other way around.

What these numbers mean — unit economics per vehicle turned positive in individual cities. What they don't mean — that Pony.ai as a company is profitable: R&D and marketing aren't covered by two cities.

The lesson. Always demand unit economics per vehicle. "Total revenue growth" is a red flag.

[Transition to s28]

---

## s28 — Tesla Robotaxi Austin · 2.5 min

Tesla Robotaxi — Elon Musk's philosophical bet on a vision-only stack, without lidar and without an HD map.

June 22, 2025 — the start in Austin. About ten Model Y vehicles. By mid-2026 — about **eight hundred thousand paid miles**, **fourteen crashes** over eight months.

The main question — can this statistic be compared with Waymo? The answer — **no, methodologically it can't.**

[slowly]

Tesla's fleet in Austin is more than **three hundred times** smaller than Waymo's — about ten vehicles against three thousand sixty-seven. A correct comparison needs mileage on the same basis. Fourteen incidents over eight hundred thousand miles — a wide confidence interval. You can't categorically conclude "safer or less safe."

**The lesson** — anti-confirmation-bias. Crashes per million miles is the right metric; the absolute number is deceptive.

Tesla may turn out to be right in the long run. But for today the statistical evidence is insufficient, and the engineer must keep the question open.

[Transition to s29]

---

## s29 — Level 4: Starship — the last mile on the sidewalk · 1.8 min

Level four of the environment ladder — the last mile. The sidewalk instead of the roadway. I'm giving it its own full grounding, not a slide merged with aerial delivery — the sidewalk and the air are different environments with different failure physics.

Classically this task was solved by a courier on foot or by bike — a person who resolves conflicts with pedestrians and curbs themselves.

**Starship Technologies** — the dominant player: more than nine million autonomous deliveries, more than two thousand seven hundred robots, more than two hundred seventy locations across seven countries, sixty-five university campuses in the US. A campus is a bounded territory with known infrastructure; in a dense city the same model doesn't scale — snow, vandalism, handing off a package without a human is impossible.

**Coco Robotics** alongside it — more than a thousand robots in Los Angeles, expanding to Dallas, Miami, Helsinki, Chicago.

The stage's decision was delivery within a narrow pedestrian niche, not "a million drones across the city," as was promised in 2018-2020 — and that call was right. But the campus itself, as the choice of niche, didn't hold up: in June 2026 Starship announced its exit from US university campuses, shifting more than twelve hundred robots to grocery delivery; the service isn't ending abruptly — it runs through the end of the 2026/27 admissions cycle. The lesson — a niche gets reassessed throughout a product's whole life, not just once.

[Transition to s30]

---

## s30 — Level 4: Zipline — the last mile in the air · 1.5 min

Level four is built differently in the air. Zipline is the most impressive last-mile story, but the environment and the regulator here are quite different from Starship's.

Classically this was solved by motorbike on a bad road, with hours of delay. Zipline: a hundred million autonomous miles, two million commercial deliveries, **twenty-two million vaccine doses in Africa** cumulatively.

Where it works — medical delivery in Africa: an emotional pull, a narrow ODD, regulatory openness. Failure physics are different than on the sidewalk: weather and battery, not a curb. The regulator is different too: FAA Part 107 tightly restricts flights over a US city, while African regulation is open to medical missions.

**Nuro — a pivot, not a continuation of the category.** Until 2024 — B2C delivery in the US, then an exit from that market and a pivot to licensing the stack to OEMs: the unit economics didn't pay off even for a well-funded startup.

Urban US isn't blocked by the technology — it works in Africa. It's blocked by regulation. The stage's decision — a narrow medical air corridor, not "a million drones over the city."

[Transition to s31]

---

## s31 — Cruise: the event · 2 min

The Cruise GM exit is the main case of section three, and we'll work through it in two slides: first the event itself, then its price. This isn't a "centerpiece case" more important than the others — the analysis is just longer than its two neighbors.

In 2016, GM bought Cruise — five hundred eighty-one million dollars at deal close, plus payments for hitting milestones on top. From 2018 to 2022 — ODD growth from Phoenix to several cities.

**On October 2, 2023**, in San Francisco, a pedestrian was crossing on a green light. A Lexus under human control — not Cruise — ran the red, hit her, and threw her under the Cruise robotaxi.

Cruise registered the collision. But instead of stopping immediately, it performed an evasive maneuver — a parallel park to the curb — and dragged the victim about twenty feet.

[pause]

This was a technical failure: the Observe stack saw the pedestrian, but the Decide logic produced "pull over" — catastrophic specifically in the context of "a person under the vehicle." A failure of the second stage of the OODA loop from lecture nine.

**On October 24**, the DMV revoked the license. Importantly: not for the incident itself. Cruise provided partial video that cut off before the maneuver. This is the "misrepresentation" the DMV cited as the cause.

Cruise could have survived the incident itself. The cover-up it could not survive. What that cost — on the next slide.

[Transition to s32]

---

## s32 — Cruise: the price · 2 min

The price of the Cruise GM exit — **more than ten billion** in operating losses over eight years, **less than five hundred million** in revenue over its entire history. For every dollar of revenue, twenty dollars of capital burned.

Four levels of failure that this case brings together in one place.

**Technical** — the failure of the second OODA stage, covered on the previous slide.

**Business model** — capital intensity without revenue, a twenty-to-one ratio.

**Regulatory and trust** — the DMV revoked the license for the cover-up, not for the incident itself.

**Cultural** — the GM-Cruise hybrid culture: hardware OEM versus software platform. This is a callback to lecture eleven's GE Predix, now recurring in transport.

[pause]

**The lesson.** This isn't "one incident destroyed Cruise" — it's an incident plus a breach of trust with the regulator. Transparency with the regulator isn't a PR question, it's a question of the company's survival. One dragging incident plus a trust violation kill a billion-dollar program.

Survivor pattern versus Cruise pattern: Waymo does crawl-walk-run, Cruise did rapid ODD expansion for an IPO timeline. This is a lesson in engineering ethics, not an algorithmic error.

[Transition to s33]

---

## s33 — Uber Tempe 2018: 5.6 seconds · 2.5 min

[quietly, seriously]

I'll start this slide not with the chronology, but with the number that decides everything.

**Five point six seconds** — that's how long it took from the moment Uber's camera detected the pedestrian to impact. Perception worked. But the classifier failed: the object wasn't recognized as a pedestrian, because Elaine Herzberg was crossing with a bicycle outside a crosswalk — out-of-distribution for the training data.

And crucially — the factory automatic emergency braking on the Volvo XC90 had been disabled **deliberately**, to avoid conflicting interventions with Uber's own stack. So when Uber's stack failed the classification, the factory brake didn't fire either.

Now — the facts around this number. On March 18, 2018, around ten at night, in Tempe, Arizona, Elaine Herzberg, forty-nine, was killed. Impact speed — about forty miles per hour. The backup driver was watching Hulu, not watching the road; in 2023 she pleaded guilty, three years of probation.

NTSB's report states: deactivating the AEB increased the risks, and Uber's inadequate safety culture was named as a factor.

Four lessons. ODD is critical. Never disable factory safety systems. A safety operator's attention is unreliable — people lose vigilance within ten to fifteen minutes. Safety culture matters more than algorithms.

This case became the foundation for the NHTSA Standing General Order on Crash Reporting.

[Transition to s34]

---

## s34 — Tesla Autopilot NHTSA · 2.5 min

Tesla Autopilot — the largest-scale safety story in AVs. By October 2025 — in the NHTSA database, **sixty-five reports, fifty-four confirmed fatalities**.

**Investigation EA22002** identified **thirteen fatal crashes with a pattern of foreseeable misuse**. If a designer could have foreseen a way the product would be used, that's a structural design problem, not the user's fault. The pattern: drivers use Autopilot to sleep, to read, to do non-driving tasks.

The 2024 expansion — crashes in reduced visibility, sun glare, parked emergency vehicles. A new 2025 investigation — covering roughly two million nine hundred thousand Teslas.

Four lessons. **Naming matters** — "Autopilot" invites overtrust, when in reality it's L2 ADAS. **Driver monitoring is mandatory.** **Edge cases in perception** — distribution shift in real-world conditions. **Vision-only without an HD map** is still a research stage for L4.

**The lesson.** When Tesla publishes "Autopilot is safer than a driver" — check the denominator. Tesla compares a mile on Autopilot with human fatalities across all miles, not comparable highway miles. An apples-to-oranges comparison.

[Transition to s35]

---

## s35 — Closing section 3: cumulative map · 1.5 min

Closing out section three with a cumulative map. Three levels filled in: warehouse — park a million, highway — park about ten, city robotaxi — park **three thousand sixty-seven**. The fourth level, the last mile, I'm marking separately, not as a continuation of the ladder: it's a narrow niche by design, sidewalk and air with different failure physics.

Four lessons that sum up Cruise, Uber Tempe, and Tesla from this section. **ODD discipline is critical** — Cruise. **Driver monitoring is mandatory** — Tesla, thirteen crashes with foreseeable misuse. **Naming matters** — "Autopilot" invites over-reliance. **Hardware doesn't equal a platform** — Cruise, GE Predix, a recurring pattern.

The section's verdict: ODD discipline decides survival, not the sensor stack — Cruise and Waymo used similar sensors but different discipline.

Next — section four, where the cost of error grows one last time: twelve percent of world trade, and where the tool is clearly no longer ML.

[Transition to s36]

---

## s36 — Section 4 divider · 0.5 min

**Section four of five.** The black swan and the decision framework.

The topmost step. The cost of error — twelve percent of world trade. Here AI is blind by definition. And here — the most important payoff of the lecture.

[Transition to s37]

---

## s37 — Grounding: how exceptions were handled classically · 1.5 min

Before we look at the Houthis, Ever Given, and COVID — let's work through the stage itself: what happens when an event falls outside anything any model was trained on.

The stage's data — a signal that the situation has fallen outside the expected distribution. The question — reroute the cargo, hold the shipment, or escalate the decision to a level that has the authority.

Three classical methods. **A human dispatcher with manual override authority** — exception teams at Maersk, FedEx, UPS handle rerouting in real time. **Scenario planning** — Shell-style, a methodology, not software: a ready-made scenario for "what if the strait closes." **OR with manual recalibration** — the same VRP solvers, but with input from a human, not derived automatically from history.

The model doesn't work here by definition: it's a compressed description of the distribution it saw data from, and a black swan is, by definition, what wasn't in that distribution.

The stage's decision — reroute, hold, escalate. Clearly not ML. The environment-structure ladder ends here — not at a lower step, but with a turn sideways.

[Transition to s38]

---

## s38 — The Houthis in the Red Sea · 3 min

The Houthis in the Red Sea — the canonical black swan for 2020s logistics.

The Houthis began attacking container ships at the end of November 2023. **By February 2024, over two months, container traffic through the Red Sea fell by ninety percent.**

The numbers. Daily transit — four million metric tons before the crisis, one point seven after. About fifteen percent of world maritime trade passed through the Red Sea, thirty percent of global container traffic. Rerouting around the Cape of Good Hope — plus thirty percent transit time. J.P. Morgan estimated a nine percent reduction in effective global container capacity.

**What happened technically.** Demand-forecasting models trained on 2018-2023 had no signal about the Houthi attacks at all. This isn't a poorly trained model — it's a complete distribution shift. The model learned on a distribution that ceased to exist.

Just-in-time chains broke. Companies with minimal inventory found themselves in shortage.

**What didn't work** — ML demand forecasting, entirely out-of-distribution; optimization solvers with no data on the new transit times.

**What worked** — human dispatchers in the exception teams at Maersk, MSC, CMA CGM, Hapag-Lloyd. The real rerouting decisions were made by people, not models. Scenario planning with pre-built scenarios let companies respond quickly.

[pause]

**The main pedagogical point.** ML is by definition blind to out-of-distribution events. This is a structural feature of any supervised ML. At level five, the right tools are human dispatchers, scenario planning, OR. Not ML.

[Transition to s39]

---

## s39 — Suez Ever Given · 2 min

Ever Given — the second canonical example. March 2021. A container ship the size of the Empire State Building **blocked the Suez Canal for six days**.

**Twelve percent of world trade** passes through Suez. **Nine point six billion dollars of cargo** held up.

The main point. **AI had no role at all.**

What happened — physics plus pilot error: a strong crosswind, a high load, a large sail area, running aground. What unblocked it — dredging, tugboats, high water. Engineering, not AI.

When a vendor says "our AI would have helped prevent Suez" — ask how. Meteorological services already forecast wind. Pilot-vessel coordination is communication. Load analysis is statics.

**Sometimes the right answer isn't AI. Sometimes the right answer is better engineering.** When the task is physical, the tool is physical. ML occupies a narrow category of tasks, where data exists, the distribution is stationary, ROI is measurable.

[Transition to s40]

---

## s40 — COVID 2020 · 2 min

The third black swan — COVID 2020, three phases.

**March-April 2020 — the initial shock.** Lockdowns Wuhan-Italy-Spain-US within six weeks. Demand for toilet paper, masks — up ten to twenty times. Demand for airline tickets — down eighty to ninety percent.

**2020-2021 — chaos.** In Long Beach alone — a hundred nine ships waiting by October 2021. Container rates — up five to ten times. Just-in-time chains broke.

**2022 onward — recalibration.** Buffer inventory, multi-sourcing, production closer to the market — "just-in-case" instead of "just-in-time."

**ML demand forecasting failed completely.** Models saw the stationary distribution of 2015-2019; March 2020 went beyond any prior signal.

What saved the day — human exception teams, manual rerouting, scenario planning based on post-SARS playbooks.

**Lesson.** Just-in-time plus ML is optimal in-distribution, fragile at black swans. Resilience requires redundancy, and management must consciously invest in it.

[Transition to s41]

---

## s41 — Trucker shortage: a structural problem · 1.5 min

The same number we've already heard today — **seventy-eight thousand** drivers at the 2022 peak shortage — serves a different purpose here: not illustrating faulty AV math, but examining the real causes.

Four structural causes. An aging workforce — the average age is about forty-six. Pay structure — paid per mile, not per hour, the effective rate is often below minimum wage. Lifestyle — weeks away from home. The cost of CDL training — three to seven thousand dollars, the payoff isn't obvious.

**What works.** Policy, programs for foreign drivers, retraining, wages, working conditions.

**What doesn't solve it.** AV deployments as of 2026 — Aurora, about ten vehicles. By the end of the decade — maybe a few thousand. But seventy-eight thousand — no.

**Lesson.** When a vendor uses a macro argument like "we'll solve the labor shortage" — check the arithmetic. The right answer is not to buy the AV stack, the right answer is policy-level measures.

[Transition to s42]

---

## s42 — Decision framework · 3 min

**The central payoff of the lecture.** We've arrived at the seven criteria — AI or not AI. Five structural predictors plus two anti-hype filters.

[slowly, clearly]

**First. Is the environment controlled?** Warehouse, port, rails — yes, level one. Teaching case — Symbotic.

**Second. Is the task a cleanly stated optimization?** If yes — operations research is better, cheaper, more explainable. Teaching case — **UPS ORION**.

**Third. Is demand stationary?** If yes — EOQ, safety stock, ABC analysis. Teaching case — the fragility of just-in-time during COVID.

**Fourth. Is it safety-critical with a regulatory audit?** If yes — a rule-based approach plus a human in the loop. Teaching case — **Uber Tempe**.

**Fifth. Is the event in-distribution?** If no — a human dispatcher plus scenario planning, not ML. Teaching case — **the Houthis**.

**Sixth. A track record of six months or more?** The first anti-hype filter. Teaching case — **Embark** and the whole class of SPAC bankruptcies.

**Seventh. Is a baseline explicitly stated?** The second anti-hype filter. Teaching case — the false math of the trucker shortage.

[pause]

**This is not "always AI" or "never AI."** A framework that breaks the workload into categories and, for each, decides on the right tool. The main payoff of lecture thirteen. Take it with you.

[Transition to s43]

---

## s43 — Alternative toolkit · 2.5 min

The alternative toolkit. Six classes of tools as alternatives to AI.

**First — operations research.** Gurobi, CPLEX, Google OR-Tools. UPS ORION — the canonical proof.

**Second — classical inventory.** EOQ, safety stock, ABC analysis, 1913-era formulas.

**Third — scenario planning.** Not software — a methodology. Shell, since the 1970s.

**Fourth — rule-based vision.** OpenCV, HALCON, Cognex. Bottle inspection at a brewery — the example from lecture eleven.

**Fifth — hybrid vision plus signal processing.** Container damage inspection.

**Sixth — human-in-the-loop.** Regulatory audits and emergency events. Maersk exception teams — HITL in action.

**The main point.** A logistics engineer who knows only AI is an incomplete engineer. AI is one of six.

Lesson. When you start a job — the first bet is on classical tools. If they don't work — then add ML, not the other way around. The lecture's second main payoff.

[Transition to s44]

---

## s44 — Q&A · 1 min

This is a clean question-and-answer slide. The seven practical vendor questions come on the next slide separately, so the live dialogue doesn't get mixed up with the take-home checklist.

I'm ready to take your questions on any part of the lecture — the environment ladder, the specific cases, the seven decision criteria.

[Q&A pause — 2-3 minutes]

[Transition to s45]

---

## s45 — Seven questions for tomorrow's vendor · 2 min

A practical pocket tool — seven questions you'll ask any logistics AI vendor.

**First.** What's the comparison against an OR baseline? No comparison — a red flag.

**Second.** What's your ODD, and how is expansion validated? The Cruise dragging incident — a failure of ODD discipline specifically.

**Third.** What's your driver-monitoring stack? Tesla's EA22002 — thirteen crashes with foreseeable misuse.

**Fourth.** What's the ratio of simulation kilometers to road kilometers? Starsky's sim-to-real gap — the main cause of its failure.

**Fifth.** What's the error rate on seasonal shifts? Black Friday changes the catalog.

**Sixth.** What certifications? FDA, ATEX, ISO 26262, NHTSA SGO.

**Seventh.** What's the unit economics per vehicle? Pony.ai — the first with positive profit per vehicle.

These seven questions complement the seven-criteria framework: the criteria tell you which class of tool you need; the questions tell you how to check a vendor against that class. Carry them with you.

[Transition to s46]

---

## s46 — The throughline count · 1.5 min

The fifth and final section — let's count one more number together.

**Seventeen cases out of thirty-one.** This lecture's registry of case studies holds thirty-one cases with a measurable claim, and in seventeen of them at least one such claim lacks a baseline in the same unit.

Examples from this very lecture. Symbotic — a backlog of more than five billion, but the cost of a comparable classical fulfillment center is never named. UPS ORION saves three to four hundred million a year, but the routing baseline before ORION was never disclosed.

The absence of a baseline is a feature of the vendor-case genre, not a flaw of individual authors. And honestly: this lecture's own material went through the same count, and the finding doesn't spare its own cases.

Next to this count — the one that opened the lecture: three parks, a thousandfold difference. The two lines converge on one formula: for every number, ask for the baseline, the denominator, and the currency it was counted in.

[Transition to s47]

---

## s47 — Closing: three pictures, the answer by name + bridge to Lecture 14 · 1.5 min

[shift to a closing tone]

Let's return to the three pictures we started with — the answer by name.

**Cruise went bankrupt** — not because the technology was worse: it violated ODD discipline and transparency with the regulator. Ten billion dollars ended within weeks after the cover-up.

**Waymo survived** — crawl-walk-run, a narrow ODD, Alphabet's patient capital. Five hundred thousand rides a week is the result of discipline, not superiority.

**Tesla Austin is only just beginning** — its fleet is three hundred times smaller than Waymo's. It's too early to draw conclusions.

[slowly]

Recap: warehouse — a million; highway — ORION, about ten; city robotaxi — three thousand sixty-seven; last mile — Starship and Zipline apart; the emergency — ML blind by definition.

**In what environment do you work — and what follows from that for your AI stack?** The answer: not in the technology's release date, but in the structure of the environment.

**The bridge to lecture fourteen.** Tomorrow — telecommunications, a different environment. The skill carries over: the seven AI/not-AI criteria work anywhere there's an environment, a task, demand, and a baseline.

The environment changes. Critical judgment is the same skill. Thank you.

---

## After the Lecture (for the lecturer)

### Q&A — what might come up

- **On Tesla** — why isn't vision-only proven? Answer — statistical volume, not philosophy. Tesla may turn out to be right, but not on eight hundred thousand miles.
- **On Russia** — what should a graduate do? Answer — Cognitive Pilot, autonomous KamAZ, Sber logistics, Wildberries, Delovye Linii. A master's in AI or operations research.
- **On OR vs. ML** — where's the boundary? Answer — well-defined optimization → OR. Pattern recognition plus big data plus non-stationarity → ML. Most tasks fall in the first category; most vendors sell the second.
- **On black swans** — how do you prepare? Scenario planning plus redundancy plus exception teams. Not ML.

### Next steps

- Announce the next lecture (telecommunications).
- For students — read NTSB HAR-19/03 (Uber Tempe) and the Seltz-Axmacher essay before the seminar.
- Seminar tasks — three cases: an AV-trucking pilot checklist, a Cruise root-cause analysis (accounting for the two-slide split — event and price), an ML routing vendor evaluation.
