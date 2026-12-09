---
lecture: 13
title: "AI in Logistics and Transportation"
module: 3
duration_min: 161.3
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
pacing_target: "161.3 minutes — the sum of the `· N min` labels across the 52 speech sections, recounted on 2026-12-09 against the actual volume of the speech. Course owner decision: the slot was widened, the content was kept whole down to the word, and presentation-designer cut-order stays cancelled. The count comes from `rendered/pace13.py`, whose definition of a spoken word is pinned by a self-test. These labels mirror the RU ones under the course bilingual parity rule, and they were measured on the RU text: 14 153 spoken words, 87.7 words/min, 0 of 52 sections above the hard per-fragment ceiling of 95 words/min (`.claude/agents/speech-writer.md`). THE ENGLISH TEXT IS NOT MEASURED AGAINST ITS OWN VOLUME. The same material runs 17 183 spoken words in English — 21% longer in tokens. Against these mirrored labels English delivery comes out at 106.5 words/min overall, and 34 of the 52 sections break the 95 ceiling, the densest of them s29 at 123.0. English needs 183.1 minutes for its own volume, and 189.6 once every label is also held at the RU floor (a label never shortens). Budget an English delivery from those figures. The course target band of 70–80 words/min would demand more still."
strict_in_share: ">50% (failure cases + criteria + alternatives distributed across §1-§4)"
bridge_phrases: "4 dividers — each 'Section N of five'; soft bridge to Lecture 14"
slides_covered: [s01..s12, s12a, s13..s28, s28a, s29, s29a, s30, s30a, s31..s38, s38a, s39..s47]  # all 52 deck slides covered
notes: "Full rebuild to match deck.yaml v2 (issue #363, rework/architecture.md) — 52 slides instead of 41: keystone reform (cumulative map instead of the full ladder), 2 new groundings (s07, s37), 4 splits (s28/s28a, s29/s30, s31/s32, s44/s45), 3 cumulative closing maps replacing failure matrices (s13, s23, s35), a new throughline-count slide (s46); extra round 2026-12-08 — four sheets: s12a (BELAZ, speech section written 2026-12-08, 2.5 min), s29a, s30a, s38a. Direct translation of the RU speech.md rewrite — same structure, timings, and numbers."
parts: 3
part_files: [speech.en.md, speech-part2.en.md, speech-part3.en.md]
---

# Lecture 13. AI in Logistics and Transportation — Lecturer's Speech

**Duration:** 161.3 minutes by summing the section labels (52 slides). The labels were recounted on 2026-12-09 from the hard ceiling of 95 words/min per fragment, measured on the RU text: 14 153 spoken words, 87.7 words/min, no section above the ceiling. The former 90-minute slot (Lecture 7 precedent) no longer applies — the course owner widened the slot to fit the actual volume of the speech, and the content was kept whole. These labels mirror the RU ones under the bilingual parity rule, while the English text itself carries 17 183 spoken words and runs 106.5 words/min against them; read `pacing_target` before delivering in English.
**Slides:** 52 (41 content + 4 dividers + cover + lecture-map + glossary + keystone + Q&A pair + closing hero).
**Source of truth:** chapter v2 (3 parts) + `deck.yaml` v2-deckkit-rebuild + `slides/*.md` (52 files).

---

## Parts of this speech

The speech is split into three parts at section boundaries — the 600-line-per-document limit (CLAUDE.md "Document Size Limit"). Not a word of the speech itself changed in the split.

| Part | File | Slides | Sections |
|---|---|---|---|
| 1 — this one | `speech.en.md` | s01–s16 | 17 |
| 2 | [`speech-part2.en.md`](speech-part2.en.md) | s17–s30a | 17 |
| 3 | [`speech-part3.en.md`](speech-part3.en.md) | s31–s47 | 18 |

The frontmatter, the lecturer's preparation and the label sum (161.3 min across 52 sections) describe the whole speech and stay in this part. The "After the Lecture (for the lecturer)" section closes part 3.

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

## s01 — Hook · Three pictures side by side · 4.1 min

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

## s03 — Lecture route · 1.4 min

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

