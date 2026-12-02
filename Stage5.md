# Thouq (ذوق) — Stage 5: Project Closure

Thouq is an Arabic app that helps a group choose a restaurant together.
This report closes the project: what the MVP delivers, how it compares with the Project Charter,
what we learned, and the highlights of our team retrospective.

**Team:** Shatha Alanazi, Asim Alhubaishi, Hassan Alhuzali, Fahad Almidaj

## Deliverables

| Deliverable | Link |
|---|---|
| Final report | This document |
| Presentation slide deck | [Docs/Stage5-Slides.pdf](Docs/Stage5-Slides.pdf) |
| Live presentation and demo | Live app: <https://thouq.onrender.com> · API: <https://thouq-api.onrender.com/api/v1/health> |
| Earlier stages | [Project Charter](Docs/ProjectCharter.md) · [Technical Documentation](Docs/TechnicalDoc.md) · [Stage 4 report](Stage4.md) |
| Source and tracking | [Repository](https://github.com/shathaaa1110-arch/Portfolio-Project) · [Project board](https://github.com/users/shathaaa1110-arch/projects/1) |

## Contents

1. [Results summary](#1-results-summary)
2. [Results against the Project Charter](#2-results-against-the-project-charter)
3. [Lessons learned](#3-lessons-learned)
4. [Team retrospective highlights](#4-team-retrospective-highlights)
5. [Known limits and next steps](#5-known-limits-and-next-steps)

---

## 1. Results summary

### 1.1 What the MVP does

- **Browse without an account:** public restaurant list, search, filters by cuisine and district, and restaurant details.
- **Organizer account:** sign-in with a phone number and an SMS code, saved preferences and location, saved restaurants and personal suggestions.
- **Outings:** the organizer creates an outing and shares an invite link. Members join by code. Guests join in a browser with a name only, with no account and no app to install.
- **Private answers:** each person sets cuisines, a budget, a distance and allergies for the outing, then marks themselves ready.
- **Group decision:** suggestions that respect everyone's budget and distance, each with a written reason. The group votes on one restaurant at a time, the result and ties are settled automatically, and the organizer can start a new round in the same outing.

### 1.2 Key metrics

| Metric | Result | Source |
|---|---|---|
| Core tasks done | 77 of 93 (83%) across four sprints | Board on 21 November, day 6 of 14 in Sprint 3 |
| Development tasks done (`FE`, `BE`, `DB`) | 55 of 57 (96%). Open: push notifications in the app (deferred) and the restaurant data report | Board on 21 November |
| Automated tests | 627 passed, 0 failed: 139 back-end unit, 338 integration on PostgreSQL (passed twice in a row), 150 front-end | [CI run of 21 November](https://github.com/shathaaa1110-arch/Portfolio-Project/actions/runs/44918019949) |
| Bugs | 10 recorded, 10 fixed. The last fix ([#178](https://github.com/shathaaa1110-arch/Portfolio-Project/pull/178)) was merged on 21 November | [Defect register #78](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/78) |
| Pull requests | 63 merged at the Stage 4 snapshot on 21 November. 5 more were merged into `deployment` after it, by 25 November (#178, #180, #184, #185, #186) | Stage 4 report and repository history |
| Restaurant data | 33,784 restaurants returned by the live API | Live API check, 11 November |
| Database | 13 versioned migrations | Repository |

The full outing journey passed on real iPhones and in a guest browser
([QA-09 #36](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/36#issuecomment-7064391825)).
After 21 November the team also merged the onboarding screens with the Haila character, the app icon and a fix to the invitation layout.

---

## 2. Results against the Project Charter

### 2.1 Objectives

| Charter objective | What the Charter asked for | Outcome | Status |
|---|---|---|---|
| **1 · State what you want with little effort** | Join with a shared code and submit preferences in under one minute, with no account | A guest joins from the invite link with a name only. Members join by code. In the team's tests, opening the link and submitting preferences took about 15 to 20 seconds | Met |
| **2 · Recommendations the group can accept** | Strictly exclude restaurants that break a stated constraint, rank the rest, and return exactly three options, each with a written reason | Budget and distance are hard limits that are never relaxed, and a restaurant with an unknown required fact is excluded. Boundary tests for both limits were merged in [#178](https://github.com/shathaaa1110-arch/Portfolio-Project/pull/178). Every option shows a written reason. Two targets changed: see 2.2 | Met, with documented changes |
| **3 · A faster group decision** | In-app voting and confirmation, tested with at least five real groups during closure | Voting, the automatic result and a new round are built. We ran the full journey many times, mostly on the team's own phones, and some runs included classmates and our mentors during review sessions. One real group also tested the invitation and preferences in Stage 4 ([QA-05 #26](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/26#issuecomment-7064465954)). We did not run a structured study with five groups, so we did not measure whether groups decide faster than in their usual chat | Partly met: voting built and tried by real people, no structured study |

### 2.2 Changes from the Charter

The scope was reviewed and approved again on 18 October
([Release scope update](Docs/ReleaseScopeUpdate-2026-10-18.md)). The first Charter was too small in some parts and too large in others.

| Charter said | The MVP does | Source |
|---|---|---|
| No accounts and no sign-in | The organizer has an account with an SMS code. Browsing and guest participation need no account | Approved decision D01 |
| Exactly three options | Shows only verified matches, so a round can have fewer than three, or up to five | Approved decision D04: never fill the list with places that break a limit |
| Strictly exclude any restaurant that breaks a stated allergy | Allergies are shown to the group as one combined warning, without names. They are not used as a filter | Technical Documentation: the app does not filter by allergens and does not promise that a restaurant is safe |
| Saved groups (Stage 3 design) | Deferred | Approved decision D03 |
| Publishing to the app stores: Won't Have | Still out of scope. The installed iPhone build was not ready in time | Release task [#58](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/58) |

The plan also grew from two sprints to four (18 October to 29 November).

---

## 3. Lessons learned

### 3.1 What went well, and why

- **CI from the first week.** Every pull request ran front-end checks, back-end unit tests and integration tests on a real PostgreSQL database. Problems were found before the merge, not in the demo.
- **Small pull requests with cross-area reviews.** Each pull request was linked to one task and reviewed by a member from another area. Reviews caught problems early.
- **One branch connected to deployment.** Every merge into `deployment` was deployed to Render, so the live app always matched the merged code.
- **Testing on real devices.** Testing on iPhones and in a guest browser found the "Unmatched Route" bug when a guest joined. The automated tests did not find it.
- **Re-approving the scope early.** The 18 October review gave us a plan we could finish, instead of following a Charter that no longer matched the product.

### 3.2 Challenges, and how we addressed them

| Challenge | How we addressed it |
|---|---|
| QA tasks started after the features, so the API journey tests moved from Sprint 2 to Sprint 3 | A recovery plan on 18 November ([#172](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/172)) focused the team on the core journey and its tests. The tests were merged on 21 November ([#177](https://github.com/shathaaa1110-arch/Portfolio-Project/pull/177)) |
| Many pull requests were merged at the end of a sprint: 10 were merged into `deployment` on 11 November alone | We agreed to merge earlier in the sprint |
| Sprint 3 held features, final QA, release and the presentation together | Push notifications in the app were deferred (the API side is done in [#167](https://github.com/shathaaa1110-arch/Portfolio-Project/pull/167)), and closure work moved to Stage 5 |
| The first device test did not record the build version | Every defect now records the device, the version, the steps and the retest |
| The Charter, the release scope update and the Technical Documentation did not always agree, for example on allergies | This report lists every difference between the Charter and the MVP in section 2.2 |

### 3.3 What we would do differently

- Start the QA task when the feature pull request opens, not after the merge.
- Merge small pieces during the sprint instead of in the last days.
- Keep MVP acceptance separate from closure work.
- Test with real groups during development. We planned the five-group study for closure and did not run it.
- When a decision changes the scope, update the Charter and the Technical Documentation at the same time.
- Keep short written notes of check-ins. Our written record was the board and the issues only.

---

## 4. Team retrospective highlights

Our retrospectives were individual: after every sprint, each member reviewed their own work, and the results were recorded in our four sprint retrospectives ([Stage 4, section 6](Stage4.md#6-retrospectives-task-3)).
This section brings those reviews together under the three guiding questions of Stage 5.

**What worked well as a team?**

- Clear owners for each area: front-end, back-end, database and QA, and project management.
- Reviews across areas: everyone read code outside their own layer.
- The board gave one shared view of who owns what, and the weekly review moved work when someone was blocked.

**What challenges did we face, and how were they resolved?**

- Late merges and late testing, resolved with the 18 November recovery plan.
- An overloaded final sprint, resolved by deferring push notifications and moving closure work to Stage 5.
- Scope that changed after the Charter, resolved by the 18 October review.

**How can we improve collaboration in the future?**

- Meet for a short team retrospective at the end of each sprint, instead of reviewing alone, so problems are discussed while they can still be fixed.
- Start the QA task when the feature pull request opens.
- Merge earlier in the sprint.
- Finish QA before starting new features, and keep MVP acceptance separate from closure work.

---

## 5. Known limits and next steps

**Known limits today**

- Push notifications are not in the iPhone app yet. The API side is done.
- The API runs on a free Render instance, so the first request after a quiet period can take up to a minute.
- Restaurant cards use an illustration for each cuisine, because the dataset has no photos.

**Next steps**

| Next | Later | Future idea |
|---|---|---|
| A native iPhone build and push notifications in the app | Saved groups that go out again and again, with attendance for each outing | Reservations through restaurant partners, and real photos on restaurant cards |
