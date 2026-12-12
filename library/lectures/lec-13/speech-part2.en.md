---
lecture: 13
title: "AI in Logistics and Transportation — lecturer's speech, part 2"
type: speech
part: 2
parts: 3
parent: speech.en.md
slides_covered: [s17..s28, s28a, s29, s29a, s30, s30a]
---

# Lecturer's Speech · Lecture 13 · part 2 of 3

This is part 2 of the Lecture 13 speech, slides s17–s30a (17 sections). Back — [part 1](speech.en.md), slides s01–s16: it holds the frontmatter for the whole speech and the lecturer's preparation. Forward — [part 3](speech-part3.en.md), slides s31–s47.

---

## s17 — Mobileye + KamAZ · 4 min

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

## s21 — Trucker shortage false framing · 4.7 min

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

## s22 — Starsky Robotics: a first-person failure analysis · 1.8 min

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

## s23 — Closing section 2: cumulative map · 3.7 min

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

## s25 — Waymo survivor · 4.2 min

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

## s28 — Tesla Robotaxi Austin · 6 min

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

## s28a — Four different miles · 4.4 min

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

## s29 — Level 4: Starship — the last mile on the sidewalk · 3.7 min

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

## s29a — Starship: the fleet, delivery economics and the exit from US campuses · 5.7 min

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

## s30 — Level 4: Zipline — the last mile in the air · 5.8 min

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

## s30a — The Yandex Rover: the minimum sensor suite was written by Decree No. 1247 · 4.9 min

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

