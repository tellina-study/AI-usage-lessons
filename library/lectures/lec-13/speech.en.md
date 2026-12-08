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
derived_from: [chapter.md, chapter-part2.md, chapter-part3.md, chapter-part4.md, chapter-part5.md, deck.yaml, slides/*]
keystone_axis: "The measured park triple (1,000,000 warehouse robots / 20+ Aurora, Q3 2026 / 3,791 Waymo, NHTSA May 2026) — a five-order-of-magnitude spread explained by environment structure, not technology release date"
pacing_target: "97.8 minutes by summing the `· N min` labels across 52 speech sections (the former 88.3 was counted over 48 slides; the 2026-12-08 round added s29a, s30a, s38a and s12a — the last at 2.5 min). NOTE: summing `deck.yaml` yields 95.3, because its s12a entry carries no duration_min — the 2.5-min discrepancy is known and is to be fixed in deck.yaml, not here. Fitting the 90-minute slot (Lecture 7 precedent) is NOT confirmed. Independent measurement 2026-12-08: 14,551 words of spoken text against a 95.3-min sum = 152.7 words/min versus the course norm of 95–110; with the s12a section that is ≈15,055 words over 97.8 min. A comfortable 97.8 minutes holds 9,291–10,758 words, i.e. an overrun of 1.40–1.62×. The decision to cut content rests with the course owner; nothing was cut in this round. presentation-designer's cut-order is cancelled (measured on the RU text; EN delivery pace may differ)"
strict_in_share: ">50% (failure cases + criteria + alternatives distributed across §1-§4)"
bridge_phrases: "4 dividers — each 'Section N of five'; soft bridge to Lecture 14"
slides_covered: [s01..s12, s12a, s13..s28, s28a, s29, s29a, s30, s30a, s31..s38, s38a, s39..s47]  # all 52 deck slides covered
notes: "Full rebuild to match deck.yaml v2 (issue #363, rework/architecture.md) — 52 slides instead of 41: keystone reform (cumulative map instead of the full ladder), 2 new groundings (s07, s37), 4 splits (s28/s28a, s29/s30, s31/s32, s44/s45), 3 cumulative closing maps replacing failure matrices (s13, s23, s35), a new throughline-count slide (s46); extra round 2026-12-08 — four sheets: s12a (BELAZ, speech section written 2026-12-08, 2.5 min), s29a, s30a, s38a. Direct translation of the RU speech.md rewrite — same structure, timings, and numbers."
---

# Lecture 13. AI in Logistics and Transportation — Lecturer's Speech

**Duration:** 97.8 minutes by summing the section labels (52 slides) — target slot 90 minutes (Lecture 7 precedent). The slot is already exceeded on the label sum alone, and by the spoken-pace measurement the overrun is 1.40–1.62× (see `pacing_target`). The decision to cut rests with the course owner.
**Slides:** 52 (41 content + 4 dividers + cover + lecture-map + glossary + keystone + Q&A pair + closing hero).
**Source of truth:** chapter v2 (3 parts) + `deck.yaml` v2-deckkit-rebuild + `slides/*.md` (52 files).

---

## Lecturer's Preparation (before the lecture)

### What to keep in mind

The main idea is no longer "a five-level ladder, revealed all at once" but **a spread across three numbers that the lecture explains as it goes**: a million warehouse robots, more than twenty Aurora trucks, three thousand seven hundred ninety-one Waymo vehicles. The keystone (s05) does not reveal the ladder — it poses the question. The full ladder only comes together at the close of each section through a cumulative map (s13, s23, s35), converging at s46-s47.

The tone is "trust but verify." More than half the content is about failures. Cruise is now split across two slides (s31 the event, s32 the price) without the "centerpiece case" framing — it is no more important than Uber Tempe or the Houthis. Uber Tempe (s33) opens with the number 5.6 seconds, not with the chronology — a deliberate rhythm break. UPS ORION (s15) and the decision framework (s42) are the main anti-hype moments.

### What to verify the day of

- Waymo press: `https://waymo.com/press/` — rides per week and fleet size.
- NHTSA SGO: `https://www.nhtsa.gov/laws-regulations/standing-general-order-crash-reporting` — confirmed Tesla fatalities.
- Pony.ai 6-K: `https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=PONY` — Guangzhou first, Shenzhen second.
- Aurora press: `https://aurora.tech/news/` — route status and fleet size.
- KamAZ press: `https://kamaz.ru/press/` — unit count on the M-11, expansion onto the M-12.
- Tesla Robotaxi tracker: `https://nationaltoday.com/us/tx/austin/news/` — crash count and miles driven.
- Read slides 1, 5, 15, 16, 18, 31-32, 38, 38a, 42 aloud with a stopwatch — s16 and s38a grew in this revision.

### 30 minutes before

Projector. Presentation in presenter mode. Bottle of water. Phone on silent.

### If something goes wrong

- Data has changed — say so verbally, don't argue with the slide.
- Projector fails — printed key slides (1, 5, 15, 31-32, 38, 38a, 42). The UNCTAD map from s38a must be printed in colour: in black and white the arc around Africa is indistinguishable from the Suez thread, and the slide loses its point.
- Q&A drifts into marketing — gently steer back: "let's look at this from the engineering side."

---

## s01 — Hook · Three pictures side by side · 3 min

Hello. Before we say the first word about AI in logistics — look here.

[pause 3 seconds]

Three business-press headlines over eighteen months. Three pictures that are changing our understanding of where autonomous transportation systems work, and where they don't.

[pointing at the left panel]

**December 2024.** General Motors shuts down Cruise after eight years of investment. Ten billion dollars in operating losses. Less than five hundred million in revenue over its entire history. For every dollar of revenue — twenty dollars of burned capital. The cause — a single incident on October 2, 2023, in San Francisco.

[center panel]

**2026.** Waymo. Five hundred thousand paid rides per week as of March. Three thousand seven hundred ninety-one vehicles — per the NHTSA disclosure of May 6, against three thousand sixty-seven on the same form for December 2025. Fifteen metropolitan areas and six airports by December. And yet the company does not publicly report profitability per ride. The "four thousand and more vehicles" that circulated in the press I will not quote: it is a retelling citing anonymous sources, and Waymo itself declined to comment.

[right panel]

**February 2026.** Tesla Robotaxi in Austin. Launched June 22, 2025. Fourteen crashes — that is the count as of the NHTSA disclosure of February 17, 2026, and I am not deriving a rate from it here: Tesla does not publish mileage as of that same date. Its mileage comes in its own units and on its own dates: six hundred ten thousand paid miles at the end of 2025, one million seven hundred thousand at the end of March 2026, three million one hundred thousand over the period from January 22 to October 18, 2026 — and that is already a third unit of account. The first public statistics for a vision-only stack, without lidar and without an HD map — a high-definition map.

[pause, lower your voice]

Three pictures pose one question.

**Why did Waymo survive, Cruise go bankrupt, and Tesla is only just beginning?**

[pause 2 seconds]

If it were only about technology — Waymo's and Cruise's stacks were comparable, and that is one of the few pairs in this industry where the architecture is disclosed on both sides. If it were only about capital — Cruise had GM's ten billion, Waymo had Alphabet's practically infinite capital. If it were only about regulation — both operated in the same cities under the same DMV.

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

## s05 — Keystone: three parks, a fifty-thousandfold difference · 2 min

Here are three numbers I'll start with, and I deliberately won't explain them right now.

[pointing at the blocks]

First — more than a million warehouse robots in the Amazon Robotics network, summer 2025. Second — more than twenty driverless Aurora trucks, the third quarter of 2026. Third — three thousand seven hundred ninety-one Waymo vehicles, per the NHTSA disclosure of May 6, 2026.

[pause]

The same investment horizon, the same level of technology — and a five-order-of-magnitude spread in deployment scale. A million versus twenty.

I'm deliberately leaving this spread unexplained — the answer to it is tonight's question: in what environment do you work, and what follows from that for your AI stack. The full ladder will come together over sections one through four; we'll return to these numbers at the close.

[lower your voice]

This is where the keystone's second row was supposed to go — my own personal testimony on logistics. I don't have one for this lecture's material, and I won't invent one just to make the slide symmetrical. You're seeing a gap, not a fabrication.

The line to carry into the first section: three parks, a fifty-thousandfold difference — a million warehouse robots against twenty Aurora trucks. It's not about the technology's release date — it's about how structured the environment is.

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

The lesson of Sparrow-to-Vulcan. Vision-only works for typical objects, but soft packaging and transparent bottles need tactile information. Over three years, Amazon took a disciplined path from "vision solves everything" to "we need a tactile sensor." And notice what Vulcan can do: it identifies when an item won't yield to it, and asks a human partner to tag in. Coverage — roughly three quarters of all the types of items the company stores. A refusal the system declares itself is worth more, to an engineer, than a flattering success rate.

And on the same day, 30 June 2025, together with the millionth robot, Amazon announced **DeepFleet**. This is a learned model that coordinates the movement of the entire fleet across the fulfillment network; the claimed effect is a 10% improvement in the fleet's travel time. Amazon itself describes it as an intelligent traffic management system for a city filled with cars.

Let's stop here, because DeepFleet rearranges the verdict of this whole section. Before it, you could say this about the warehouse: the learned part here does recognition, while the control core — inventory accounting, bin addressing, work orders to the crew — stays classical. Fleet coordination is a decision about who goes where. And since 2025, a learned model makes it. So the warehouse has three tiers: recognition has been learned since the early twenties, fleet coordination became learned in twenty-five, execution runs on rules. And immediately, the check for a baseline: the 10% is a percentage of the same fleet's previous travel time; Amazon does not disclose the absolute minutes, so it cannot be verified from outside. We hold it as a vendor claim with a figure and without a denominator.

And we can already compare the parks: a million Amazon robots against twenty-odd Aurora trucks — fifty thousand times more. Against three thousand seven hundred ninety-one Waymo vehicles — two hundred and sixty times more. Autonomy in the controlled environment is already massive. Autonomy on the road is still narrow.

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

But in October 2024 the longshoremen's union went on strike — the ILA, the International Longshoremen's Association. I will give the headcount precisely, because it often gets inflated: union membership is about eighty-five thousand people, while the strike itself was carried out by more than forty-seven thousand workers across thirty-six ports. The main demand — stop further automation of East Coast ports. The potential damage from a prolonged strike — from three point eight to four and a half billion dollars a day; that is J.P. Morgan's estimate from late September 2024, and it is the highest of those published rather than an average. And the baseline straight away, otherwise the figure says nothing: three trillion dollars a year of trade passes through those ports — about eight point two billion a day. So the damage amounts to roughly half of a day's turnover. Remember this move: before arguing about a number, look at what it is being divided by.

**The technology is ready. It's economically advantageous. But labor politics blocks it.**

This is an important lesson: technological readiness doesn't equal adoption. The same technology, different outcomes across continents — in Europe individual countries negotiate with unions in advance. Adoption depends on the environment in the broad sense — not only the physical one, but the social one too.

[Transition to s12]

---

## s12 — KONUX rail + boundaries of level 1 · 2 min

Closing out level one. **KONUX** — predictive maintenance of railway switches on Deutsche Bahn. Here we have a rare case: the vendor disclosed which quantities it measures, and I'll name them, because the architecture shows through them. In the crossing (frog) area — acceleration and displacement. Under train load — vertical displacement, continuously; that's how voids and settlement are found. At the point machine and locking — electric current, pressure, vibration and weather. Separately, the wheel's trajectory through the frog is reconstructed. And the alerts are corrected for weather, temperature and train speed — specifically against false positives.

The training volume is named too: over five hundred million recorded train traces across more than ten countries, thirteen models. The claim is that 90% of service-affecting defects are detected in advance. What is not named is which thirteen models these are. Quantities disclosed, volume disclosed, method closed.

And the baseline on the other side, without which the gain reads inflated: Deutsche Bahn already runs its own diagnostics platform, DIANA, which monitors the point machines of twenty-eight thousand switches. KONUX arrives at an estate where classical diagnostics is already deployed, and the comparison has to be made against that. A mature use case, but adoption is slow — the same pilot purgatory as lecture eleven: the technology works, adoption is limited by the customer's bureaucracy.

Now, three boundaries of level one.

**First. Humanoid hype.** Tesla Optimus, Figure 02, UBTech Walker S1. By 2026 — all at the stage of pilots on tens of units, not production operation. Counterfactual: Amazon Sparrow and Vulcan do millions of picks a day at fifty to a hundred fifty thousand per unit, against a hundred to three hundred thousand for a humanoid. A specialized robot for a specialized task gives a better ROI.

**Second. Capital intensity.** Tens of millions per installation.

**Third. The "lights-out warehouse" myth.** A fully unstaffed warehouse for a broad assortment is a myth. A real broad-SKU warehouse needs a human for edge cases.

[Transition to s12a]

---

## s12a — The quarry: robotic overburden haulage at the Izykhsky open-pit mine · 2.5 min

The rails showed a mature learned layer in the section's most regulated environment. Now we move onto still more closed territory — an open-pit mine — and the finding here comes out with the opposite sign.

Before the case, let us separate two machines whose designations differ by one character. **BELAZ-7513R**, with a Latin R, is a robotic mining haul truck, one hundred thirty to one hundred thirty-six tonnes, a separate series in the factory catalogue. **BELAZ-7513Р**, with a Cyrillic Р, is a liquefied-natural-gas machine, the same one hundred thirty tonnes, with a driver in the cab; fifteen of those ship to the Kuzbass. The trade press transliterated the Cyrillic Р by its look, as a Latin letter, and the resulting designation travelled through reprints as one machine. So the fifteen Kuzbass trucks do not enter a discussion of autonomy. You can tell them apart only by checking the character's code point — a cheap trick, and it pays off.

The stage is called overburden haulage: an excavator in the face strips the rock above the coal seam, and the truck hauls it to the dump. The route is one kilometre three hundred fifty metres, the design speed limit forty-eight kilometres per hour, and no outsiders on the territory. One classical mode here, more than a century old: a driver in the cab, reading the situation with his eyes.

At the Izykhsky open-pit mine in Khakassia two such trucks have been working since twenty twenty-one, fleet numbers one hundred twenty and one hundred twenty-one. And here is the heart of the case. In the summer of twenty twenty-five the robotic section's service engineer said, word for word: the robots are incapable of learning, artificial-intelligence technology has not been built into them, and that is a requirement of industrial safety. Every step of the robot must be described and predictable. A fully specified machine was chosen here deliberately — it can be verified. The regulator demands every step be predictable, and a trained model, whose decision is explained by sample statistics, cannot meet that demand. Four years of development ran through programmers: passing oncoming traffic, crossing intersections, responding to traffic lights — someone wrote every skill by hand.

The hardware, meanwhile, is named in detail: lidars, radars, cameras, high-precision navigation, three onboard computers. The class of method is disclosed in no source — not the model architecture, not what is learned and what runs on rules, not the size of the training set. Remember it that way, without filling the gap by analogy.

The effect has been checked independently exactly once. The paper by Pascoe and co-authors, twenty twenty-two, examined nine hundred ninety-eight safety incidents at a single iron-ore open-pit mine in Western Australia, where autonomous and manual haul trucks worked on the same site: nine hundred sixty-eight incidents per million hours driven for the trucks with drivers, against eight hundred sixty-six for the driverless ones — minus ten and a half percent. Harm to the driver, the most frequent category in the manual operation, all but disappeared in the autonomous one: three cases against one hundred thirty-six. The human was taken out of harm's way, and that is measured. The most frequent incident for an autonomous machine is drifting out of its own assigned lane — forty-four percent of all cases. And the mandatory caveat: the site is Australian, the machines are Komatsu and Caterpillar. Attributing these numbers to BELAZ would mean committing precisely the error for which we have been taking vendors apart all evening.

The conclusion is short. Sixteen years of work produced two working machines — the same two that started at the neighbouring mine. A controlled environment removes almost everything that makes the highway hard, and creates no fleet by itself: the regulator forbids the learned part here, and there is no buyer for a third machine. **A necessary condition, and an insufficient one.**

[Transition to s13]

---

## s13 — Closing section 1: cumulative map · 1.5 min

Closing out section one — we're putting together a short cumulative map. Level one of the environment ladder is closed: the most controlled part of the transport-and-logistics chain, and here AI in 2026 works most maturely. The level's representative — a park of more than **a million** warehouse robots.

But maturity doesn't mean an absence of boundaries. Four questions to keep in your pocket.

First boundary — capital intensity: tens of millions per center, billions per terminal. The level is only accessible to large players. Second — OEM lock-in: what's the exit strategy, what does migration cost ten years from now? Third — the lights-out myth: what percentage of SKUs is handled without a human? Fourth — the seasonal distribution shift: what's the error rate at peaks, who pays for retraining?

The section's verdict — stated by architecture. Recognition has been learned here since the early twenties: the SKU at Sparrow, the aisle at Proteus and Locus, frog wear at KONUX. Fleet coordination became learned in twenty-five — DeepFleet: the fleet's travel time is 10% shorter, per the vendor's own claim. Execution runs on rules: inventory accounting, bin addressing, work orders to the crew, point machines. And on top of that architecture sit the four boundaries we have just listed: capital, OEM lock-in, lights-out as a myth for a broad assortment, and the seasonal shift.

Next — section two, the highway, where environment structure is already weaker, and the cost of error is a whole truck's cargo, not pennies from a warehouse misplacement.

[Transition to s14]

---

## s14 — Section 2 divider · 0.5 min

**Section two of five.** The semi-structured highway.

A step up the ladder. Weather, speed, unexpected situations. The cost of error — a whole truck's cargo. Here the startup story is brutal.

The grid I lay every case of this section onto — five stages of the stack: sensors, perception of the situation, prediction of other road users' behaviour, manoeuvre planning, vehicle control. Keep those five names to hand: when someone talks about a driverless failure, usually one of the five is what failed, and it matters which.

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

The fleet: ten driverless vehicles in December 2025; in early 2026 — a quote from the shareholder letter — "we strategically reduced that fleet"; more than twenty by the end of the third quarter of 2026. The step backward in the middle of that trajectory the company named itself, and it is a telling detail of the crawl-walk-run approach. The platform — a Class 8 PACCAR Peterbilt tractor plus the Aurora Driver software stack. The expansion of the second half of 2025 — the Fort Worth-El Paso route; night driving and rain were validated separately there, both modes having been outside the operational design domain at the May launch.

Now the architecture — along those same five stages, and one question at each: where exactly does the company say this?

The input — a lidar of its own design named FirstLight, about a billion dollars invested. It is a frequency-modulated continuous-wave lidar. A pulsed lidar answers one question: where is the object. This one answers two at once — where, and at what speed — because a point's velocity is read straight off the Doppler shift, in a single measurement, with no post-processing. Here is why that matters on the highway: at a cruising sixty-five miles an hour, which is twenty-nine metres per second, knowing where an object is will not do. You need to know whether that trailer is crawling along the shoulder or pulling into your lane, and the whole difference between the two is one velocity measurement.

Perception Aurora describes by a family of methods, and the network class it names nowhere: "deep learning and sensor fusion to see the world in full 3D and at long range" — that is the 2025 safety report. The data is brought together before recognition; the company calls this early sensor fusion. And the size of the training set the engineering team stated plainly: tens of thousands of miles. Remember that order of magnitude. Millions of miles at Aurora mean mileage, and of two different kinds: as of September 2026 the company places side by side more than five hundred thousand driverless miles and more than six million commercial ones, because runs with an operator in the cab count toward the commercial figure.

Prediction of other road users' behaviour is the only layer whose model class is named in a document the company is legally answerable for. The Q1 2023 shareholder letter, filed with the Securities and Exchange Commission, lists among its own developments "a graph neural network as generative AI that models the behaviour of other road users." Across the whole body of its filings that is a single occurrence: in the 2025 annual report — fifty-one thousand words — the words "transformer" and "convolutional" do not appear once.

Planning is the most fully disclosed layer, and it is disclosed in an engineering blog: "we fuse machine learning with formal rules to get a robust motion planner." The hard part is written as invariants — rules the model cannot get around; the one invariant named is this: the vehicle must stop at a red light. Between the invariants the system learns to drive by watching the company's experienced drivers. The whole construction Aurora names itself — Verifiable AI.

Control. Here nothing is disclosed. The entire layer is described by one act of execution: "this includes adjusting steering, acceleration and braking to hold the planned trajectory." The controller family is named neither in the safety report, nor in the annual report, nor in the technical posts. The honest answer to "what is in there" is: unknown. And here is the shape I want you to carry away from this slide: disclosure tapers toward the executive end of the stack.

[pause]

And a separate case — on how to read a vendor's numbers. The Aurora Driver page carries the headline "34 second advantage" and the gloss: the lidar sees a thousand metres ahead, and for a truck at highway speed that equals more than thirty-four seconds of planning horizon. Divide a thousand metres by twenty-nine metres per second — you get the same thirty-four. What that number measures is sighting range converted into time to contact: it is a measure of the sensor. It does not measure the depth of trajectory optimisation — a planner can compute over any horizon regardless of how far the lidar sees. Aurora publishes its planning horizon nowhere. Of every number, ask what exactly it measures.

The main thing that sets Aurora apart from the ones that didn't survive — **crawl-walk-run**. Crawl — years of tests with a safety operator, 2018-2024. Walk — Dallas-Houston with an operator, 2023-2024. Run — the driverless commercial launch of May 2025 on a single route, worked out over years.

This is engineering discipline. Aurora doesn't promise "we'll replace X percent of drivers." It doesn't expand ODD aggressively.

[pause]

Remember: **more than twenty vehicles**. That's the second number from our triple. Everyone else promised thousands and never arrived; Aurora promised ten and arrived.

And the baseline, without which twenty vehicles say nothing. The entire annual mileage of US tractor-trailers is one hundred ninety-two point five billion miles: three and a half million vehicles at fifty-five thousand miles a year, per Federal Highway Administration statistics. Aurora publishes its driverless mileage cumulatively only: more than two hundred fifty thousand miles by January 2026, more than five hundred thousand by September. The increment between those cuts is on the order of three hundred seventy-five thousand miles annualised, and that is our estimate from two dated cuts — the company publishes no annual figure. The share: zero point zero zero zero one nine percent of the industry's annual mileage. By fleet the same share needs no estimate at all: twenty-odd vehicles out of three and a half million — zero point zero zero zero five seven percent, six vehicles per million. This is the first commercial operation of its kind. A fleet that size does not yet make a revolution in freight.

[slowly]

Aurora's second promise, though, it did not keep, and that has to be said in the same breath — otherwise this turns into a sermon. In February 2026 it announced: we will exit 2026 with more than two hundred trucks. In the shareholder letter for the third quarter, dated October 28, more than twenty are built, and that same letter moves the two-hundred mark to the end of February 2027. A slip of about six weeks, announced two months before its own deadline. Twenty at the end of September against two hundred by year-end admits that an eightfold rise in a single quarter will not happen. Remember the shape of this: both figures public, both from the same author, both in the same unit, eight months apart.

[Transition to s17]

---

## s17 — Mobileye + KamAZ · 2 min

Alongside Aurora — two other highway programs.

**Mobileye** — spun off from Intel in 2022, public on NASDAQ. **SuperVision** — a camera-only stack, about three hundred thousand consumer vehicles by 2025. **Chauffeur** — the next level, L3 eyes-off, on premium European models: Polestar 4, Audi Q6 e-tron, Volkswagen Touareg.

A different business model than Aurora's. Aurora — more than twenty L4 trucks on one route. Mobileye — a million L3 passenger cars.

And separately — the device Mobileye calls True Redundancy, because it explains what you are actually paying for in an architecture. The company built **two** development autonomous vehicles: one that drives on cameras alone, and one that drives on radar and lidar alone. In the production configuration they are combined: the camera channel is the backbone, the radar-lidar channel adds margin. Here is the difference from the industry's usual move. Usually the sensors complement each other — the camera senses some elements, the radar others, and that is fused into a single world model. At Mobileye, **each** channel is tasked with sensing all elements of the environment and building a full model on its own. Two channels — two independent full models.

Why go to that trouble — the company answers with a number, and that is the most valuable part of its disclosure. With sensor fusion done before the world model is built, every software update requires, by its estimate, hundreds of millions of hours of data to validate. With two independent channels, tens of thousands of hours per channel suffice. A four-order gap, and both figures are stated by the same party in the same place, which makes them comparable. Shashua adds the second consequence: if one channel fails, the vehicle keeps driving, whereas a low-level fused system has to cease driving immediately.

Remember the genre of that statement. An architectural decision is here priced in the hours of validation it drags behind it. The question for a vendor tomorrow sounds like this: how many hours of validation does one update of your software require, and why that many. That question is stronger than the question about the sensor list.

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

**July 2023 — Waymo Via.** Alphabet announced a freeze and a substantial reduction of its own freight division, shifting the resources into robotaxi; in strict legal terms this is not a closure, but Waymo did stop the commercial development of autonomous freight. Alphabet did not run out of money — it worked out the economics of a single driverless truck under its own cost structure and stopped developing it. When the model fails to close for a holder of practically unlimited capital, that is a structural signal for the whole industry.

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

**Waymo** — Alphabet's patient capital, crawl-walk-run, Sun-Belt-only ODD. **Aurora** — one route, more than twenty vehicles against the two hundred promised. **Mobileye** — doesn't do L4 robotaxi at all, a narrow bet, narrow survivability. **Apollo Go** — a Baidu subsidiary, patient capital, the Chinese market.

What's common? First — a patient-capital parent, willing to wait ten to fifteen years; Argo didn't have one. Second — ODD discipline. Third — the absence of overpromise. Fourth — respect for the regulator.

And here a caveat is needed, without which the wrong thing gets drawn from this count. There is **nothing on which** to compare the survivors' architecture with the architecture of those that washed out. Two disclosed it in detail — Waymo and Aurora. One partially — Apollo Go. Pony.ai and WeRide did not disclose. And for the two-plus dozen companies that shut down there is no disclosure at all. So the line "the sensors and the models were much alike, discipline made the difference" is a guess about the architecture of thirty companies. What is comparably disclosed for all of them is something else: behaviour. The pace of ODD expansion, the promises made to investors, relations with the regulator, the source of capital. That is what we compare on.

Remember these four traits — this is the survivor pattern, the sole carrier of the **ten-to-one** ratio in this lecture, and we'll see the same pattern again in section three.

[Transition to s21]

---

## s21 — Trucker shortage false framing · 2 min

You'll often hear the argument: "driverless trucks will solve the trucker shortage." The framing is false — but I am going to catch you out on it right now, because the most obvious way of refuting it does not work.

The temptation runs like this: take the shortage the American Trucking Associations counts — seventy-eight thousand drivers in 2022 — take Aurora's fleet, divide, and show fractions of a percent. That is how the objection is phrased in nine reviews out of ten. And it is **wrong**.

[pause]

Because the vendor counts in miles, not in vehicles. Aurora at its Analyst Day in September 2026: more than thirty thousand driverless trucks by 2030, utilisation above two hundred twenty-five thousand miles a year per truck. Multiply it out. **Six and three quarters billion miles a year.** And the annual shortage in miles — seventy-eight thousand drivers at a hundred thousand miles each — is seven point eight billion. The ratio is **eighty-seven percent**. The arithmetic closes. Any one of you will overturn the "the math doesn't work" objection in two minutes, and will be right to.

[slowly]

The objection has to be made in three other ways, and not one of them depends on whether you believe Aurora's forecast.

**First — measured against promised.** The promise is stated in miles per year, so the measured side has to be counted per year too. Aurora publishes its driverless mileage only as a cumulative total: two hundred and fifty thousand miles by January 2026, five hundred thousand by September. Two hundred and fifty thousand over eight months comes to roughly **three hundred and seventy-five thousand miles a year**. That is the annual mileage of fewer than four truckers, and **five thousandths of a percent** of the shortage. The company publishes no annual figure anywhere — this is our own estimate from two dated snapshots. Plus the trajectory we have just seen: twenty vehicles against the two hundred promised, the mark pushed to the end of February 2027. The gap between the measured rate and the promised one is **eighteen thousandfold**, and all of it sits in the forecast. What needs checking is not the multiplication — that is correct. What needs checking is **whose number was put into the factors**.

**Second — the subject has been swapped.** The driver shortage is a problem of hiring, retention and pay. It fell because freight volumes fell: eighty-one thousand at the 2021 peak, seventy-eight thousand in 2022, sixty thousand and below in 2023. That association's own chief economist, Bob Costello, said it plainly: things "got better for all the wrong reasons." The decade hiring figure — almost one million two hundred thousand drivers — is predominantly replacement, and predominantly local short-haul work that a driverless tractor does not do at all.

**Third — the missing baseline.** Seven point eight billion miles of shortage is four percent of the entire annual mileage of US combination trucks, which is a hundred ninety-two and a half billion. Without the denominator it is a national catastrophe. With the denominator it is four percent.

What does work against the shortage: visa policy, training subsidies, truck parking, flexibility in hours-of-service rules, pay. None of those measures can be bought from a stack vendor.

**The lesson for the engineer.** When you hear an absolute figure for a shortage, ask for the denominator first. Four percent and a catastrophe are the same number, presented with a baseline and without one.

[Transition to s22]

---

## s22 — Starsky Robotics: a first-person failure analysis · 1.5 min

Before we move to the city — one quote.

March 2020. Stefan Seltz-Axmacher, founder of Starsky Robotics, writes the essay "The End of Starsky Robotics." Verbatim:

[slowly, as if reading]

**"Supervised machine learning doesn't live up to the hype. It isn't actual artificial intelligence akin to C-3PO, it's a sophisticated pattern-matching tool."**

[pause]

I read it in full, because usually only the first half gets quoted. The claim is in the second half: supervised learning matches a new input against regularities found in labelled examples. It does not reason and it has no world model. While the inputs resemble the training ones it works beautifully; the moment an input falls outside the labelling, it returns the nearest similar answer. It cannot say "I don't know." In a warehouse that answer costs a restacked pallet; on a highway at twenty-nine metres per second it costs a crash.

The one saying this is not a journalist — it is the founder and CEO of the company that shut down.

When you read optimistic forecasts about autonomous driving — come back to this quote. Seltz-Axmacher wrote it in March 2020 and predicted everything that would happen to Argo, Embark, TuSimple in 2022-2024. This essay is required reading for every AV engineer.

[Transition to s23]

---

## s23 — Closing section 2: cumulative map · 1.5 min

Closing out section two with a cumulative map. Level one closed at the last closing, fleet — a million. Level two closes now: the semi-structured highway, fleet — more than **twenty** Aurora trucks against its own target of two hundred by year-end. The target was missed: the same shareholder letter that announced twenty moved the two-hundred mark to the end of February 2027 — a slip of about six weeks, announced two months before its own deadline. A fifty-thousandfold difference from level one.

Four causes AV-trucking startups recurrently break on. First — capital intensity without revenue: if revenue is less than five percent of burned capital, that's a flag. Second — regulatory uncertainty: how many crash reports, what's in the investigation pipeline? Third — SPAC collapse: a pre-revenue merger without five years of history — don't invest. Fourth — the sim-to-real gap: only simulation without public roads — a red flag.

The survivors apply crawl-walk-run against all four causes.

The section's verdict — stated by architecture, and by what about that architecture has been disclosed. The learned part here has taken perception whole and reached further — as far as choosing the manoeuvre. At Aurora it finds and tracks road users of known categories, explains sensor returns nobody assigned a class to and computes an avoidance score over them; other road users' behaviour is modelled by a graph neural network; candidate behaviours of its own are proposed by the planner, and a learned ranker sorts them by a score taken from the driving of the company's experienced drivers. What stayed classical is the constraining frame — the hard rules Aurora calls invariants, between which the model is allowed to learn; the whole construction it calls Verifiable AI. And the layer that actually drives the vehicle is not disclosed at all: the controller family is named nowhere. Hence the shape of the verdict: disclosure tapers toward the executive end of the stack, and in filings the company is legally answerable for, one single term survives of the entire architecture. And alongside stands ORION, where there is no learned part at all — a hundred million miles saved a year. Hence the correct reading of "discipline wins": around the learned part there is a hard, checkable frame, and that frame is what to ask a vendor about — what bounds the permissible action, who verifies that bound, and what in the stack is not disclosed at all. The fleet at this level meanwhile remains five orders of magnitude smaller than the warehouse's, and its own growth plan is not being met even at that scale.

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

Waymo — the canonical robotaxi survivor. Five hundred thousand paid rides per week as of March 2026. The fleet — **three thousand seven hundred ninety-one vehicles** per the NHTSA disclosure of May 6, 2026, the third number of our triple. The geography as of December 2026 — fifteen metropolitan areas and six airports: Phoenix, San Francisco, Los Angeles, Austin, Atlanta, Miami, Dallas, Houston, San Antonio, Orlando and onward. A tenfold growth in rides over nineteen months. And the mileage we will need later: two hundred seventy-one point three million driverless miles through June 2026 by the company's own page, more than three hundred million fully autonomous miles as of October 28 in Pichai's words. Two different units — remember that, they pay off four slides from here.

The choice of cities — a deliberate Sun-Belt ODD: no snow, no ice. This is an engineering decision about the boundaries of ODD, not chance.

Waymo's stack — full-sensor, no compromises: lidar, cameras, radar, a high-definition map, remote operators — they work through hard cases and do not drive the vehicle directly. And a formal safety case — a document auditable by the regulator.

As for what works inside, the company spoke at length in December 2025, and that description rearranges the familiar conclusion. At its core is the Waymo Foundation Model in two parts: a sensor fusion encoder for fast reactions and a driving vision-language model for semantically hard situations. Both feed the World Decoder, and it predicts other road users' behaviour, builds the trajectory for its own vehicle — and generates the high-definition map itself. Dwell on that last item: the map here works in both directions, it is both an input and an output of the model; the company calls it a strong prior and places it alongside the sensors. So the familiar reading — "the map is prepared in advance, the model only recognises" — is already wrong here. And on top of the generative model sits a separate, rigorous onboard verification layer that verifies the generated trajectories. That is what stayed classical — the verification.

What Waymo doesn't publish — profitability per ride. Any skeptic assumes it's "still negative."

Waymo's survivor pattern — crawl-walk-run, Alphabet's patient capital, a narrow ODD, no overpromise. This isn't algorithmic superiority. Cruise had a comparable stack and went bankrupt, having broken ODD discipline — more on that in a few slides.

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

## s28 — Tesla Robotaxi Austin · 2 min

Tesla Robotaxi — Elon Musk's philosophical bet on a vision-only stack, without lidar and without an HD map.

June 22, 2025 — the start in Austin. About ten Model Y vehicles on launch day; Tesla discloses its own fleet neither then nor since.

The architecture — by the same three questions we asked of Aurora and Waymo. **Input** — camera frames only. **Method** — one network from pixel to steering command. **Decision** — at the output of that network, and between input and output there is no intermediate layer: no list of objects with their velocities, no position on a map, no separate planner you could pull out and inspect. At Waymo the map is an independently surveyed reference you can check the stack's claims about a stretch of road against. Here there is nothing to check against.

[pause]

That does not make the bet stupid. Without a map, expansion is substantially cheaper: a new city needs neither a street survey nor map upkeep every time a road is repaired. Three cities in ten months is exactly that advantage. And it has two prices: there is nothing to verify with, and a single sensing channel errs with no backup. At Waymo, sun blinds a camera and lidar and radar remain; here, blinding the camera blinds the whole stack.

Incidents per the NHTSA disclosures: nine over July–November 2025, **fourteen** by the February 2026 disclosure, fifteen by the next one. The only published rate is an estimate by the outlet Electrek dated February 17, 2026: **fourteen crashes over roughly 800 thousand paid miles**, which gives about **one crash per 57 thousand miles**. The denominator there is a journalist's extrapolation rather than a company disclosure: Tesla named about seven hundred thousand paid miles by November 2025, and the outlet extended the series to eight hundred thousand.

And now the thing that matters most here — what that rate gets compared with, because the multiple depends entirely on the choice of baseline. Electrek itself takes its baseline from Tesla's own safety report: roughly **one minor crash per 229 thousand miles**. Fifty-seven against two hundred twenty-nine — **four times worse**, and that is the number the outlet put in its headline. Take the NHTSA baseline for police-reported crashes instead, roughly **one per 500 thousand miles**, and the same fraction now gives **nine times worse**. One and the same fraction, two legitimate baselines, and a headline that differs by more than a factor of two. Learn the move: when someone quotes you a multiple, ask not only for the numerator but for the baseline it was computed against.

Two more caveats about the rate itself. All of that mileage was accumulated with a safety monitor in the cabin — what was measured is the performance of the pair "vehicle plus a human covering for it." The incident descriptions in the database are redacted as confidential business information, so "the car erred" cannot be separated from "the car was rear-ended"; at Waymo, Zoox and Aurora they are open.

And a third panel — about the fleet, because this is the trap almost the entire press fell into. The argument "Tesla's fleet is three hundred times smaller, so it's too early to compare" — the one you will meet in most publications, and the one I would have made myself a year ago — is **wrong as of December 2026**. The number **one thousand nine hundred fifty-eight**, which circulates as Tesla's fleet, is the Texas autonomous vehicle registry: the permitted capacity of a single state, where a car sitting in a parking lot is registered exactly like one carrying passengers. On November 10 it held 1,302 for Tesla against 1,297 for Waymo — a margin of five vehicles that held for days; Waymo went back ahead by adding twenty-four, and Tesla went ahead again on November 17 with a batch of two hundred Cybercabs. The lead changes with one batch of registrations. Counted homogeneously, on that same registry, Tesla is **ahead** — "Tesla's fleet is smaller" cannot be said in any phrasing at all.

And the excuse "the sample is too small" will have to be set aside as well: millions of miles are past the threshold at which injury-crash rates become distinguishable. The obstacle has moved, and it has become harder — this is it.

[Transition to s28a]

---

## s28a — Four different miles · 1.5 min

Tesla publishes mileage cumulatively, once a quarter. **Six hundred ten thousand** at the end of 2025, **one million seven hundred thousand** at the end of March 2026, more than **two million four hundred thousand** at the end of June, almost **two million** at the end of September.

[pause]

It decreases. A cumulative series, which by definition cannot decrease: the miles have been driven, and you cannot take them back.

This is not a typo and not a data revision. In the second-quarter update the chart is labelled "cumulative **paid** robotaxi miles," with the axis running to two and a half million. In the third-quarter update the same chart, in the same place of the same deck, is labelled "cumulative **driverless** robotaxi miles," with the axis running to two million. A ride with a monitor in the cabin can be paid; a service run with no passenger and no revenue can be driverless. The company did not correct a number — it changed what it counts, and explained that in not one line.

The table holds four different units, and no two of them coincide: Tesla's paid miles, Tesla's driverless miles, Waymo's driverless miles, Alphabet's fully autonomous miles. **The incomparability here is in the definition of the denominator, not in the size of the sample.** A reader who follows the chart in good faith sees two and four in one report and two in the next, and has every right to conclude he has been deceived. He has not been deceived — the unit of measurement was changed under his feet.

The scale above the table shows the mileage gap: more than three hundred million fully autonomous miles against a little over three million — roughly a hundredfold, and for Tesla the most favourable of its own numbers has been used. But look at the unit label: this gap too has been computed across heterogeneous units. A hundred times is an estimate of the order of magnitude, not a ratio of two identically defined quantities.

And Tesla publishes no monthly mileage in any of its units — so there is nothing to divide a rate for a particular month by: a quarterly cumulative yields only an average, and that average smooths over exactly the period the incidents fell into.

The conclusion "it's too early to compare" rests on three pillars, and the fleet is not among them. Mileage — off the scale. Calendar time: Waymo has driven without a driver since 2020, Tesla's counter starts on January 22, 2026, less than a year, and rare events require a calendar. And units that do not coincide.

**The lesson** — do not give in to confirmation bias. Crashes per million miles is the right metric; the absolute number is deceptive. And before you divide, check that the unit in the numerator and the unit in the denominator are the same one, and that it did not change inside the series. That is verified by the axis label, not by the text of the press release: the label gets changed quietly, while the press release is written in the words "growth continues."

Tesla may turn out to be right in the long run. But for today the statistical evidence is insufficient, and the engineer must keep the question open.

[Transition to s29]

---

## s29 — Level 4: Starship — the last mile on the sidewalk · 1.8 min

Level four of the environment ladder — the last mile. The sidewalk instead of the roadway. I'm giving it its own grounding: the sidewalk and the air have different failure physics.

Classically this task was solved by a courier on foot or by bike — a person who resolves the conflict with a pedestrian, a curb and a staircase themselves, and who hands the parcel over in person.

Now the architecture, and here catch exactly what is **not** in it. **Starship Technologies**' own page lists the suite verbatim: radars, ultrasonic sensors, neural networks and twelve cameras, some of which measure distance by the time light takes to return. **There is no lidar in that list. No satellite navigation. No HD map.** On the sidewalk, the environment rejected the very things urban robotaxi leans on. Instead of a map there is a "bubble of awareness" around the robot: it identifies a pedestrian, a cyclist, an animal, and either negotiates the obstacle or stops at a safe distance.

Failure behaviour is the thing to ask a vendor about first. Starship answers it plainly: the robot computes critical safety functions locally, on-device, including when the connection drops. **Over ninety-nine percent** of the journey runs without a human, while remote assistants stay on standby and join when called. Remember that pair — on-board autonomy when the channel is lost, plus a standby human on call. That is the architecture of the last mile on the sidewalk.

Where this stack stalls is named, and the list is short. Snow and ice: the wheels lock where a crust sits under a loose layer. A high curb with no ramp. Vandalism — the robot has nothing to answer with. The last metres: the recipient takes the parcel out of the hatch themselves. And the operating area is set by a radius, **roughly two miles** from the store — beyond that the loop doesn't close on time and charge.

About the dense city let me be precise, because the temptation to generalise here is strong. Sidewalk delivery scales where three conditions hold together: the law has granted the robot a status and priority at the crossing, the municipal service keeps the sidewalk passable, and someone takes on the last metres. Where even one condition fails, the robot stops at the curb. A campus is a place where all three hold at once — and on the next slide we'll see that this alone is not enough for durability.

[pause]

The stack is poorer than an urban robotaxi's, the environment forgives more, failure behaves honestly — **and the service is commercial all the same.** How commercial is visible only in the numbers: how many robots, how many deliveries, what one delivery costs against a rider. That is the count we'll lay out.

[Transition to s29a]

---

## s29a — Starship: the fleet, delivery economics and the exit from US campuses · 2 min

The same robot without lidar — now in numbers.

There are four of them, and I take them from the body of the **release of 28 April**, the one that announced the milestone: more than **ten million** deliveries, more than **three thousand** robots, **more than three hundred locations**, eight countries. The same release gives the mileage: over twenty-two million autonomous kilometres and around two hundred million road crossings — roughly two crossings a second.

A small lesson on the same company's numbers, and it is about a habit. An earlier version of this lecture gave a different set: nine million deliveries, two thousand seven hundred robots, two hundred seventy locations, seven countries. Those numbers are **genuine** — the verbatim "About" footer line of the press releases. What is worth unpicking is what that line actually is. It is not a measurement taken on the day of publication: it is a threshold printed in October 2025 and carried unedited through to 27 January. By then it had gone stale inside itself — the same company's December release, at the same nine million, says eight countries, while the January one says seven. In March it was patched in pieces: deliveries became almost ten million and countries eight, while the robots stayed at two thousand seven hundred. A footer is patched piecemeal, so it never becomes a snapshot on a date. A correct number on someone else's date lies no better than a wrong one.

And let me separate the denominators straight away, because they are the easiest thing to conflate. Three thousand robots and three hundred locations are the **entire global fleet, eight countries**. Almost seven million campus orders and twelve hundred transferred robots are the **US only**. A robot in Helsinki belongs to the global fleet and does not belong to the campus count. The same mismatched-base sin as in the four-mileages analysis.

The economics here are named — a rare gift in our evening. In the June release the CEO says one robot delivery costs **three to four dollars less** than traditional courier fulfilment. Alongside it, a checkable share: in Finland roughly **twenty percent** penetration has been reached — every fifth grocery delivery in the country.

Now the qualification that changes the picture of this stage. On 4 June the same company announced its exit from US university campuses in favour of grocery chains: more than **twelve hundred** robots were transferred — **forty percent of its entire fleet**. The campus service runs through the end of the 2026/27 admissions cycle.

Work out what it gave up, using its own numbers. In the campus report of 27 January — almost **seven million orders**. The company's overall total alongside it: almost ten million, but that is already 25 March, two months later. Roughly seven tenths of its accumulated history — and accumulated is the word: in 2025 alone the campuses produced one million two hundred thousand orders, and the company never published its share of current turnover. And it is not leaving on the back of a failure: **ninety-seven percent** of five thousand students surveyed said they love or like the robots.

Remember this as the hardest kind of decision in the course: **shutting down a programme against which there is not one engineering objection and which users love, because its unit economics do not close.** The niche *design* remained the right decision — which is why the fleet could be redeployed. What let it down was the choice of the particular niche inside it, and the reasons are named: the seasonality of the academic year, with demand going to zero over the breaks; a finite number of campuses; one-off institutional contracts.

And an honest measure of our own knowledge. Alongside, in the same niche, **Coco Robotics**: more than a thousand robots in a dense city, and the company has never publicly disclosed its per-delivery economics. So three to four dollars is Starship's number, and Starship's alone.

**The stage's decision:** the narrow niche holds; the campus one was given up on 4 June — twelve hundred robots, forty percent of the fleet.

[Transition to s30]

---

## s30 — Level 4: Zipline — the last mile in the air · 1.5 min

Level four is built differently in the air. Zipline is the most impressive last-mile story, but the environment and the regulator here are quite different from Starship's.

Classically this was solved by motorbike on a bad road, with hours of delay. Zipline: a hundred million autonomous miles, two million commercial deliveries, **twenty-two million vaccine doses in Africa** cumulatively.

Where it works — medical delivery in Africa: an emotional pull, a narrow ODD, regulatory openness. Failure physics differ from the sidewalk's: weather and battery in place of a curb.

And the architecture here is disclosed in detail, and it differs in the very physical principle of measurement. Zipline's onboard perception uses ADS-B transponders that identify aircraft in the nearby airspace, plus an acoustic avoidance system: an array of small, lightweight microphones detects and avoids other aircraft up to two miles away in all directions, in the dark of night and in challenging weather. The method is time-aligned, beam-formed feeds from the microphone array, run through a deep learning model that estimates the probability that a given sound signature is another aircraft and tracks its motion. Alongside: more than 500 preflight safety checks and redundant flight-critical systems.

Why microphones. The reason is given for each rejected option separately. Radars and camera arrays are bulky, heavy and expensive, and they offer zero awareness behind visual obstructions like hills and buildings. Cameras struggle to spot another drone at a distance and can be compromised by lighting or weather. Transponders rely on ground communications, and on the assumption that everyone else is playing by the rules. Sound travels past the hill, works in the dark, and does not depend on whether your neighbour switched his transponder on.

Here is the conclusion I want you to take from this slide. The environment dictates the very physical principle of measurement. On the sidewalk it rejected lidar and the map. In the air it rejected the camera, the radar and the transponder as a sole foundation. Before arguing about models, ask: which physical quantity does this system actually measure.

One caveat for honesty: the sources disagree on range. The company's own 2023 page says "up to two miles"; two engineering publications from 2022 say two kilometres. I quote the company's figure and leave the discrepancy unresolved.

Now the regulator, and this is the place where the earlier version of this lecture was simply wrong. The requirement for visual observers on the ground did bind the industry — and it bound it for **more than a decade**: verbatim, for more than a decade even the most advanced long-range drone deliveries in the US required visual observers, stationed along the route, to watch the sky. But it was lifted **by name and with a date**: on **18 September 2023** the Federal Aviation Administration authorized Zipline to make commercial deliveries beyond visual line of sight without visual observers. The company holds a Part 135 air carrier certification and is approved to operate the longest-range drone delivery flights in the US. So a regulatory boundary is a quantity with a date, with the name of whoever received the clearance, and with its own evidence count: behind Zipline's decision stood tens of thousands of flight test encounters with aircraft.

**Nuro — a pivot, not a continuation of the category.** Until 2024 — B2C delivery in the US, then an exit from that market and a pivot to licensing the stack to OEMs: the unit economics didn't pay off even for a well-funded startup.

So let us state it precisely. Urban drone delivery in a dense American city had not become mass-scale by 2026, and there are two obstacles. The regulatory one — lifted by name, for individual operators, with a date. And the physical one: noise, vandalism, the last hundred feet up to a tenth-floor apartment. A regulatory boundary is not a permanent property of the environment. Ask about it the way you ask about any number: who is cleared, from what date, and on what grounds. The stage's decision — a narrow medical air corridor, not "a million drones over the city."

[Transition to s30a]

---

## s30a — The Yandex Rover: the minimum sensor suite was written by Decree No. 1247 · 2.5 min

The third last-mile case puts the same axis at a new angle. This is the rare case where the technical configuration was set by the state itself.

Compare it with the previous slide. Zipline presented its onboard perception to the aviation regulator and received a clearance by name, with a date. **Here the order is reversed.** Government Decree number one thousand two hundred forty-seven, of 26 September 2026, named the minimum suite itself and tied the right to operate to it — through an experimental legal regime running three years.

Three requirements, each of them a figure. Clause eleven, sub-clause "a": a lidar and lidar-signal processing hardware scanning the surroundings **to a distance of no less than thirty metres**. The third-generation rover carries a sixty-four-beam lidar with a visibility range of up to thirty metres — exactly the boundary the regulator named. A red visual marker **no lower than one hundred centimetres** above the bottom of the wheels, plus cameras and a QR code on the body. And the speeds, clause twenty-two: **six kilometres per hour when crossing the roadway** at a crossing, ten on the sidewalk.

And separately, something the rover did not have at all before. Clause twenty-one, sub-clause "g", extended the driver's duty to yield to a pedestrian "to rovers crossing the roadway at pedestrian crossings." Before this regime the rover did not legally exist: in March 2025 Moscow's Meshchansky Court overturned a three-hundred-thousand-rouble fine against Robodostavka, stating that a delivery robot is not a vehicle.

The model here is named by class, which is also a rarity. On 18 May 2026 the company reported that the trajectory is built by a **neural network with a transformer architecture**, and that delivery runs on average **ten percent faster** than with the previous planner. Note the unit the gain is measured in — it is borrowed from the classical regime. The previous planner "preferred a conservative strategy: slow down and wait it out," and ten percent is the price of its caution.

Now the money, and it has two named baselines. The annual upkeep of one rover is **two hundred ninety-five thousand roubles**. A human courier's pay in absolute roubles: **eight hundred seventy-eight thousand** a year in Moscow and St Petersburg, **five hundred seventy-four thousand** in a small town. Hence the range: against the capitals the rover is **sixty-six percent** cheaper, against a small town **forty-nine**. Buying the device itself, around ten thousand dollars, is not in that count — and I ask you to remember that together with the range.

And the failure, without which the case is incomplete. On 1 September 2023 **Russian Post closed the project**: over two years, thirty-six rovers delivered more than eighteen thousand parcels, more than ninety-nine percent of them on time. Not a single parcel was damaged. No one named the reason for the closure — neither Russian Post nor Yandex. Remember this shape: technical success and the absence of an explanation are compatible.

**The stage's decision:** the environment dictates the architecture — and the environment includes the law.

[Transition to s31]

---

## s31 — Cruise: the event · 2 min

The Cruise GM exit is the main case of section three, and we'll work through it in two slides: first the event itself, then its price. This isn't a "centerpiece case" more important than the others — the analysis is just longer than its two neighbors.

In 2016, GM bought Cruise — five hundred eighty-one million dollars at deal close, plus payments for hitting milestones on top. From 2018 to 2022 — ODD growth from Phoenix to several cities.

**On October 2, 2023**, in San Francisco, a pedestrian was crossing on a green light. A Lexus under human control — not Cruise — ran the red, hit her, and threw her under the Cruise robotaxi.

Now the part this case is here for, and I take the wording verbatim from the manufacturer's own report to the regulator — recall 23E-086, filed by Cruise on 7 November 2023.

Inside the autonomous stack there is a **separate collision detection subsystem**, and the report states plainly what it is responsible for: detecting the collision and electing a post-collision response. It has three named inputs: which other road actors were involved, where the impact was — frontal or side — and the perceived severity. On those three inputs it chooses between two prescribed modes. Pull over out of traffic. Or stop and remain stationary.

[pause]

Both modes are classical, both are correct in their own circumstances, and their price is counted in one and the same quantity — what happens to the person under the vehicle. Pulling over with a person underneath means dragging them. Remaining stationary means leaving them in place. And the choice between those two outcomes is made by a subsystem that, in conversations about autonomous vehicles, nobody thinks of as making a decision at all.

There turned out to be exactly **one** error, and it was in the description of the impact. Per the report: the AV biased rightward and braked aggressively but still made contact with the pedestrian. The stack characterized the collision as **lateral** — and, following that characterization, commanded the vehicle to pull over out of traffic, pulling the person forward instead of remaining stationary. It dragged her about twenty feet, roughly six metres. A failure of the Decide stage of the OODA loop from lecture nine.

Three things are named in that report and lost in the retellings. First — the perimeter: 950 vehicles, estimated percentage with the defect exactly 100%, production dates October 2021 to October 2023. That is the behaviour of the whole line. Second — the counterfactual, stated by the manufacturer itself: "With the new update, the Cruise AV would have remained stationary during the October 2 incident." Third — what the report does **not** say: by what method the stack characterizes the impact, a learned model or a rule set, is not disclosed. We know the inputs, we know the output, the method between them is closed.

And the baseline, without which the case sounds worse than it is. Closing its investigation, the regulator analysed Cruise's data: 2,759 reports, of which 1,113 involved a pedestrian conflict. Collisions with a pedestrian in that thousand-plus — five; with injury — three; fatal — zero. And the regulator's wording on all five: in each of the five pedestrian collision incidents the Cruise vehicle took avoiding action but was unable to avoid a collision. Read that as: perception and avoidance were working. What broke was the choice of response after the impact.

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

**Five point six seconds** — that's how long it took from the moment Uber's stack detected the person to impact. Detection worked. And the class "pedestrian" was **never assigned to her, not once** — that is the report's own wording, and it is stronger than any retelling about classes wavering. Verbatim: the system initially classified the pedestrian as a vehicle, and subsequently also as an unknown object and a bicyclist. And then, plainly: because the system never classified the pedestrian as such, and its design excluded tracking history for objects whose classification had changed, it was unable to correctly predict the pedestrian's path.

That second half — about tracking history — matters just as much. Verbatim: if the perception process changed the classification of a detected object, it no longer considered the tracking history of that object when generating a new trajectory. So every change of class wiped the accumulated knowledge of the object's motion. Over five and a half seconds it never managed to accumulate any, because the class kept changing. Elaine Herzberg was crossing with a bicycle away from a crosswalk, and a pedestrian outside a crosswalk was something the system's design did not account for at all.

And crucially — the factory automatic emergency braking on the Volvo XC90 had been disabled **deliberately**, to avoid conflicting interventions with Uber's own stack. So when Uber's stack failed the classification, the factory brake didn't fire either.

Now — the facts around this number. On March 18, 2018, around ten at night, in Tempe, Arizona, Elaine Herzberg, forty-nine, was killed. The vehicle was travelling in the right lane at **45 miles per hour**, about 72 km/h, and had been in autonomous mode for roughly nineteen minutes. There was no crosswalk at that location. The backup driver was streaming a television show, not watching the road; in 2023 she pleaded guilty, three years of probation.

And now the thing that was missing from this lecture entirely: **action suppression**. An emergency, in Uber's stack, was defined by a **number** — a situation requiring braking at a deceleration greater than 7 metres per second squared, that is 0.71 g, or a jerk greater than 5 metres per second cubed, to prevent a collision. Verbatim from the report: when the system detected an emergency situation, it initiated action suppression — a **one-second period during which the ADS would suppress braking** while it either verified the nature of the detected hazard and calculated an alternative path, or waited for the vehicle operator to take control. And the next sentence: **no alert was given to the operator when action suppression was initiated.**

ATG stated the reason itself, and it is an engineering-sensible one: concerns about false alarms — the system identifying a hazard where none existed, which would make the vehicle engage in unnecessary extreme manoeuvres.

Let's assemble the chronology. At 1.2 seconds before impact the system recognized the situation as an emergency and began suppression. At 0.2 seconds before impact suppression ended, the operator had not taken control, and the situation remained hazardous. And then the system — **by design** — sounded an auditory alert and began a gradual vehicle slowdown. The report states this separately: if a collision could not be avoided with the application of maximum allowed braking, the system was designed to send an auditory alert while simultaneously initiating gradual slowdown, and it **was not designed to apply maximum braking only to lessen the severity** of a collision.

[pause]

The lesson here is the **price of fighting false alarms**. The false-alarm threshold was set such that the system earned the right not to act for a second — and in doing so did not warn the one human it was, at that very moment, relying on. That trade is a routine engineering decision, and it is exactly what to ask a vendor about: how long is your system entitled not to act, and whom does it notify when it doesn't.

And the subtlest layer of this case — what is not in it. The class of the model that failed to assign the person a class is named nowhere in the investigation materials. And saying "Uber concealed the software side" is not available to us: that is stronger than what is confirmed. Something else is confirmed, and it sits in document 38 of that same docket — Uber ATG's letter to the investigator. The company permitted twelve documents into the public record: the driver's examination, the curb-weight calculation, the tyre-replacement work order, the employment contract, the sensor recalibration schedule. Not one about the software side, and the grounds are named in the letter itself: these documents were deemed confidential by virtue of their commercially sensitive content. Hold the difference in your hands: "we did not find it" and "there is a letter in the docket by which it was withheld" are claims of different strength, and we demand the second of a vendor exactly as we present it ourselves.

And where that gap moved eight years later. In Tempe an unidentified object was given the class "other" and handled as irrelevant to the trajectory. The industry answers this with a dedicated perception layer: at Aurora it is called the Remainder Explainer, and it is built on the assumption that a training set will never cover the world. So an unidentified sensor return there must be explained as a physical body and given a learned avoidance score. The 2018 failure and the 2026 answer share one question: what does the system do with what is not in its vocabulary?

NTSB's report states: deactivating the AEB increased the risks, and Uber's inadequate safety culture was named as a factor.

The lesson of this case — three points. First: the operational design domain is critical — a pedestrian outside a crosswalk was a rare category in the training data, and that is a classic distribution shift. Second: a safety driver's attention in the monotonous role of backstop is unreliable; this is the automation paradox — the better the autonomy works, the less attentive the human. Third: disabling factory safety systems for the sake of a "clean evaluation of the driverless stack" is an anti-pattern — the factory brake must remain a protective layer. The four lessons that sum up the whole section I will gather at its closing.

This case became the foundation for the NHTSA Standing General Order on Crash Reporting.

[Transition to s34]

---

## s34 — Tesla Autopilot NHTSA · 2.5 min

Tesla Autopilot — the largest-scale safety story in AVs. By October 2025 — in the NHTSA database, **sixty-five reports, fifty-four confirmed fatalities**.

**Investigation EA22002** identified **thirteen fatal crashes with a pattern of foreseeable misuse**. If a designer could have foreseen a way the product would be used, that's a structural design problem, not the user's fault. The pattern: drivers use Autopilot to sleep, to read, to do non-driving tasks.

The 2024 expansion — crashes in reduced visibility, sun glare, parked emergency vehicles. A new 2025 investigation — covering roughly two million nine hundred thousand Teslas.

The lesson of this case — three points. **Naming matters**: "Autopilot" and "Full Self-Driving" invite overtrust, when what we have is a level-2 assistant demanding attention one hundred percent of the time. For contrast: Mobileye's level-3 product is called "Highway Pilot" — a name that honestly bounds the domain of applicability. **Driver monitoring at level 2 is mandatory**, and it means a real check of engagement: a camera pointed at the face is not enough for that. **Edge cases in perception** — sun glare, stationary emergency vehicles, reduced visibility — a distribution shift that is hard to catch in training.

And one more thing that follows from this case: a camera-only stack without a detailed map remains research for level 4. At Waymo that path is proven by mileage; at Tesla, at comparable mileage, it is not yet.

And straight away — why I quote no rate here. There is no rate, and that is a property of the source: NHTSA's reporting order collects incidents but not the mileage you would have to divide them by, and Tesla does not publish Autopilot-engaged miles in a comparable breakdown. Sixty-five reports is a numerator without a denominator, and it has to be handled accordingly.

The human baseline, if it gets quoted alongside, is about **one point three deaths per hundred million miles** per NHTSA data: one point two six for 2023, one point three three for 2022. Not "about one" and not "about two."

**The lesson.** When Tesla publishes "Autopilot is safer than a driver" — check the denominator. Tesla compares a mile on Autopilot with human fatalities across all miles, not comparable highway miles. An apples-to-oranges comparison.

[Transition to s35]

---

## s35 — Closing section 3: cumulative map · 1.5 min

Closing out section three with a cumulative map. Three levels filled in: warehouse — fleet a million, highway — more than twenty Aurora trucks, city robotaxi — **three thousand seven hundred ninety-one** Waymo vehicles. The fourth level, the last mile, I'm marking separately, not as a continuation of the ladder: it's a narrow niche by design, sidewalk and air with different failure physics.

Four lessons — and in this lecture they are spoken once, here, because they sum up the whole section: Cruise, Uber in Tempe, and Tesla. **ODD discipline is critical** — Cruise. **Driver monitoring is mandatory** — Tesla, thirteen crashes with foreseeable misuse. **Naming matters** — "Autopilot" invites over-reliance. **Hardware doesn't equal a platform** — Cruise, GE Predix, a recurring pattern.

The section's verdict — stated by architecture. **Two constructions** part ways here. The first is the one the survivor runs on: a learned core plus classical verification. By Waymo's own December 2025 description, the World Decoder predicts road users' behaviour, builds its own vehicle's trajectory and generates the high-definition map itself. So the map works in both directions — it is both an input and an output of the model; the company calls it a strong prior and places it alongside the sensors. What stayed classical is the layer above the core: a separate, rigorous onboard verification layer verifies the generated trajectory, and the core does not reach control until that verification passes. The remote operator sits there too, as a standing layer. And the caveat without which the verdict is inexact: Waymo calls its own architecture neither "end-to-end" nor "modular" — by its own formulation the construction yields advantages over both approaches at once. We do not label it with either. The second construction is one learned network from pixel to steering: Tesla, Wayve in research. No map, no explicit planner, and nothing to check the decision against except the declared operational design domain. In the first construction verification is built in twice — the map and a separate verifying layer; in the second one remains, and there ODD discipline becomes what is left of checkability. And Cruise's separate post-collision subsystem showed a third side of the same question: decisions are also made by the parts of the stack nobody counts as "AI." The question for a vendor at this level sounds like this: what does your system check its decision against, and what happens when there is no reference?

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

The Houthis began attacking container ships at the end of November 2023. **By mid-February 2024 — over two and a half months — container shipping through the Red Sea had fallen by ninety percent from the December 2023 level.** That is the count of the US Defense Intelligence Agency, and what it measured was container-ship transits.

Alongside stands a second number, and it is about something else. The daily volume of transit trade through the **Suez Canal** — all cargo regardless of type, not container cargo alone — fell from four million metric tons at the end of 2023 to one million seven hundred thousand by the start of 2024. That is minus fifty-seven point five percent, and it was counted by the International Monetary Fund on its PortWatch platform.

Let me say out loud why the two numbers stand apart. Ninety percent is about container ships in the Red Sea. Fifty-seven point five is about all cargo through the canal. Put into one line they look like a single measurement with a gloss, and then the gloss refutes the number itself: four against one point seven gives fifty-seven percent, and ninety does not come out of that pair. This is exactly the swapped denominator the whole lecture is built around, and I name it here on my own material deliberately.

For scale — and the baseline here belongs to the **canal**: in normal times about fifteen percent of world maritime trade by volume and about thirty percent of world container trade pass through Suez. Rerouting around the Cape of Good Hope adds thirty percent to transit time; in days that is ten to fourteen days on top of the former voyage. Ships spend longer at sea, so they spend less time carrying new cargo: J.P. Morgan estimated a nine percent fall in the effective container capacity of the world fleet.

**What happened technically.** Demand-forecasting models trained on 2018-2023 had no signal about the Houthi attacks at all. This isn't a poorly trained model — it's a complete distribution shift. The model learned on a distribution that ceased to exist.

Just-in-time chains broke. Companies with minimal inventory found themselves in shortage.

**What didn't work** — ML demand forecasting, entirely out-of-distribution; optimization solvers with no data on the new transit times.

**What worked** — human dispatchers in the exception teams at Maersk, MSC, CMA CGM, Hapag-Lloyd. The real rerouting decisions were made by people, not models. Scenario planning with pre-built scenarios let companies respond quickly.

[pause]

**The main pedagogical point.** ML is by definition blind to out-of-distribution events. This is a structural feature of any supervised ML. At level five, the right tools are human dispatchers, scenario planning, OR. Not ML.

We have worked through the numbers and their baselines. Now let us look at how that relocation appeared in the ships themselves.

[Transition to s38a]

---

## s38a — Map of container-ship transits · 1.5 min

Before you is a map from the rapid assessment of the United Nations Conference on Trade and Development, February 2024. The traffic picture was built for it by Marine Benchmark from ship identification data: every large vessel continuously transmits its coordinates, course and speed, receivers ashore and on satellites collect that stream, and from it a track forms on the map. One class of ship is counted here — container ships of thirteen thousand five hundred twenty-foot-equivalent units and above. These are the largest liner vessels, the very ones that carry Asia to Europe.

The upper panel — 1 December 2023: the attacks have already begun, the decision to leave the route has not yet been taken. The thread of tracks runs the familiar way — Gibraltar, the Mediterranean, the Suez Canal, the Red Sea and onward into the Indian Ocean. Around Africa, on that day, it is empty.

The lower panel — 12 February 2024, two and a half months later. The Red Sea is almost clear. From Gibraltar, down along the western coast of Africa, runs a broad arc; it rounds the Cape of Good Hope and heads east. The Asia-Europe route has relocated entirely, and relocated fast. Both panels cover the same two months over which the fall was computed; their extent and scale are identical, and they are worth looking at only as a pair.

[pause]

And now the boundary of this picture, which matters more than the picture. Geography reads off it: the route did indeed relocate. The quantities by which that relocation is measured do not read off it at all. A track says where a ship went, and says nothing about when it will arrive or at what price it carries. A ship on the map is a point with a course; the schedule is not embedded in it; neither is the freight rate; not even the load is visible — the track is identical for a full hull and an empty one. So voyage time and freight rate are counted separately, each on its own baseline.

That same boundary explains why this data stream saved not one forecasting system. Ship identification data comes in real time, carriers and analysts buy it, and every participant in the crisis duly received it. A model hooked to such a stream sees exactly what you see on the screen: where the ships are now. Where the ships should have been, it does not see. For that you need an expected picture, and that picture the model takes from a history in which the route around Africa does not exist. Tracking honestly drew the arc and said nothing about the schedule: the figure "thirty-eight to forty-two days" instead of the former twenty-eight did not follow from that arc in any way. People supplied it, once they had worked out what had happened.

Hence the question worth putting to the vendor of any supply-chain monitoring system. Ask about the signal that was not in its history: does the system report the divergence between the observed and the expected, and whose desk exactly does that divergence land on? A beautiful real-time map and a working alert are different products, and in the shop window they look the same.

[Transition to s39]

---

## s39 — Suez Ever Given · 2 min

Ever Given — the second canonical example. March 2021. A container ship the size of the Empire State Building **blocked the Suez Canal for six days**.

**Twelve percent of world trade** passes through Suez. **Nine point six billion dollars of cargo a day** — that is the daily flow through the canal. It is not the total of the blockage: Lloyd's List added five point one billion westbound to four point five billion eastbound. The "four hundred million dollars an hour" you will meet in the press is **the same number** divided by twenty-four. It is no second independent estimate. Six days give roughly **fifty-eight billion dollars of delayed goods** — goods, not loss: nobody has publicly computed the actual loss on Ever Given.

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

The same number we've already heard today — **seventy-eight thousand** drivers of shortage in 2022 — serves a different purpose here: examining the real causes of the shortage.

First, a correction to the figure itself. The peak was not in 2022: eighty-one thousand two hundred fifty-eight in 2021, seventy-eight thousand in 2022, sixty thousand or fewer in 2023. And it fell because freight volumes fell. The chief economist of that same trucking association, Bob Costello, put it this way: things "got better for all the wrong reasons."

Four structural causes. An aging workforce — the average age is about forty-six. Pay structure — paid per mile, not per hour, the effective rate is often below minimum wage. Lifestyle — weeks away from home. The cost of CDL training — three to seven thousand dollars, the payoff isn't obvious. Hence the ATA's decade estimate: almost one million two hundred thousand drivers over ten years, and that is predominantly **replacement** of those leaving, not growth.

**What works.** Policy, programs for foreign drivers, retraining, wages, working conditions.

**Why AVs will not solve it — a short return to section two.** There we worked through three pillars and showed that the objection "the math doesn't work" is itself wrong: on the vendor's miles the arithmetic closes at eighty-seven percent. The three that do work are measured against promised (five hundred thousand miles of Aurora mileage over its entire history, against the six and three quarters billion a year promised), the swapped subject (the shortage falls with freight volumes, while hiring goes to the local work a tractor does not do) and the missing baseline (four percent of the entire mileage of US combination trucks). I am not going back over it here — here we are looking at the causes, and at what actually treats the shortage.

**Lesson.** When a vendor uses a macro argument like "we'll solve the labor shortage" — check the arithmetic. The right answer here is policy and regulatory measures, not the purchase of an AV stack.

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

**Nine cases out of twenty-eight.** The registry of case studies is a by-name list of this lecture's cases, each checked for whether a second number for comparison is quoted alongside its main one. It holds twenty-eight cases with a measurable claim about an effect, and in nine of them the main claim lacks a baseline in the same unit. Thirty-two percent, almost one in three — and the other side of it matters exactly as much: nineteen cases did quote the baseline, so the requirement is satisfiable.

**And a second number, which I ask you to remember separately: three cases produced no effect figure at all.** Waymo Via — Alphabet never disclosed the sum. Zipline — the frame carries the sensor's detection range, a property of the device rather than a result of using it. The Yandex Rover — what it leads with is lidar range, no less than thirty metres, and it was the regulator that set the figure: a condition of admission. These three stand in neither the numerator nor the denominator: there is nothing to ask a baseline of. A missing baseline and a missing number are different faults, and the second is worse: the first you can argue with, the second leaves nothing to discuss.

Examples from this very lecture. Symbotic — a backlog of more than five billion, but the cost of a comparable classical fulfillment center is never named. UPS ORION saves three to four hundred million a year, but the routing baseline before ORION was never disclosed. Apollo Go — seventeen million rides across twenty-two cities, but what share of those cities' taxi trips that is goes unsaid.

The absence of a baseline is a feature of the vendor-case genre, not a flaw of individual authors. And honestly: this lecture's own material went through the same count, and the finding doesn't spare its own cases.

Next to this count — the one that opened the lecture: three parks, a fifty-thousandfold difference. The two lines converge on one formula: for every number, ask for the baseline, the denominator, and the currency it was counted in.

[Transition to s47]

---

## s47 — Closing: three pictures, the answer by name + bridge to Lecture 14 · 1.5 min

[shift to a closing tone]

Let's return to the three pictures we started with — the answer by name.

**Cruise went bankrupt**: it violated ODD discipline and transparency with the regulator. Ten billion dollars ended within weeks after the cover-up.

**Waymo survived** — crawl-walk-run, a narrow ODD, Alphabet's patient capital. Five hundred thousand rides a week is the result of discipline, not superiority.

**Tesla Austin is only just beginning** — its mileage is two orders of magnitude smaller: a little over three million miles against more than three hundred million. It's too early to draw conclusions.

[slowly]

Recap: warehouse — a million; highway — ORION, more than twenty against the two hundred promised; city robotaxi — three thousand seven hundred ninety-one; last mile — Starship, Zipline and the Yandex rover apart; the emergency — machine learning blind by definition.

**In what environment do you work — and what follows from that for your AI stack?** The structure of the environment gives the answer.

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