## s09 — Amazon Robotics · 3.7 min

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

## s11 — Port automation · 2.3 min

Port automation is the next category. Fully automated terminals exist: Maasvlakte II in Rotterdam, Long Beach LBCT, Yangshan in Shanghai. Vendors — ABB, Konecranes, ZPMC, with the latter holding about seventy percent of the STS-crane market.

The technology works. The container unloads automatically, rides a cart, and stacks automatically.

But in October 2024 the longshoremen's union went on strike — the ILA, the International Longshoremen's Association. I will give the headcount precisely, because it often gets inflated: union membership is about eighty-five thousand people, while the strike itself was carried out by more than forty-seven thousand workers across thirty-six ports. The main demand — stop further automation of East Coast ports. The potential damage from a prolonged strike — from three point eight to four and a half billion dollars a day; that is J.P. Morgan's estimate from late September 2024, and it is the highest of those published rather than an average. And the baseline straight away, otherwise the figure says nothing: three trillion dollars a year of trade passes through those ports — about eight point two billion a day. So the damage amounts to roughly half of a day's turnover. Remember this move: before arguing about a number, look at what it is being divided by.

**The technology is ready. It's economically advantageous. But labor politics blocks it.**

This is an important lesson: technological readiness doesn't equal adoption. The same technology, different outcomes across continents — in Europe individual countries negotiate with unions in advance. Adoption depends on the environment in the broad sense — not only the physical one, but the social one too.

[Transition to s12]

---

## s12 — KONUX rail + boundaries of level 1 · 2.9 min

Closing out level one. **KONUX** — predictive maintenance of railway switches on Deutsche Bahn. Here we have a rare case: the vendor disclosed which quantities it measures, and I'll name them, because the architecture shows through them. In the crossing (frog) area — acceleration and displacement. Under train load — vertical displacement, continuously; that's how voids and settlement are found. At the point machine and locking — electric current, pressure, vibration and weather. Separately, the wheel's trajectory through the frog is reconstructed. And the alerts are corrected for weather, temperature and train speed — specifically against false positives.

The training volume is named too: over five hundred million recorded train traces across more than ten countries, thirteen models. The claim is that 90% of service-affecting defects are detected in advance. What is not named is which thirteen models these are. Quantities disclosed, volume disclosed, method closed.

And the baseline on the other side, without which the gain reads inflated: Deutsche Bahn already runs its own diagnostics platform, DIANA, which monitors the point machines of twenty-eight thousand switches. KONUX arrives at an estate where classical diagnostics is already deployed, and the comparison has to be made against that. A mature use case, but adoption is slow — the same pilot purgatory as lecture eleven: the technology works, adoption is limited by the customer's bureaucracy.

Now, three boundaries of level one.

**First. Humanoid hype.** Tesla Optimus, Figure 02, UBTech Walker S1. By 2026 — all at the stage of pilots on tens of units, not production operation. Counterfactual: Amazon Sparrow and Vulcan do millions of picks a day at fifty to a hundred fifty thousand per unit, against a hundred to three hundred thousand for a humanoid. A specialized robot for a specialized task gives a better ROI.

**Second. Capital intensity.** Tens of millions per installation.

**Third. The "lights-out warehouse" myth.** A fully unstaffed warehouse for a broad assortment is a myth. A real broad-SKU warehouse needs a human for edge cases.

[Transition to s12a]

---

## s12a — The quarry: robotic overburden haulage at the Izykhsky open-pit mine · 5.2 min

The rails showed a mature learned layer in the section's most regulated environment. Now we move onto still more closed territory — an open-pit mine — and the finding here comes out with the opposite sign.

Before the case, let us separate two machines whose designations differ by one character. **BELAZ-7513R**, with a Latin R, is a robotic mining haul truck, one hundred thirty to one hundred thirty-six tonnes, a separate series in the factory catalogue. **BELAZ-7513Р**, with a Cyrillic Р, is a liquefied-natural-gas machine, the same one hundred thirty tonnes, with a driver in the cab; fifteen of those ship to the Kuzbass. The trade press transliterated the Cyrillic Р by its look, as a Latin letter, and the resulting designation travelled through reprints as one machine. So the fifteen Kuzbass trucks do not enter a discussion of autonomy. You can tell them apart only by checking the character's code point — a cheap trick, and it pays off.

