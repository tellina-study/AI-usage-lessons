---
lecture: 13
title: "AI in Logistics and Transportation — lecturer's speech, part 3"
type: speech
part: 3
parts: 3
parent: speech.en.md
slides_covered: [s31..s38, s38a, s39..s47]
---

# Lecturer's Speech · Lecture 13 · part 3 of 3

This is part 3 of the Lecture 13 speech, slides s31–s47 (18 sections), plus the closing "After the Lecture (for the lecturer)" section. Back — [part 2](speech-part2.en.md), slides s17–s30a. To the start — [part 1](speech.en.md), slides s01–s16: frontmatter and lecturer's preparation.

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
