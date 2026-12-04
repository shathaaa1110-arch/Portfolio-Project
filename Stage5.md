# Thouq (ذوق) — Stage 5: Project Closure
 
Thouq helps a group choose a restaurant together from one invite link.
This report summarizes the results, compares them with the Project Charter, and records our lessons and retrospective highlights.
 
**Team:** Shatha Alanazi, Asim Alhubaishi, Hassan Alhuzali, Fahad Almidaj
 
| Deliverable | Link |
|---|---|
| Slide deck | [Docs/Stage5-Slides.pdf](Docs/Stage5-Slides.pdf) |
| Demo video | <https://youtu.be/DiofID6uBgw> |
| Live app | <https://thouq.onrender.com> |
| Earlier stages | [Project Charter](Docs/ProjectCharter.md) · [Technical Documentation](Docs/TechnicalDoc.md) · [Stage 4 report](Stage4.md) |
 
---
 
## 1. Results summary
 
### 1.1 What the MVP does
 
- **Browse without an account:** restaurant list, search, filters and details.
- **Organizer account:** sign-in with a phone number and an SMS code.
- **One invite link:** guests join in the browser with a name only. Members join by code.
- **Private answers:** each person sets cuisines, budget, distance and allergies, then marks themselves ready.
- **Group decision:** up to five suggestions within everyone's budget and distance, each with a written reason. Each person likes or skips each one, the result and ties are settled automatically, and the organizer can start a new round on the same link.
- **Sauce connector (added during closure):** Sauce, another team's chat project with Foodics, opens Thouq with the district and time filled in, then reads the outing's stage, counts and winner. Names, phone numbers and answers stay inside Thouq. Live since 3 December ([#188](https://github.com/shathaaa1110-arch/Portfolio-Project/pull/188)).
 
### 1.2 Key metrics
 
| Metric | Result |
|---|---|
| Planned tasks | 77 of 93 core tasks done (83%), and 55 of 57 development tasks (96%), on the board on 21 November |
| Automated tests | 678: 165 front-end, 147 back-end unit and 366 integration tests on a real PostgreSQL database. On 3 December, the back-end suite (513) and the front-end check (161) passed with no failures ([validation](Docs/Sauce-Connector-Validation.md)) |
| Bugs | 10 recorded, 10 fixed ([defect register #78](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/78)) |
| Delivery | 68 pull requests merged into `deployment`, 300+ commits from 19 September to 3 December, and 14 database migrations |
| Data | 33,784 restaurants in the live API (11 November) |
 
### 1.3 Results against the Project Charter
 
| Charter objective | Outcome | Status |
|---|---|---|
| **1.** Join with a shared code and submit preferences in under one minute, with no account | Guests join from the invite link with a name only. In the team's own runs this took about 30 seconds. This is an estimate, not a formal timing | Met, by estimate |
| **2.** Strictly exclude restaurants that break a stated constraint, and return exactly three options, each with a reason | Budget and distance are hard limits, with boundary tests in [#178](https://github.com/shathaaa1110-arch/Portfolio-Project/pull/178). Every option has a written reason. Two documented changes: up to five verified options instead of exactly three (D04), and allergies shown as one group warning instead of a filter | Met, with documented changes |
| **3.** Voting, tested with at least five real groups, faster than a group chat | Voting is built. We ran the journey many times, mostly as a team, some runs with classmates and mentors, and once with a real group in Stage 4 ([#26](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/26#issuecomment-7064465954)). We did not run a structured five-group study, so we did not measure the speed against a chat | Partly met |
 
Other changes from the Charter, recorded in the [18 October scope update](Docs/ReleaseScopeUpdate-2026-10-18.md):
organizer accounts with an SMS code (D01), saved groups deferred (D03), and the App Store still out of scope because the iPhone build ([#58](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/58)) was not ready.
The Sauce connector was not in the Charter.
 
---
 
## 2. Lessons learned and retrospective highlights
 
Our retrospectives were individual: after every sprint, each member reviewed their own work, and the results were recorded in [Stage 4, section 6](Stage4.md#6-retrospectives-task-3).
This section brings them together under the three guiding questions.
 
### What worked well, and why?
 
- **CI from the first week.** Every pull request ran the front-end checks, unit tests and integration tests on a real database, so problems showed up before the merge.
- **Small, reviewed pull requests.** Each one was linked to one task and reviewed by a member from another area.
- **One branch connected to deployment.** The live app always matched the merged code.
- **Testing real conditions.** Real iPhones and a guest browser found a join bug the automated tests missed, and integration tests prove that when two people take the last seat at once, only one gets in.
 
### What challenges did we face, and how did we resolve them?
 
- **The scope changed after the Charter.** We wrote 16 decisions into one scope update on 18 October, and the plan grew from two sprints to four.
- **Testing and merging came late.** QA started after the features, and 10 pull requests were merged on 11 November alone. A recovery plan on 18 November ([#172](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/172)) put the core journey and its tests first.
- **The last sprint was overloaded.** We deferred push notifications in the app (the API side is done in [#167](https://github.com/shathaaa1110-arch/Portfolio-Project/pull/167)) and moved closure work to Stage 5.
- **Sometimes no restaurant suits everyone.** Thouq shows only verified matches, even none, and the organizer can start a new round on the same link (D04, D11).
 
### How can we improve in future projects?
 
- Meet for a short team retrospective at the end of each sprint, instead of reviewing alone.
- Start QA when the feature pull request opens, and merge during the sprint, not in the last days.
- Test with real groups during development. We planned the five-group study for closure and did not run it.
- When a decision changes the scope, update the Charter and the Technical Documentation at the same time.
 
---
 
## 3. Known limits and next steps
 
**Known limits:** push notifications are not in the app yet; seating needs are saved but not used in the ranking; allergies are a warning, not a filter; restaurant cards have no real photos; our side of the Sauce connector has not been tested from inside Sauce.
 
**Next steps:** real photos or logos on restaurant cards, a signed iPhone build with push notifications, an end-to-end test from inside Sauce, and a structured test with five real groups.
 