The stage is called overburden haulage: an excavator in the face strips the rock above the coal seam, and the truck hauls it to the dump. The route is one kilometre three hundred fifty metres, the design speed limit forty-eight kilometres per hour, and no outsiders on the territory. One classical mode here, more than a century old: a driver in the cab, reading the situation with his eyes.

At the Izykhsky open-pit mine in Khakassia two such trucks have been working since twenty twenty-one, fleet numbers one hundred twenty and one hundred twenty-one. And here is the heart of the case. In the summer of twenty twenty-five the robotic section's service engineer said, word for word: the robots are incapable of learning, artificial-intelligence technology has not been built into them, and that is a requirement of industrial safety. Every step of the robot must be described and predictable. A fully specified machine was chosen here deliberately — it can be verified. The regulator demands every step be predictable, and a trained model, whose decision is explained by sample statistics, cannot meet that demand. Four years of development ran through programmers: passing oncoming traffic, crossing intersections, responding to traffic lights — someone wrote every skill by hand.

The hardware, meanwhile, is named in detail: lidars, radars, cameras, high-precision navigation, three onboard computers. The class of method is disclosed in no source — not the model architecture, not what is learned and what runs on rules, not the size of the training set. Remember it that way, without filling the gap by analogy.

The effect has been checked independently exactly once. The paper by Pascoe and co-authors, twenty twenty-two, examined nine hundred ninety-eight safety incidents at a single iron-ore open-pit mine in Western Australia, where autonomous and manual haul trucks worked on the same site: nine hundred sixty-eight incidents per million hours driven for the trucks with drivers, against eight hundred sixty-six for the driverless ones — minus ten and a half percent. Harm to the driver, the most frequent category in the manual operation, all but disappeared in the autonomous one: three cases against one hundred thirty-six. The human was taken out of harm's way, and that is measured. The most frequent incident for an autonomous machine is drifting out of its own assigned lane — forty-four percent of all cases. And the mandatory caveat: the site is Australian, the machines are Komatsu and Caterpillar. Attributing these numbers to BELAZ would mean committing precisely the error for which we have been taking vendors apart all evening.

The conclusion is short. Sixteen years of work produced two working machines — the same two that started at the neighbouring mine. A controlled environment removes almost everything that makes the highway hard, and creates no fleet by itself: the regulator forbids the learned part here, and there is no buyer for a third machine. **A necessary condition, and an insufficient one.**

[Transition to s13]

---

## s13 — Closing section 1: cumulative map · 2.1 min

Closing out section one — we're putting together a short cumulative map. Level one of the environment ladder is closed: the most controlled part of the transport-and-logistics chain, and here AI in 2026 works most maturely. The level's representative — a park of more than **a million** warehouse robots.

But maturity doesn't mean an absence of boundaries. Four questions to keep in your pocket.

First boundary — capital intensity: tens of millions per center, billions per terminal. The level is only accessible to large players. Second — OEM lock-in: what's the exit strategy, what does migration cost ten years from now? Third — the lights-out myth: what percentage of SKUs is handled without a human? Fourth — the seasonal distribution shift: what's the error rate at peaks, who pays for retraining?

The section's verdict — stated by architecture. Recognition has been learned here since the early twenties: the SKU at Sparrow, the aisle at Proteus and Locus, frog wear at KONUX. Fleet coordination became learned in twenty-five — DeepFleet: the fleet's travel time is 10% shorter, per the vendor's own claim. Execution runs on rules: inventory accounting, bin addressing, work orders to the crew, point machines. And on top of that architecture sit the four boundaries we have just listed: capital, OEM lock-in, lights-out as a myth for a broad assortment, and the seasonal shift.

Next — section two, the highway, where environment structure is already weaker, and the cost of error is a whole truck's cargo, not pennies from a warehouse misplacement.

[Transition to s14]

---

## s14 — Section 2 divider · 0.7 min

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

## s16 — Aurora Dallas-Houston · 10.3 min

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

