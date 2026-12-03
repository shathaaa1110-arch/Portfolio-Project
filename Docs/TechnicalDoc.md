# Thouq · Technical Documentation

## Sauce connector — 3 December 2026

Local implementation on top of `deployment` at `5938492`; not a confirmed live release.
Two public GET endpoints issue a prefilled creation link and read the current outing
summary using a private random reference. `outings.connector_ref` is nullable and
unique (migration `0014_connector_ref`). Outing creation and the existing participant
flow keep their authentication rules. Voting exposes its shared read-only result
function through `services/voting/__init__.py`; the connector selects only approved
summary fields. No booking action or personal participant data is exposed.
See the [API contract](Sauce-Connector-API.md), [Arabic guide](Sauce-Connector.ar.md)
and [validation record](Sauce-Connector-Validation.md). Earlier dated entries retain
their original source versions.

## Restaurant search, details and Arabic alignment — 17 November 2026

Public browsing now has a separate `/search` conversation with Haila: food or restaurant name, then district, then results. It uses the existing `search`, `cuisine` and `district_id` parameters before pagination. Answers can be edited or cleared. Home keeps its header and Today pick.

Opening a card fetches public `GET /restaurants/{id}`. Full-screen details show the current rating, review count, estimated price, description, hours and district, with a safe-area header and fixed maps action. Missing information, loading, errors, retry and 404 are explicit. Closing details preserves list state and filters. Arabic text defaults to right alignment; explicit centered text and Latin codes keep their styles.

No backend, algorithm, database, ERD or module-dependency changes. The outing creation flow and navigation history are unchanged. Validation: TypeScript, architecture boundaries and 134 tests passed; browser checks used real public reads and simulated failures, with iPhone 17 Simulator visual checks. See [the Arabic guide and file map](Restaurant-Discovery.ar.md). A branch change does not mean deployment.

Portfolio Project · Stage 3

| | |
|---|---|
| Project | Thouq (ذوق), a group dining planner |
| Team | Shatha Alanzi, Asim Alhubaishi, Hassan Alhuzali, Fahad Almidaj |

## Current integration status — 15 November 2026

Baseline: `deployment` at `92412ee`. The [documentation index](README.md) identifies
current guides and historical evidence. The frontend flow is documented in
[Session-Flow.ar.md](Session-Flow.ar.md), with remaining acceptance in
[Sprint-2-3-Frontend.ar.md](Sprint-2-3-Frontend.ar.md).

Frontend #159/#157/#161 and backend/database #170 are merged. Same-outing retries
use migration `0012_outing_rounds`, a current round ID, preserved membership and
preferences, fresh readiness and separate votes. The current API requires
`round_id`; builds must set `EXPO_PUBLIC_SESSION_ROUNDS_ENABLED=true`.
See the [round contract](Session-Retry-Contract.md). Passing CI is separate from
organizer/guest acceptance on real devices.

Backend #168 supports restaurant details and district/cuisine filters; the frontend
still needs to consume them. Backend #166 supports leaving/removal, and #167
supports push delivery; the respective frontend controls and native registration
are still pending. #169 returns `invite_url` in state, but consistent sharing from
all frontend entry points is still pending. PR #171 is not in this baseline.

The home action selection, personal recommendation list and account-scoped location
memory are implemented. Editing preferences returns to the existing Home without
requesting GPS again automatically. No architecture or ERD change is introduced by
this documentation cleanup; existing round tables are described below.

## Implemented session frontend — 10 November 2026

The implemented flow is create → invitation/join → private outing preferences and
explicit readiness → Haila generation screen → one restaurant at a time, Like or
Pass → review saved choices → the server's final result. The generation screen
lasts for the actual request and state refresh, supports reduced motion, and exits
on failure or an empty plan without relaxing participants' limits.

The frontend integrates the voting requests and ordered save/retry hook from #161.
The backend voting routes from #158 are merged in deployment. Votes save immediately;
the last required answer settles the round automatically. An organizer can end early
through a confirmation, only after local pending votes are saved. Missing answers do
not count as Pass. The server resolves ties by recommendation rank and item ID; no
client timer or tie-break screen is implemented. GET result supplies the winner or
no-winner reason. The UI never calculates a winner itself.

The existing engine uses the selected district center, not a participant midpoint.
Allergies remain a warning and seating requirements are stored, not used as a filter.
The initial frontend integration reused existing votes and outing state. The current
backend additionally uses the round tables and ownership from migration 0012.
Public feature imports are declared in architecture.json (sessions → voting).

The cream/green identity and shared Arabic type remain. Large repeated hero panels
are replaced by compact summaries, participant details in a sheet, and fixed actions.
See [the Arabic flow, API mapping, source files and validation limits](Session-Flow.ar.md).
Broader product diagrams include future scope; they do not imply every story is built.

## Contents

0. [User stories and mockups](#0-user-stories-and-mockups)
1. [System architecture](#1-system-architecture)
2. [Components, classes, and database design](#2-components-classes-and-database-design)
3. [Sequence diagrams](#3-sequence-diagrams)
4. [API Specifications](#4-api-specifications)
5. [Source control management](#5-source-control-management)
6. [Quality assurance](#6-quality-assurance)

---

## 0. User stories and mockups

### Terms

| Term | Meaning |
|---|---|
| Group | A saved set of people who go out together. It stays after an outing ends. |
| Outing | One occasion: a name, a time, a meeting area, and the people taking part. Each outing has its own preferences, plan, vote, and result. An outing is either a one-off session or one of a saved group's outings. |
| Session | A one-off outing that does not belong to a saved group. |
| Plan | The list of suggested restaurants for one outing. |
| Registered user | A person with an account (name and phone number). |
| Organizer | The registered user who created the session or the group and runs it. |
| Member | A registered user who joined a group. Membership is permanent. |
| Guest | A person without an account who joins one outing with a name only. |
| Participant | An organizer, member, or guest taking part in an outing. |

### Original design decisions — historical context

The list and original stories below preserve the Stage 3 design. Saved groups,
automatic generation and timed tie voting are not current implemented behavior.
For the current direct-session flow use [Session-Flow.ar.md](Session-Flow.ar.md),
the integration status above and the implemented API sections. Do not infer
completion from these original design stories.

- **Accounts:** Users sign up with their name and phone number and log in with a one-time verification code. There are no passwords.
- **Two ways to decide:** A one-off session is created directly, shared by its code, and keeps no member list afterwards. A saved group keeps its members, and its organizer can start new outings in it. Both go through the same four stages.
- **Saved groups:** A member joins a group once. The organizer can start a new outing without re-inviting members.
- **First outing:** Creating a group starts its first outing automatically. The plan, the vote, and the invite link belong to the outing, not to the group.
- **New outings and attendance:** When the organizer starts a new outing in a saved group, every member, including the organizer, receives a notification and confirms whether they are coming. Only those who confirm take part in the plan and the vote. A member who does not respond is not included, but can still confirm until voting starts. There are no automatic reminders in the first version.
- **Invite link:** One link per outing, carrying a four-character invite code of letters and digits. The link opens the app if it is installed; otherwise it opens a web page where a guest can join without installing anything. The code can also be typed in the app. A registered user who joins a group's outing becomes a permanent member of that group; in a one-off session nobody becomes a member. A guest joins that outing only. Joining from the link counts as confirming attendance.
- **Web version:** Built from the same code as the mobile app with Expo, and limited to the guest path: joining, entering preferences, viewing the plan, voting, and seeing the result. Registered users use the mobile app.
- **Guests:** Guests have no account, join with a name only, and need a new link for each outing unless they sign up.
- **Size:** Up to 8 people, including the organizer, in a session or a group. When it is full, a message says so.
- **Language and appearance:** The first version is in Arabic with a light theme. English and a dark theme are designed but left for a later version.
- **Preferences:** For each outing a participant sets liked cuisines, a budget range, a maximum distance, and any allergies, restrictions, or seating needs. Editing them for an outing is optional, applies to that outing only, and does not change the account. There is no list of rejected cuisines: a participant rejects a place by passing on it during the vote.
- **Allergies:** Shown to the group as one combined warning for the outing, without the names of the people concerned, on the voting and result screens. The app does not filter restaurants by allergens and does not guarantee that a restaurant is safe. The preferences screen tells the participant that the allergy will be shown this way before they enter it.
- **Privacy of answers:** A participant's cuisines, budget, and distance limit are not shown to other participants. They are used only to build the plan.
- **Outing settings:** When starting an outing, the organizer gives it a name and sets the time and the meeting area. These apply to the whole group. The time decides which meal the restaurants must suit, and distances are measured from the centre of the meeting area, so no participant has to share a location.
- **Distance:** Restaurant cards show the straight-line distance from the meeting area, not travel time.
- **Restaurant cards:** A card shows an illustration for the restaurant's cuisine instead of a photo, because the restaurant data has no photos. It also shows the cuisine, price level, distance, and a match percentage, which is the recommendation engine's score for that place from 0 to 100. Rating and opening hours appear only when the data has them.
- **Stages:** An outing moves through four stages, shown at the top of every screen: invite, preferences, vote, and result. The organizer starts the preferences stage. People can still join during the invite and preferences stages; joining closes when voting starts.
- **Plan:** Generated automatically when the last participant marks their preferences as ready. The organizer can start voting earlier; a participant who has not entered preferences is left out of the plan's calculation but can still vote.
- **Notifications:** Push notifications are sent when a new outing starts in a group, when voting starts, and when the result is announced. The same information is shown inside the app for anyone who has notifications turned off.
- **Voting:** Each participant goes through the suggested restaurants one card at a time and gives each a like or a pass. An answer can be changed until voting ends. Voting ends on its own when every participant has answered every card; the organizer can end it earlier, and the answers given so far are counted. The restaurant liked by the most participants wins, and the result shows the share of participants who liked it. In a tie, every participant casts one final vote between the tied restaurants within 30 seconds, and the result stays hidden until the end. If the final vote is also tied, or the time runs out with no majority, the restaurant ranked highest by the recommendation engine wins.
- **Recommendation:** A rule-based algorithm inside the back-end. It filters places by the outing's time and meeting area, by the lowest budget ceiling in the group, and by the shortest distance limit in the group. It then scores each place by how well its cuisine matches every participant and returns a short, varied list.
- **Restaurant data:** The team's Riyadh restaurants dataset (version 1, prepared 29 September 2026). It is a snapshot and does not update automatically. The app suggests only places marked as open.

### Prioritized user stories

Stories are prioritized with the MoSCoW method: Must Have, Should Have, Could Have, and Won't Have.

#### Must Have

20 stories the app cannot work without.

| # | Title | Role | User story |
|---|---|---|---|
| 1 | Sign up | New user | As a new user, I want to sign up with my name and phone number, so that I can create or join outings and keep my preferences saved. |
| 2 | Log in | Registered user | As a registered user, I want to log in with a verification code sent to my phone, so that I can access my account without a password. |
| 3 | Save preferences | Registered user | As a registered user, I want to save my taste preferences and allergies, so that I don't have to re-enter them every time. |
| 4 | Create a session | Organizer | As an organizer, I want to create a session with a name, a time, and a meeting area, so that I can bring people together to decide where to eat. |
| 5 | Invite | Organizer | As an organizer, I want to share the session's code or link, so that people can join quickly. |
| 6 | Join | Registered user | As a registered user, I want to join an outing with its code or link, and become a member when it belongs to a group, so that I can take part in the decision. |
| 7 | Join as a guest | Guest | As a guest, I want to join an outing from the link using only my name, without an account, so that I can take part quickly. |
| 8 | Outing preferences | Organizer, Member | As an organizer or member, I want to see my saved preferences and edit them for this outing if needed, so that they fit the outing without changing my account. |
| 9 | Guest preferences | Guest | As a guest, I want to enter my preferences and allergies for this outing, so that the group takes them into account. |
| 10 | Run the stages | Organizer | As an organizer, I want to see who has joined and who is ready, and to start the preferences round or the vote without waiting for everyone, so that the group keeps moving. |
| 11 | Get the plan | Participant | As a participant, I want restaurant suggestions that match everyone's preferences to appear once everyone is ready, with the group's allergies shown as a warning, so that we can choose with everyone's needs in mind. |
| 12 | Vote | Participant | As a participant, I want to go through the suggested restaurants, like or pass on each one, and change my answer until voting ends, so that my opinion counts. |
| 13 | End voting early | Organizer | As an organizer, I want to end voting before everyone has finished, so that one person's delay does not hold up the group. |
| 14 | Tie-break | Participant | As a participant, I want to cast one final vote when the top restaurants are tied, so that the group settles the tie fairly. |
| 15 | See the result | Participant | As a participant, I want to see the winning restaurant as soon as voting ends, so that I know where we are going. |
| 16 | Create a group | Organizer | As an organizer, I want to create and name a group, so that the same people can decide together again without being re-invited. |
| 17 | My groups | Organizer, Member | As an organizer or member, I want to see my saved groups and their outings, so that I can return to them easily. |
| 18 | Start a new outing | Organizer | As an organizer, I want to start a new outing in my saved group, so that we can decide again without re-inviting everyone. |
| 19 | Confirm attendance | Organizer, Member | As an organizer or member, I want to be told when a new outing starts in my group and confirm whether I am coming before voting starts, so that the plan and the vote include only the people attending. |
| 20 | Attendance responses | Organizer | As an organizer, I want to see who has confirmed, who has declined, and who has not responded, so that I know who is coming before voting starts. |

#### Should Have

6 stories that add real value, but the app works without them.

| # | Title | Role | User story |
|---|---|---|---|
| 21 | Recommendation reason | Participant | As a participant, I want to open a suggested restaurant and see why it was recommended, so that I can trust the suggestion. |
| 22 | Browse and search | Registered user | As a registered user, I want to browse restaurants and search them by name, so that I can see the available options. |
| 23 | Personal recommendation | Registered user | As a registered user, I want suggestions based on my saved preferences, my budget, and a distance from where I am, so that I know what suits me when I am deciding alone. |
| 24 | Remove people | Organizer | As an organizer, I want to remove a member or guest, so that only the intended people stay in the outing or the group. |
| 25 | Member notifications | Member | As a member, I want a notification when voting starts and when the result is announced, so that I don't miss either. |
| 26 | Restaurant location | Participant | As a participant, I want to open the winning restaurant's location in Google Maps, so that I can get there easily. |

#### Could Have

6 stories to add if time allows.

| # | Title | Role | User story |
|---|---|---|---|
| 27 | Guest notifications | Guest | As a guest, I want to receive a notification when voting starts or the result is announced while the app is closed, so that I don't miss it. |
| 28 | Sign up after the outing | Guest | As a guest, I want to create an account after the outing, so that I keep my history and can be added to a group. |
| 29 | Save restaurants | Registered user | As a registered user, I want to save a restaurant to a list, so that I can find it again. |
| 30 | Taste summary | Registered user | As a registered user, I want to see how many choices I have made and which cuisines I like most, so that I understand my own taste. |
| 31 | Mood | Registered user | As a registered user, I want to pick a mood (something new, something comforting, a hearty feast, or light and healthy) for a personal recommendation, so that the suggestions fit how I feel. |
| 32 | Tourist guide | Visitor | As a visitor, I want a simple guide to Saudi dishes and nearby places that serve them, so that I know what to try. In Arabic in the first version. |

#### Won't Have

Out of scope for the first version.

- Ordering food or delivery through the app.
- Restaurant reservations.
- Payment options for an outing (splitting the bill, a draw, or one person covering it). Planned for a later version.
- Processing payments or transferring money through the app.
- Filtering restaurants by allergens or guaranteeing that a restaurant is safe.
- Restaurant photos from an external source such as Google Places, and photo galleries. Planned for a later version.
- Travel time to a restaurant.
- English and a dark theme. Designed, and planned for a later version.
- Searching for a dish.
- A recommendation engine that learns from past choices.
- Cities other than Riyadh.

### Mockups

The screens are designed in Figma: [Thouq design file](https://www.figma.com/design/w1p7AhzqMQEKJsgcAueoZl/Thouq?node-id=0-1). The first version is built in Arabic with the light theme; the English and dark variants in the file are for a later version. The images below are the Arabic light screens, stored in `Docs/mockups/`.

#### Getting started

| | | |
|:---:|:---:|:---:|
| <img src="mockups/01-splash.png" width="200" alt="Splash"><br>Splash | <img src="mockups/02-sign-up.png" width="200" alt="Sign up"><br>Sign up | <img src="mockups/03-verification-code.png" width="200" alt="Verification code"><br>Verification code |
| <img src="mockups/04-location.png" width="200" alt="Location"><br>Location | <img src="mockups/05-taste-preferences.png" width="200" alt="Taste preferences"><br>Taste preferences | <img src="mockups/06-home.png" width="200" alt="Home"><br>Home |

#### Deciding together

| | | |
|:---:|:---:|:---:|
| <img src="mockups/07-create-session.png" width="200" alt="Create session"><br>Create session | <img src="mockups/08-join-with-code.png" width="200" alt="Join with code"><br>Join with code | <img src="mockups/09-waiting-room.png" width="200" alt="Waiting room"><br>Waiting room |
| <img src="mockups/10-preference-collection.png" width="200" alt="Preference collection"><br>Preference collection | <img src="mockups/11-vote.png" width="200" alt="Vote"><br>Vote | <img src="mockups/12-live-consensus.png" width="200" alt="Live consensus"><br>Live consensus |
| <img src="mockups/13-tie-breaker.png" width="200" alt="Tie-breaker"><br>Tie-breaker | <img src="mockups/14-winner.png" width="200" alt="Winner"><br>Winner | <img src="mockups/15-restaurant-details.png" width="200" alt="Restaurant details"><br>Restaurant details |

#### Saved groups

| | | |
|:---:|:---:|:---:|
| <img src="mockups/16-my-groups.png" width="200" alt="My groups"><br>My groups | <img src="mockups/17-group-details.png" width="200" alt="Group details"><br>Group details | <img src="mockups/18-attendance-request.png" width="200" alt="Attendance request"><br>Attendance request |

#### On your own

| | | |
|:---:|:---:|:---:|
| <img src="mockups/19-personal-recommendation.png" width="200" alt="Personal recommendation"><br>Personal recommendation | <img src="mockups/20-finding-matches.png" width="200" alt="Finding matches"><br>Finding matches | <img src="mockups/21-saved-and-profile.png" width="200" alt="Saved and profile"><br>Saved and profile |

#### Tourist guide (Could Have)

| | | |
|:---:|:---:|:---:|
| <img src="mockups/22-tourist-explore.png" width="200" alt="Explore Saudi food"><br>Explore Saudi food | <img src="mockups/23-tourist-dish-guide.png" width="200" alt="Dish guide"><br>Dish guide | <img src="mockups/24-tourist-restaurant.png" width="200" alt="Restaurant guidance"><br>Restaurant guidance |

#### Screen status

Every screen in the first version is designed. Some still need the changes agreed in the key decisions; the status column lists them. The images show the screens as they are in Figma today.

| Screen | Image | Stories | Status |
|---|---|---|---|
| Splash | `01-splash.png` | | Designed |
| Sign up | `02-sign-up.png` | 1 | Designed; the name field is labelled "session name" and should read "name" |
| Verification code | `03-verification-code.png` | 1, 2 | Designed |
| Location | `04-location.png` | 23 | Designed; moves from onboarding to the first use of the personal recommendation, as the key decisions state |
| Taste preferences | `05-taste-preferences.png` | 3 | Designed |
| Home | `06-home.png` | 22, 23 | Designed |
| Create session | `07-create-session.png` | 4 | Designed |
| Join with code | `08-join-with-code.png` | 6, 7 | Designed |
| Waiting room | `09-waiting-room.png` | 5, 10 | Designed |
| Preference collection | `10-preference-collection.png` | 8, 9 | Designed; needs the organizer's "Start voting now" button, a seating-needs field, and the allergy sentence |
| Vote | `11-vote.png` | 11, 12 | Designed; needs the allergy banner and a cuisine illustration in place of the photo |
| Live consensus | `12-live-consensus.png` | 12, 13 | Designed; needs the organizer's "End voting now" button |
| Tie-breaker | `13-tie-breaker.png` | 14 | Designed |
| Winner | `14-winner.png` | 15, 26 | Designed; needs the allergy banner |
| Restaurant details | `15-restaurant-details.png` | 21, 26 | Designed; the photo gallery is replaced by one illustration |
| My groups | `16-my-groups.png` | 16, 17 | Designed |
| Group details | `17-group-details.png` | 18, 20, 24 | Designed |
| Attendance request | `18-attendance-request.png` | 19 | Designed |
| Personal recommendation | `19-personal-recommendation.png` | 23, 31 | Designed |
| Finding matches | `20-finding-matches.png` | 23 | Designed; the travel-time line is removed, because the first version shows distance only |
| Saved and profile | `21-saved-and-profile.png` | 29, 30 | Designed; the accuracy percentage is removed |
| Tourist guide (three screens) | `22` to `24` | 32 | Designed; Could Have |

## 1. System architecture

Thouq follows a client-server architecture with three layers: a client app (mobile, with a web version for guests), a REST API, and a relational database. External services send the login code and push notifications. The optional Sauce connector accepts link/status requests; Thouq does not call Sauce or perform bookings.

```mermaid
flowchart TB
    App["Thouq app<br/>React Native, Expo<br/>iOS, Android, and web"]

    subgraph Server["API server · Python, FastAPI"]
        GW["REST API<br/>one entry point, checks token and role"]
        GRP["Group and outing<br/>service"]
        PREF["Preference<br/>service"]
        VOTE["Voting<br/>service"]
        PLAN["Plan<br/>service"]
        AUTH["Auth<br/>service"]
        REC["Recommendation<br/>engine"]
        CONNECT["Sauce connector<br/>link and current result"]
    end

    PUSH["Expo push service<br/>notifies devices"]
    DB[("PostgreSQL")]
    SMS["Authentica<br/>SMS (OTP)"]
    SAUCE["Sauce<br/>external caller"]

    App -->|"HTTPS / JSON"| GW
    GW --> GRP
    GW --> PREF
    GW --> VOTE
    GW --> PLAN
    GW --> AUTH
    SAUCE -->|"district/time or private reference"| CONNECT
    CONNECT -->|"read only"| DB
    PLAN --> REC
    GRP -->|"send notification"| PUSH
    GRP --> DB
    PREF --> DB
    VOTE -->|"SQL"| DB
    REC --> DB
    AUTH --> DB
    AUTH -->|"send and check code"| SMS

    classDef client fill:#EEEDFE,stroke:#534AB7,color:#26215C
    classDef service fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    classDef data fill:#FAEEDA,stroke:#854F0B,color:#412402
    classDef external fill:#F1EFE8,stroke:#5F5E5A,color:#2C2C2A,stroke-dasharray: 4 3

    class App client
    class GW,GRP,PREF,VOTE,PLAN,AUTH,REC,CONNECT service
    class DB data
    class PUSH,SMS,SAUCE external
    style Server fill:#F7FCFA,stroke:#0F6E56,color:#04342C
```

Read the diagram from top to bottom: the app sends requests to the REST API and services use the database, SMS and push providers. Sauce calls the connector's public GET endpoints; its reference permits only a limited summary. The user still creates and joins outings through the existing app endpoints.

- Colours mark the layers: purple for the client, green for the API server, amber for the data layer, and grey with a dashed border for external services.
- Every arrow is a request, and the label says what travels.
- The services are modules of one application, not separately deployed servers.
- All services read and write PostgreSQL. The plan service does so through the recommendation engine and directly when it saves the plan.
- The auth service is the only one that calls the OTP provider.
- The group and outing service sends a notification when a new outing starts in a group. The plan service and the voting service do the same when voting starts and when the result is announced; those two arrows are left out to keep the diagram clear.
- The app also opens the winning restaurant's location in Google Maps from a saved link, without going through the server.

### Components

| Component | Layer | Technology | Responsibility |
|---|---|---|---|
| Thouq app | Client | React Native with Expo: iOS and Android apps, and a web version for guests from the same code | All screens; sends requests to the API and shows the results. Holds no shared data and makes no decisions. Opens the winning restaurant's location in Google Maps from a saved link |
| REST API | API server | Python, FastAPI | The only entry point. Checks the token and the user's role, then passes the request to the right service |
| Auth service | API server | Python | Sign-up, login codes, tokens for registered users, and temporary tokens for guests. The only code that talks to the OTP provider |
| Group and outing service | API server | Python | Creating groups and outings, invite codes, joining as a member or guest, attendance, removing people, and moving the outing through its stages |
| Preference service | API server | Python | Saved preferences and allergies on the account, and the copy edited for one outing |
| Plan service | API server | Python | Generating the plan when everyone is ready or the organizer starts voting, and storing it. Also serves personal recommendations and restaurant search |
| Recommendation engine | API server | Python | Called by the plan service. Filters and ranks restaurants for an outing and returns a short list with a reason for each place |
| Voting service | API server | Python | Recording likes and passes, ending voting, settling ties, and announcing the winner |
| Database | Data | PostgreSQL | Users, groups, outings, preferences, plans, votes, and the restaurants table |
| OTP provider | External | Authentica (chosen and tested in OPS-14) | Delivers the verification code by SMS. The API server generates and checks the code |
| Push notifications | External | Expo push notification service | Attendance and plan notifications. The back-end sends the message and the recipients' device tokens to Expo, which delivers it to Android and iOS devices |

The restaurants table supports the private dataset and the separately authored DB-13 synthetic Home sample. `database/seed_general_restaurants.py` imports the committed sample transactionally and repeatably; it does not run automatically. The app does not call any external restaurant service at run time.

### Data flow

The app never talks to the database or to the OTP provider directly. Every request goes to the REST API as JSON over HTTPS, and the back-end is the only component that reads and writes the database. The single exception is opening a map link, which needs no data from the server.

**Example: generating the plan**

1. The last participant taps "Ready to vote". The app sends the request to the REST API with the participant's token.
2. The API checks the token, confirms that the sender is a participant in this outing, and passes the request to the preference service, which marks the participant as ready.
3. Everyone is now ready, so the plan service calls the recommendation engine, which loads the participants' preferences from PostgreSQL.
4. The engine queries the restaurants table, filters and ranks the places, and returns a short list with a reason for each place.
5. The plan service saves the list as the outing's plan and moves the outing to the voting stage.
6. Every participant's app receives the new stage and the plan the next time it asks the API for the outing's state, and shows the first card.

**Live updates:** the app asks the API for the current state of the outing every few seconds while a participant is on the plan or voting screen. This keeps the plan and the vote counts up to date without a permanent connection. The same request drives the tie-break timer: the API compares the current time with the deadline each time the state is requested and settles the tie once it has passed, so no background process is needed.

**Joining:** every outing has a short invite code, and the invite link carries that code. If the app is installed, the link opens it on the join screen; otherwise it opens the web version in the browser. The code can also be typed in the app. A registered user joins as a member. A guest enters a name only and receives a temporary token that is valid for that outing, which the API accepts for entering preferences, viewing the plan, and voting. The mobile app and the web version call the same API in the same way.

**Notifications:**

1. After login, the app asks the user for permission, obtains a device token from Expo, and sends it to the API, which stores it with the user.
2. When an event needs a notification, such as a new outing starting in a group, voting starting, or the result being announced, the responsible service collects the tokens of the members concerned and sends one request to the Expo push service.
3. Expo delivers the notification to each device, even if the app is closed. Tapping it opens the app on the relevant outing.

The same information also appears as a card inside the app, so a member who has turned notifications off, or missed one, still sees it when they open the app. Guests on the web version do not receive push notifications; they see updates on the page.

### Scalability and efficiency

- **Separate layers:** the app, the API, and the database can each be changed or moved to a larger server without rewriting the others.
- **Replaceable parts:** the recommendation engine is called only by the plan service, and the OTP provider only by the auth service, so either can be improved or swapped without changing the app or the other services.
- **Filtering in the database:** restaurants are filtered with SQL queries on indexed columns, so the back-end never loads the full table into memory.
- **Local restaurant data:** suggestions do not depend on a call to an external service, which keeps response time short and predictable.
- **Stored plans:** a plan is generated once per outing and saved, not recalculated every time a participant opens it.

### Back-end technology choices

| Choice | Why we chose it | Alternatives considered |
| --- | --- | --- |
| **Python with FastAPI** (API) | The recommendation engine runs inside the API server, so writing both in Python keeps the back-end in one language. FastAPI checks request bodies with Pydantic and generates interactive docs at `/docs`, which the team uses to try each endpoint | Django REST Framework (heavier; its admin and templates are not needed); Node.js with Express (would split the back-end across two languages) |
| **PostgreSQL** (database) | The data is relational (users, outings, participants, preferences, plans, votes) and relies on foreign keys and unique constraints, for example one vote per participant and plan item. Restaurant filtering by district and budget runs in SQL on indexed columns | MongoDB (a document store does not enforce relations between records with foreign keys); SQLite (a single file, not suited to a hosted multi-user server; used only in automated tests) |
| **Render and Neon** (hosting) | Both have free tiers, deploy from GitHub, and keep secrets in environment variables. Neon is managed PostgreSQL, so the team does not run a database server | A self-managed server (setup and maintenance the team does not have time for) |
| **Authentica** (SMS) | Delivers to Saudi numbers through a simple HTTPS API. Chosen and tested in OPS-14 (Section 4.2.1) | — |

---

## 2. Components, classes, and database design

### Database design

The database is relational (PostgreSQL). Applied migrations provide accounts, preferences, outing/district tables, and DB-15 saved-restaurant storage. DB-15 also creates restaurants if absent; the remaining tables below describe the broader release design. Four ideas shape it:

- **People and occasions are separate.** A group holds its members. An outing holds everything that changes from one occasion to the next. An outing can also stand alone, with no group, as a one-off session.
- **`participants` is the central table.** It has one row per person per outing, for members and guests alike, and carries that person's attendance. Their preferences for the outing and their votes point to this row.
- **Preferences have one table for two uses in the planned full release.** A row in `preferences` belongs either to an account (saved defaults) or to a participant (one outing). Joining an outing copies the saved row into a new one, so editing it never changes the account.
- **A plan is not a table of its own.** The plan of an outing is the set of its `plan_items` rows.

```mermaid
erDiagram
    USERS ||--o{ GROUP_MEMBERS : "is"
    USERS |o--o{ PARTICIPANTS : "takes part as"
    USERS ||--o{ GROUPS : "organizes"
    GROUPS ||--o{ GROUP_MEMBERS : "has"
    GROUPS |o--o{ OUTINGS : "holds"
    USERS ||--o{ OUTINGS : "runs"
    OUTINGS ||--o{ PARTICIPANTS : "includes"
    OUTINGS ||--o{ PLAN_ITEMS : "suggests"
    RESTAURANTS ||--o{ PLAN_ITEMS : "appears in"
    USERS ||--o{ SAVED_RESTAURANTS : "saves"
    RESTAURANTS ||--o{ SAVED_RESTAURANTS : "is saved"
    PARTICIPANTS ||--o{ VOTES : "casts"
    PLAN_ITEMS ||--o{ VOTES : "receives"
    USERS ||--o| PREFERENCES : "saves (DB-14)"
    PARTICIPANTS ||--o| PREFERENCES : "answers for one outing"
    DISTRICTS ||--o{ OUTINGS : "meeting area of"

    USERS {
        uuid id PK
        text name
        text phone_number UK
        text push_token
        timestamp created_at
    }
    OTP_CODES {
        uuid id PK
        text phone
        text code_hash
        timestamp expires_at
        int attempts
        timestamp used_at
        timestamp created_at
    }
    GROUPS {
        uuid id PK
        text name
        uuid organizer_id FK
        timestamptz created_at
    }
    GROUP_MEMBERS {
        uuid group_id PK, FK
        uuid user_id PK, FK
        timestamptz joined_at
    }
    OUTINGS {
        uuid id PK
        uuid group_id FK
        uuid organizer_id FK
        text status
        text name
        text invite_code UK
        text connector_ref UK "nullable; private Sauce reference"
        timestamptz starts_at
        text district
        timestamptz tiebreak_ends_at
        timestamptz created_at
    }
    PARTICIPANTS {
        uuid id PK
        uuid outing_id FK
        uuid user_id FK
        text guest_name
        text attendance
        boolean preferences_done
    }
    PREFERENCES {
        uuid id PK
        uuid user_id FK, UK
        uuid participant_id FK, UK
        text[] liked_cuisines
        text[] allergies
        int budget_min
        int budget_max
        numeric max_distance_km
        text seating_needs
    }
    SAVED_RESTAURANTS {
        uuid user_id PK, FK
        int restaurant_id PK, FK
    }
    RESTAURANTS {
        int id PK
        text name_ar
        text name_en
        int brand_id
        text cuisine
        text district
        numeric latitude
        numeric longitude
        int spend_low
        int spend_high
        int price_tier
        numeric rating
        int rating_count
        numeric quality_score
        int group_fit
        jsonb opening_hours
        text summary
        text maps_url
        text image_url
    }
    DISTRICTS {
        text id PK
        text name_ar
        text name_en
        numeric latitude
        numeric longitude
    }
    PLAN_ITEMS {
        uuid id PK
        uuid outing_id FK
        int restaurant_id FK
        int rank
        int match_score
        text reason
        boolean is_winner
    }
    VOTES {
        uuid id PK
        uuid participant_id FK
        uuid plan_item_id FK
        boolean liked
        boolean is_tiebreak
        timestamptz updated_at
    }
```

How to read the lines: `||` means exactly one, `o{` means zero or many, and `o|` or `|o` means zero or one. For example, one outing includes many participants, one participant casts many votes, one for each suggested restaurant, and a participant is linked to at most one user, because a guest has no account. All ids are UUIDs, except in `restaurants`, which keeps the integer ids of the dataset.

#### `users`

One row per registered account. Guests have no row here.

DB-03 implements this table in migration `0002_account_keys_and_phone`.
`id` is the sole primary key; all account foreign keys reference `users(id)`.
Phone numbers are stored as text to preserve `+` and leading zeros, with a
separate unique constraint. Existing group references remain compatible; the
other tables in this diagram remain draft designs, not tables created by DB-03.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | uuid | yes | Sole primary key, supplied by the application |
| name | text | yes | |
| phone_number | text | yes | Unique. Used to log in; not part of the primary key |
| push_token | text | no | Device token for push notifications |
| token_version | integer | yes | Default 0, never negative. Raised by logout; a login token is accepted only while its `ver` equals it (migration `0013`) |
| created_at | timestamp | yes | Without time zone, matching the existing SQL schema |

#### `otp_codes`

DB-08 migration `0009_otp_codes` implements local login-code verification.
Authentica delivers the code only; its verification endpoint is not used.
Codes exist before sign-up, so this table has no user foreign key.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | uuid | yes | Sole primary key, supplied by the API |
| phone | text | yes | Normalized local phone; indexed, not unique |
| code_hash | text | yes | HMAC-SHA256 of phone and code using the server secret; no plaintext code |
| expires_at | timestamp | yes | UTC without time zone; five minutes after creation |
| attempts | integer | yes | Defaults to zero; five wrong attempts block verification |
| used_at | timestamp | no | UTC consumption time; a used code cannot issue another token |
| created_at | timestamp | yes | UTC creation time; determines the latest code |

Request, resend and verify acquire the same PostgreSQL transaction advisory lock
for the normalized phone before reading code state. Time is sampled after the
lock is acquired. Only the latest code is checked; used codes and codes whose
expiry is at or before that time are rejected. Account creation and code
consumption commit together before token generation. Wrong attempts persist
under the same lock, preventing concurrent requests from losing increments.
A successful resend expires earlier unused codes; failed SMS delivery rolls back
the replacement. `NAME_REQUIRED` leaves the code unused. SQLite unit tests cover
sequential behavior; PostgreSQL tests establish concurrent single use.

#### `groups`

One row per saved group.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | uuid | yes | Primary key |
| name | text | yes | |
| organizer_id | uuid | yes | Foreign key to `users` |
| created_at | timestamptz | yes | |

#### `group_members`

One row per registered user in a group, including the organizer. This table exists because a user can be in many groups and a group has many users.

| Column | Type | Required | Notes |
|---|---|---|---|
| group_id | uuid | yes | Foreign key to `groups`. Part of the primary key |
| user_id | uuid | yes | Foreign key to `users`. Part of the primary key |
| joined_at | timestamptz | yes | |

#### `outings`

One row per occasion, whether a one-off session or one of a group's outings.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | uuid | yes | Primary key |
| group_id | uuid | no | Foreign key to `groups`. Empty for a one-off session |
| organizer_id | uuid | yes | Foreign key to `users`: the person who runs this outing |
| name | text | yes | Given by the organizer, for example "Thursday dinner" |
| status | text | yes | `invite`, `preferences`, `voting`, `tiebreak`, or `result` (checked by the database). The first three and the last match the four stages shown in the app |
| invite_code | text | yes | Four upper-case letters and digits (checked by the database). Unique among outings that have not released their code (partial unique index on `code_released_at IS NULL`). Generated without `0 O 1 I L`, which are easy to confuse. Carried by the invite link |
| connector_ref | text | no | Migration 0014: unique optional 22-character private reference. Saved by outing creation, read by the Sauce connector. Not an invitation or login token. Multiple ordinary outings may have NULL. |
| starts_at | timestamptz | yes | Date and time set by the organizer. The meal (breakfast, lunch, afternoon, dinner, late night) is worked out from it and matched against the restaurants' `meal_fit` columns |
| district | text | yes | Meeting area chosen by the organizer: an `id` from `districts`. Distances are measured from that district's centre |
| tiebreak_ends_at | timestamptz | no | Set when a tie-break starts: the moment the 30 seconds end |
| current_round_id | uuid | yes | The one active round (DB-07, migration `0012`). Foreign key to `outing_rounds` together with `id`, so it is always this outing's own round; deferred to the commit. A trigger gives every new outing round 1 |
| code_released_at | timestamptz | no | When the invite code was freed for a new outing. A finished outing keeps its code until a day after `starts_at`, so a retry (BE-31) reopens the same link; only a `result` outing can release it (checked by the database) |
| created_at | timestamptz | yes | |

Outing status:

| Status | Meaning | What is allowed |
|---|---|---|
| `invite` | The waiting room: people join with the code | Join, confirm attendance; the organizer starts the preferences stage |
| `preferences` | Each participant enters preferences and marks them ready | Join, confirm attendance, edit preferences, mark ready; the organizer can start voting early |
| `voting` | The plan exists and voting is open | Like or pass on each suggestion, change an answer; the organizer can end voting early |
| `tiebreak` | The top places are tied and a final vote is running | Each participant picks one of the tied places until `tiebreak_ends_at` |
| `result` | Voting is over and the winner is known | Everyone sees the result; the organizer can start a new round, which moves back to `preferences` (BE-31) |

#### `outing_rounds`

One row per round of an outing (DB-07 #14, migration `0012`). A retry starts the next round; earlier rounds keep their plan, votes and winner, so they can still be reviewed.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | uuid | yes | Primary key. Sent by the app as `round_id` |
| outing_id | uuid | yes | Foreign key to `outings`. Unique together with `number`, and together with `id` (for the composite keys below) |
| number | integer | yes | 1, 2, 3, … within the outing |
| outcome | text | no | `no_matches` when no restaurant matched everyone; otherwise empty |
| created_at | timestamptz | yes | |

#### `round_members`

Who was in a round when its suggestions were generated. The round's progress and result are counted on these people, so later joins never change an earlier round. Primary key (`round_id`, `participant_id`).

#### `participants`

One row per person per outing. A member's row points to their account; a guest's row has a name instead.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | uuid | yes | Primary key |
| outing_id | uuid | yes | Foreign key to `outings` |
| user_id | uuid | no | Foreign key to `users`. Empty for a guest |
| guest_name | text | no | Required when `user_id` is empty |
| attendance | text | yes | `pending`, `confirmed`, or `declined` (checked by the database). Joining from the invite link sets it to `confirmed` |
| preferences_done | boolean | yes | True once the participant taps "Ready to vote". The plan is generated when it is true for everyone |

#### `preferences`

DB-14 implements one optional saved set per account, owned by `users.id`. Clean
installs require `user_id`; they do not create `participant_id` or session tables.
Existing shared databases retain participant rows and their exclusive-owner check,
unique keys and foreign keys. Their account rows have `participant_id IS NULL`.
Session expansion remains #12 (Sprint 2), not delivered by this migration.

Migration `0003_account_preferences` converts unambiguous JSON string arrays or
PostgreSQL array literals in legacy TEXT columns to `text[]`, preserving IDs and
values. Invalid ownership, invalid account numbers, or ambiguous lists abort the
transaction without deleting data. See the [migration/adoption guide](../database/README.md#db-14-account-preferences).
The diagram shows the clean Sprint 1 preference shape; the legacy-only participant
relationship is preserved in existing databases, not required by clean installs.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | uuid | yes | Primary key |
| user_id | uuid | yes | Unique foreign key to `users.id`; legacy participant rows alone may leave it null |
| liked_cuisines | text[] | no | Category keys from the account contract; #63 validates keys |
| allergies | text[] | no | Shown to the group as a combined warning, without the participant's name |
| budget_min | integer | no | Whole SAR per person, ≥ 0; ≤ budget_max when both are present. No business maximum |
| budget_max | integer | no | Whole SAR per person, ≥ 0. No business maximum |
| max_distance_km | numeric | no | Finite positive number, including fractional kilometres; no business maximum |
| seating_needs | text | no | For example family seating or a private room. Stored and shown; not yet used by the recommendation engine |

#### `restaurants`

Restaurant storage is read-only for the app. The private Riyadh dataset is not committed because its terms prohibit republishing. DB-13 adds a separate eight-record fictional Home sample, labelled in both languages, with explicit nulls for unknown information. Migration `0008_general_restaurants` preserves existing rows and references, adds optional photos, and permits missing coordinates, prices and map links. This general browsing data makes no preference, allergy, meal or distance suitability claim. Historical dataset snapshot provenance above is unchanged.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | integer | yes | Primary key |
| name_ar | text | yes | |
| name_en | text | no | |
| brand_id | integer | no | Lets the engine return one branch per brand |
| cuisine | text | yes | Comma-separated cuisine codes in storage; API exposes `cuisines: string[]` |
| district | text | yes | |
| latitude, longitude | numeric | no | NULL when unknown |
| spend_low, spend_high | integer | no | Estimated spend per person in SAR; NULL when unknown |
| price_tier | smallint | no | 1 to 4 when known |
| rating | numeric | no | Rating from map listings. Known for about two thirds of places; shown only when present |
| rating_count | integer | no | Number of ratings behind `rating` |
| quality_score | numeric | no | Rating adjusted for the number of reviews |
| group_fit | integer | no | 0 to 10 |
| meal_fit_breakfast … meal_fit_late_night | smallint | no | Five columns, 0 to 3 each. Not drawn in the diagram to keep it compact |
| opening_hours | jsonb | no | Opening periods per weekday. Known for about half of places; shown only when present |
| summary | text | no | Shown on the restaurant details screen |
| maps_url | text | no | Opened by the app only when present |
| image_url | text | no | Optional actual photo URL; NULL uses a labelled cuisine illustration |

#### `districts`

The Riyadh districts an organizer or a user without location can choose from. Loaded by migration `0005` from `database/seed/riyadh_districts.json` (171 districts); read-only for the app.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | text | yes | Primary key, the dataset's district code, for example `00100001141` |
| name_ar | text | yes | Shown in the app |
| name_en | text | no | |
| latitude, longitude | numeric | yes | The district centre. Used for distances; not sent to the app |

#### `saved_restaurants` (DB-15, #130)

One link per account and saved restaurant; the pair is the primary key.

| Column | Type | Required | Notes |
|---|---|---|---|
| user_id | uuid | yes | Primary-key component; foreign key to `users(id)` |
| restaurant_id | integer | yes | Primary-key component; foreign key to `restaurants(id)` |
| saved_at | timestamptz | yes | When it was saved, default `now()`; the list shows the newest first (migration `0007_saved_at`, BE-33) |

Both foreign keys use `ON DELETE RESTRICT`: remove saved links explicitly before
parent deletion. Unsaving never deletes an account or restaurant. The primary key
supports account lookups; `restaurant_id` also has an index. Existing parent rows
are preserved by migration `0006_saved_restaurants`; missing restaurants are created
from the established schema, including search support. Downgrade is refused to
protect data. See the [database guide](../database/README.md#db-15-saved-restaurants).
Storage is delivered by #130; the save/load/unsave endpoints are #126 (section 4.7).
Public browsing remains unauthenticated.

#### `plan_items`

One row per restaurant suggested in a round of an outing. Created by migration `0012` on a clean database; on Neon the hand-made table was extended.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | uuid | yes | Primary key |
| outing_id | uuid | yes | Foreign key to `outings` |
| round_id | uuid | yes | The round. Foreign key (`outing_id`, `round_id`) to `outing_rounds`, so it is always a round of the same outing |
| restaurant_id | integer | yes | Foreign key to `restaurants` |
| rank | integer | yes | Order given by the recommendation engine |
| match_score | integer | yes | The engine's score for this place, 0 to 100. Shown on the card as the match percentage |
| reason | text | yes | Why the place was recommended |
| is_winner | boolean | yes | True for the winner |

#### `votes`

One row per participant per suggested restaurant: that participant's like or pass.

| Column | Type | Required | Notes |
|---|---|---|---|
| id | uuid | yes | Primary key |
| participant_id | uuid | yes | Foreign key to `participants` |
| plan_item_id | uuid | yes | Foreign key to `plan_items` |
| liked | boolean | yes | True for a like, false for a pass |
| is_tiebreak | boolean | yes | True for the final vote cast during a tie-break |
| updated_at | timestamp | yes | UTC |

A vote is for one plan item, so it belongs to that item's round.

The winner is the plan item with the most likes. Consensus is the number of likes for the winner divided by the number of participants who voted. When the top items are tied, the tie-break votes decide; if they are tied too, or the time runs out with no majority, the tied item with the best `rank` wins.

#### Rules

Enforced by the database:

| Rule | How |
|---|---|
| One account per phone number | `users.phone` is unique |
| A user is in a group once | Primary key on (`group_id`, `user_id`) in `group_members` |
| An invite code leads to one outing | `outings.invite_code` is unique among outings that have not released it (`code_released_at` is empty) |
| An outing has exactly one active round, and it is its own | `outings.current_round_id` is one required column, with a foreign key on (`id`, `current_round_id`); a trigger creates round 1 |
| Rounds of an outing are numbered once | Unique on (`outing_id`, `number`) in `outing_rounds` |
| A member appears once in an outing | Unique on (`outing_id`, `user_id`) in `participants` |
| An account saves a restaurant at most once | Primary key on (`user_id`, `restaurant_id`) in `saved_restaurants`; both foreign keys restrict parent deletion |
| A restaurant appears once in a round's plan, at one rank | Unique on (`round_id`, `restaurant_id`) and on (`round_id`, `rank`) in `plan_items`; (`outing_id`, `round_id`) must be a round of that outing |
| One saved set per account, one set per participant | `preferences.user_id` and `preferences.participant_id` are each unique |
| A set of preferences has exactly one owner | Check constraint: exactly one of `user_id` and `participant_id` is filled |
| One answer per participant per suggested restaurant, and one more in a tie-break | Unique on (`participant_id`, `plan_item_id`, `is_tiebreak`) in `votes`. Changing an answer updates the row |

Enforced by the API, because they depend on the state of the outing:

- An outing has at most 8 participants.
- A vote is accepted only while the status is `voting`, only from a member of the current round, and only for a plan item of that round.
- Every request about a round names it with `round_id`; a missing or older one is refused (`409 STALE_ROUND`).
- A tie-break vote is accepted only while the status is `tiebreak`, before `tiebreak_ends_at`, for one of the tied plan items, and once per participant.
- Joining is accepted only while the status is `invite` or `preferences`.
- A join locks the outing's row before it counts the participants, so two people joining at the same moment cannot pass the limit of 8. Starting voting and generating the plan lock the same row, so they never overlap a join. A new participant starts not ready.
- Only the organizer can start the preferences stage, start voting early, and end voting early.
- A guest's token is valid for one outing only.
- Requests that carry an invite code, and guest joins, are limited per client address (Section 4.5).
- The API never returns one participant's preferences to another. Allergies are returned as a single combined list for the outing, with no names attached.

Indexes on `restaurants.district` and on the spend columns keep the recommendation engine's filters fast.

The Could Have stories would add a little to this design if they are built: a healthy-options column on `restaurants` for the "light and healthy" mood (story 31), and dish tables for the tourist guide (story 32). The taste summary (story 30) needs nothing new, because it is counted from `votes`.

### Back-end classes

The back-end has one class for each table, plus the recommendation engine, which stores nothing. The class diagram shows what each class knows (attributes), what it can do (methods), and how the classes are related.

```mermaid
classDiagram
    direction TB

    class User {
        -UUID id
        +string name
        +string phoneNumber
        +string pushToken
        +signUp()
        +logIn(verificationCode)
        +savePreferences(Preference)
        +createSession(name, startsAt, district)
        +createGroup(name)
        +viewSuggestions()
    }
    class Group {
        -UUID id
        +string name
        #addMember(User)
        +removeMember(User)
        +startOuting(name, startsAt, district)
    }
    class Outing {
        -UUID id
        +string name
        +string inviteCode
        +string status
        +datetime startsAt
        +string district
        +datetime tiebreakEndsAt
        +join(User)
        +joinAsGuest(guestName)
        +removeParticipant(OutingParticipant)
        +startPreferences()
        +startVoting()
        #generatePlan()
        +endVoting()
        #settleResult()
        #resolveTie()
    }
    class OutingParticipant {
        -UUID id
        +string guestName
        +string attendanceStatus
        +boolean preferencesDone
        +confirmAttendance()
        +declineAttendance()
        +editPreferences(Preference)
        +markReady()
        +vote(PlanItem, liked)
        +voteTiebreak(PlanItem)
    }
    class Preference {
        -UUID id
        +list likedCuisines
        +list allergies
        +int budgetMin
        +int budgetMax
        +int maxDistanceKm
        +string seatingNeeds
    }
    class PlanItem {
        -UUID id
        +int rank
        +int matchScore
        +string reason
        +boolean isWinner
    }
    class RecommendationEngine {
        +recommend(preferences, startsAt, district)
    }
    class Vote {
        -UUID id
        +boolean liked
        +boolean isTiebreak
        +change(liked)
    }
    class Restaurant {
        -int id
        +string nameAr
        +string nameEn
        +int brandId
        +list cuisines
        +string district
        +float latitude
        +float longitude
        +int spendLow
        +int spendHigh
        +int priceTier
        +float rating
        +float qualityScore
        +int groupFit
        +string mapsUrl
    }

    User "1" --> "0..*" Group : organizes
    User "1..*" -- "0..*" Group : member of
    Group "0..1" o-- "1..*" Outing : contains
    User "1" --> "0..*" Outing : runs
    User "0..1" --> "0..1" Preference : saved defaults
    User "0..1" -- "0..*" OutingParticipant : participates as
    Outing "1" *-- "1..*" OutingParticipant : has
    OutingParticipant "0..1" --> "0..1" Preference : for this outing
    OutingParticipant "1" --> "0..*" Vote : casts
    Vote "0..*" --> "1" PlanItem : rates
    Outing "1" *-- "0..*" PlanItem : plan
    PlanItem "0..*" --> "1" Restaurant : suggests
    Outing ..> RecommendationEngine : generatePlan uses
    User ..> RecommendationEngine : viewSuggestions uses
    RecommendationEngine ..> Restaurant : reads
    RecommendationEngine ..> Preference : takes as input
```

How to read it: `+` is public, `-` is private, and `#` is internal (called by other back-end code, never directly by a user). A solid line is a lasting relationship, a line with a filled diamond means "is part of" (the part is deleted with the whole), and a dashed arrow means "uses". The numbers on the lines read as in the ER diagram: `1` is exactly one, `0..1` is zero or one, `0..*` is zero or many, and `1..*` is one or many.

#### Classes

| Class | Represents | Table |
|---|---|---|
| `User` | A registered account | `users` |
| `Group` | A saved group of people | `groups`, with members in `group_members` |
| `Outing` | One occasion: a one-off session or one of a group's outings | `outings` |
| `OutingParticipant` | One person in one outing, member or guest | `participants` |
| `Preference` | One set of preferences, saved on an account or set for one outing | `preferences` |
| `PlanItem` | A restaurant suggested for an outing | `plan_items` |
| `Vote` | A participant's like or pass on one suggested restaurant | `votes` |
| `Restaurant` | A place from the restaurant data; read-only | `restaurants` |
| `RecommendationEngine` | The rule-based algorithm that turns preferences into ranked suggestions | none |

#### Methods

| Method | What it does | Story |
|---|---|---|
| `User.signUp()` | Creates the account from a name and phone number | 1 |
| `User.logIn(verificationCode)` | Checks the code and returns a token | 2 |
| `User.savePreferences(Preference)` | Saves the account's default preferences | 3 |
| `User.createSession(name, startsAt, district)` | Creates a one-off outing with an invite code, run by this user, with no group | 4 |
| `User.createGroup(name)` | Creates a group with the user as organizer and starts its first outing | 16 |
| `User.viewSuggestions()` | Calls the engine with the user's saved preferences only and returns the result without storing it | 23 |
| `Group.addMember(User)` | Internal. Called when a registered user joins one of the group's outings. Rejects a user who is already a member | 6 |
| `Group.removeMember(User)` | Removes a member; organizer only | 24 |
| `Group.startOuting(name, startsAt, district)` | Creates a new outing with an invite code and one pending participant per member | 18 |
| `Outing.join(User)` | Adds a registered user as a participant and, when the outing belongs to a group, as a member of that group; copies their saved preferences for this outing | 6 |
| `Outing.joinAsGuest(guestName)` | Adds a guest participant and returns a temporary token | 7 |
| `Outing.removeParticipant(OutingParticipant)` | Removes a participant from this outing; organizer only | 24 |
| `Outing.startPreferences()` | Moves the outing from the invite stage to the preferences stage; organizer only | 10 |
| `Outing.startVoting()` | Starts voting without waiting for everyone to be ready; organizer only | 10 |
| `Outing.generatePlan()` | Internal. Runs when the last participant is ready or the organizer starts voting: calls the engine with the participants' preferences, stores the result as plan items, and opens voting | 11 |
| `Outing.endVoting()` | Ends voting before everyone has finished; organizer only | 13 |
| `Outing.settleResult()` | Internal. Runs when the last answer arrives or the organizer ends voting: counts the likes, starts a tie-break if the top items are tied, and marks the winner | 15 |
| `Outing.resolveTie()` | Internal. Starts the 30-second tie-break when the top items are tied, then picks the winner from the tie-break votes, falling back to the best-ranked tied item | 14 |
| `OutingParticipant.confirmAttendance()` / `declineAttendance()` | Records the answer to the attendance request | 19 |
| `OutingParticipant.editPreferences(Preference)` | Changes the preferences for this outing only | 8, 9 |
| `OutingParticipant.markReady()` | Marks the participant's preferences as complete; when everyone is ready the plan is generated | 8, 9 |
| `OutingParticipant.vote(PlanItem, liked)` | Records a like or a pass on one plan item | 12 |
| `OutingParticipant.voteTiebreak(PlanItem)` | Casts the participant's final vote for one of the tied items | 14 |
| `Vote.change(liked)` | Switches the answer between like and pass while voting is open | 12 |
| `RecommendationEngine.recommend(preferences, startsAt, district)` | Filters restaurants by meal, area, budget, and distance, scores them against every preference set, and returns a short ranked list with a match score and a reason for each place | 11, 21, 23 |

#### Rules the diagram cannot show

- A participant has either a user or a guest name, never both and never neither.
- A set of preferences belongs to either a user (saved defaults) or a participant (for one outing), never both.
- A guest is not a class of its own: a guest is a participant with no user. Organizer and member are relationships between a user and a group, not classes.
- A session or a group has at most 8 people, including the organizer.
- An outing belongs to at most one group. An outing with no group is a one-off session, and joining it makes nobody a member of anything.
- `seatingNeeds` is stored and shown to the group but not yet used by the recommendation engine.

### Front-end components

#### Implemented source structure — 18 October 2026 / تنظيم المصدر الحالي

The frontend source map and ownership rules are maintained in [Frontend-Architecture.ar.md](Frontend-Architecture.ar.md). `src/app` contains thin Expo routes, `src/application` composes the app, `src/features/<name>` owns feature behavior with a public `index.ts`, and `src/shared` contains reusable components, theme values and general tools. `architecture.json` declares implemented feature dependencies; `npm run check:architecture` enforces the import boundaries.

This reorganization extracts the existing sign-up form into `features/auth/SignUpScreen.tsx`, its UI primitives into `shared/components`, and its styling values into `shared/theme.ts`. The legacy form is temporary and is not an approved delivery design; #21 will replace it with new account/login screens. Its existing alert is still a placeholder, not working SMS or authentication. No backend, API contract, SQL schema or transaction boundary changed. The following screen-flow/component tables describe the broader design, not implementation evidence; current screen references are in [the visual handoff](mockups/ux-01-visual-refresh/README.md).

الخريطة المنفذة وملكية الملفات موثقتان في الدليل العربي. المخططات التالية تصف تصميمًا أوسع ولا تثبت اكتمال التطبيق. نطاق السبرنت العاجل المعتمد: حساب ودخول فعليان، تفضيلات محفوظة، رئيسية بمطاعم عامة وشريط «الرئيسية، المحفوظة، حسابي». الخوارزمية ومحتوى التبويبين الكامل ليسا شرطًا. يبقى الاكتشاف متاحًا دون حساب أو مجموعة؛ مخطط التسجيل أدناه يصف مسار إنشاء الحساب ولا يجعل الحساب شرطًا للتصفح.

#### Design reference / مرجع التصميم

The app is built with React Native and Expo. It is organised as screens, and the screens share a small set of reusable components. The same code produces the mobile app and the web version; the web version exposes only the guest path. This section follows the Figma design listed under Mockups.

#### Screen flow

```mermaid
flowchart TD
    Splash["Splash"] --> SignUp["Sign up"]
    SignUp --> Code["Verification code"]
    Code --> Taste["Taste preferences"]
    Taste --> Home["Home"]

    Home --> Personal["Personal recommendation"]
    Home --> Groups["My groups"]
    Home --> Create["Create session"]
    Home --> Join["Join with code"]

    Personal --> Details["Restaurant details"]
    Groups --> GroupD["Group details"]
    GroupD --> Lobby
    Create --> Lobby["Waiting room"]
    Join --> Lobby
    Lobby --> Prefs["Preference collection"]
    Prefs --> Vote["Vote"]
    Vote --> Live["Live consensus"]
    Live --> Tie["Tie-breaker"]
    Live --> Winner["Winner"]
    Tie --> Winner

    classDef guest fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    classDef todo fill:#FAEEDA,stroke:#854F0B,color:#412402,stroke-dasharray: 4 3
    class Join,Lobby,Prefs,Vote,Live,Tie,Winner guest
    class SignUp,Code,Groups,GroupD todo
```

Green screens form the guest path and are the ones available in the web version; a guest enters at "Join with code" from the invite link. Amber screens with a dashed border are not designed yet. The bottom tab bar (Home, Explore, Saved, Profile) is reachable from Home and is not drawn.

#### Screens

| Screen | Main components | What the user does | Calls | Stories |
|---|---|---|---|---|
| Sign up | Name and phone fields | Enters a name and phone number | Auth service | 1 |
| Verification code | Code input | Enters the code received by SMS | Auth service | 1, 2 |
| Taste preferences | Cuisine chips, allergy field | Picks liked cuisines and saves them on the account | Preference service | 3 |
| Home | Greeting, search field, "Decide together" banner, "Recommended for you" cards, tab bar | Starts or joins a session, opens a recommendation, searches by name | Group and outing service, Plan service | 22, 23 |
| Create session | Session name field, place and time field, "Create invite code" button | Names the session and sets its time and meeting area | Group and outing service | 4 |
| Join with code | Four code boxes, found-session card, "Join" button; a name field for a guest | Types the code or arrives from the link, then joins | Group and outing service, Auth service | 6, 7 |
| Waiting room | Stage stepper, invite code card with "Share code", participant list with status, "Start preferences" button for the organizer | Shares the code; the organizer watches who has joined and starts the preferences stage | Group and outing service | 5, 10, 24 |
| Preference collection | Stage stepper, cuisine chips, budget range, distance limit, allergy and seating fields, "Ready to vote" button; "Start voting now" for the organizer | Sets preferences for this outing and marks them ready | Preference service, Plan service | 8, 9, 10, 11 |
| Vote | Stage stepper, card counter, restaurant card with match percentage, pass, info, and like buttons, allergy banner | Swipes or taps to like or pass on each card; opens details with the info button | Voting service | 12, 21 |
| Live consensus | Stage stepper, consensus meter, progress row per participant, "End voting now" for the organizer | Watches the result form; the organizer can end voting early | Voting service | 12, 13 |
| Tie-breaker | Stage stepper, countdown, two or more tied restaurant cards, "Confirm vote" button | Picks one of the tied places before the 30 seconds end | Voting service | 14 |
| Winner | Stage stepper, winner card with consensus percentage, vote count, participant avatars, "Take us there" and share buttons, allergy banner | Sees the result and opens the location | Voting service | 15, 26 |
| Restaurant details | Cuisine illustration, name and summary, hours, distance, price level, rating, tags, map preview, "Navigate" button, reason for the recommendation | Reads about a place and opens its location | Plan service | 21, 26 |
| Personal recommendation | Mood tiles, budget chips, distance limit, "Choose for me" button | Asks for suggestions for one person | Plan service | 23, 31 |
| Saved and profile | Taste summary card, saved restaurants list | Reviews saved places and the taste summary | Preference service | 29, 30 |
| My groups | Group list | Opens a saved group | Group and outing service | 17 |
| Group details | Member list, past outings, "Start new outing" button | Starts a new outing, removes a member, sees attendance answers | Group and outing service | 16, 18, 20, 24 |
| Attendance request | Card with the outing's name and time, "Coming" and "Not coming" buttons | Answers the request, from a notification or from Home | Group and outing service | 19 |

#### Shared components

| Component | Used in | Shows |
|---|---|---|
| Stage stepper | Every outing screen | The four stages (invite, preferences, vote, result) with the current one highlighted. It reads the outing's status |
| Restaurant card | Home, Vote, Tie-breaker, Winner | Cuisine illustration, name, cuisines, distance from the meeting area, price level, match percentage, and rating when the data has one |
| Participant row | Waiting room, Live consensus, Group details | Initials avatar, name, and a status: host, ready, joining, or voting progress |
| Invite code card | Waiting room | The four-character code and a share button |
| Preference form | Taste preferences, Preference collection | Cuisine chips, budget range, distance limit, allergies, seating needs. One form serves the account, the outing, and guests |
| Allergy banner | Vote, Winner | One line listing the group's allergies, with no names |
| Tab bar | Home, Explore, Saved, Profile | The four main areas for a registered user |

#### Interactions

- **The screen follows the stage.** Waiting room, Preference collection, Vote, and Winner correspond to the outing's status (`invite`, `preferences`, `voting`, `result`), and Tie-breaker to `tiebreak`. When the status changes, every participant's app moves to the matching screen.
- **Polling.** While an outing screen is open, the app asks the API for the outing's state every few seconds, so the participant list, voting progress, and the consensus meter stay current.
- **Voting gestures.** Swiping right likes a card and swiping left passes; the two round buttons do the same for people who prefer tapping. Each answer is sent as it is given, so progress is not lost if the app closes.
- **Countdown.** The tie-breaker screen counts down to the deadline received from the API (`tiebreak_ends_at`). The API, not the app, decides when the time is up.
- **Role decides what is shown.** The organizer sees three extra buttons, each on its own screen: "Start preferences", "Start voting now", and "End voting now", plus the menu for removing a person. The API enforces the same rule, so hiding a button is not the only protection.
- **Token storage.** The app keeps the user's token, or a guest's temporary token, on the device and sends it with every request.
- **Notifications.** Tapping a push notification opens the app on the outing it refers to. The attendance request also appears as a card on Home.
- **Location.** Group screens never ask for the user's location; distances are measured from the meeting area. The app asks for location permission only when the user opens the personal recommendation.

---
 
## 3. Sequence diagrams
 
Three use cases are shown. Together they pass through every part of the architecture: logging in is the only one that uses the OTP provider, creating and joining a session shows the guest path and the rules for joining, and voting through to the result is the core of the product, including the tie-break.
 
The diagrams are high level. The lifelines are the main parts from section 1: the user, the app, the API server, PostgreSQL, and the OTP provider where it takes part. The services inside the API server are not drawn separately. Solid arrows are requests, dashed arrows are responses, and the lines between the app and the API server name the endpoint the app calls. Each diagram includes one failure path.
 
### 3.1 Sign up and log in with a verification code
 
Stories 1 and 2.
 
```mermaid
sequenceDiagram
    actor U as User
    participant A as App
    participant API as API server
    participant DB as PostgreSQL
    participant O as Authentica (SMS)

    U->>A: Enter phone (and name when signing up)
    A->>API: POST /auth/request-code {phone}
    API->>API: Generate a 6-digit code
    API->>DB: Save code hash, expiry (5 min), attempts = 0
    API->>O: Send the code by SMS
    O-->>U: SMS with the code
    API-->>A: 200 code_length, expires_in_seconds
    U->>A: Enter the code
    A->>API: POST /auth/verify {phone, code, name}
    API->>DB: Find the latest unused code for this phone
    alt Code is correct and not expired
        API->>DB: Mark the code used, find the user or create one
        DB-->>API: User
        API-->>A: 200 token and user (has_saved_preferences)
        A-->>U: Taste preferences (not saved) or Home (saved)
    else New phone without a name
        API-->>A: 422 NAME_REQUIRED (code stays unused)
        A-->>U: Ask for the name, then send the same code again
    else Wrong code
        API->>DB: attempts + 1
        API-->>A: 401 INVALID_CODE (429 TOO_MANY_ATTEMPTS after 5)
        A-->>U: Show the error and allow a retry
    else Expired code
        API-->>A: 401 CODE_EXPIRED
        A-->>U: Offer to resend a code
    end
```
 
- The app never talks to Authentica. Only the API server does, so the API key stays on the server.
- The API server generates and checks the code. Authentica only delivers the SMS. The code is stored as a hash, never as plain text.
- Signing up and logging in are the same exchange. The only difference is whether the user row already exists.
### 3.2 Create a session and join it as a guest
 
Stories 4, 5, and 7.
 
```mermaid
sequenceDiagram
    actor O as Organizer
    actor G as Guest
    participant A as App or web
    participant API as API server
    participant DB as PostgreSQL
 
    O->>A: Enter session name, time, and area
    A->>API: POST /outings/session
    API->>DB: Insert outing (status invite, new code) and organizer as participant
    API-->>A: 201 outing with its invite code
    A-->>O: Waiting room with the code
    O-->>G: Shares the code or link (outside the app)
 
    G->>A: Open the link or type the code
    A->>API: GET /outings/by-code/{code}
    API->>DB: Find the open outing with this code
    API-->>A: 200 session name, organizer, and whether joining is open
    G->>A: Enter a name and tap Join
    A->>API: POST /outings/{code}/join-guest
    API->>DB: Lock the outing, then read the stage and the participant count
    alt Stage is invite or preferences, and fewer than 8 people
        API->>DB: Insert participant with the guest name
        API-->>A: 201 participant and temporary token
        A-->>G: Waiting room
    else Outing is full or voting has started
        API-->>A: 409 Conflict
        A-->>G: Show why joining is not possible
    end
 
    loop Every few seconds
        A->>API: GET /outings/{id}
        API-->>A: 200 current stage and participants
    end
```
 
- The guest first asks which session the code belongs to, sees its name, and only then joins.
- The API server checks the stage and the number of people before adding anyone. A full session, or one where voting has started, answers with 409.
- A registered user joins in the same way through `POST /outings/{code}/join`, sending their token instead of a name. No temporary token is issued, and when the outing belongs to a group the user also becomes a member.
- The loop at the end is how the organizer's screen learns that someone joined: the app asks for the outing's state every few seconds.
### 3.3 Vote, settle a tie, and announce the result
 
Stories 12 to 15.
 
```mermaid
sequenceDiagram
    actor P as Participants
    participant A as App or web
    participant API as API server
    participant DB as PostgreSQL
 
    loop For each suggested restaurant
        P->>A: Swipe right (like) or left (pass)
        A->>API: POST /outings/{id}/votes
        API->>DB: Insert or update the vote
        API-->>A: 200 OK
    end
 
    Note over API,DB: Last answer in, or organizer ends voting
    API->>DB: Count the likes for each suggestion
 
    alt One suggestion has the most likes
        API->>DB: Mark the winner, set stage to result
    else The top suggestions are tied
        API->>DB: Set stage to tiebreak with a deadline 30 seconds ahead
        A->>API: GET /outings/{id}
        API-->>A: 200 tied places and the deadline
        P->>A: Pick one of the tied places
        A->>API: POST /outings/{id}/tiebreak-vote
        API->>DB: Insert the final vote
        Note over API,DB: All voted, or deadline passed
        API->>DB: Winner by final votes, else by best rank. Set stage to result
    end
 
    A->>API: GET /outings/{id}
    API-->>A: 200 stage result, winner, and consensus
    A-->>P: Winner screen
```
 
- Each answer is sent as it is given, so nothing is lost if the app closes.
- Nothing runs in the background. The result is settled inside the request that brings the last answer, or the organizer's request to end voting.
- In a tie, the stage becomes `tiebreak` with a deadline. The API server checks the deadline whenever any app asks for the outing's state, and falls back to the best-ranked place if the final votes do not decide.

## 4. API Specifications

Thouq follows a client-server architecture (see Section 1). This section specifies the external APIs the back-end depends on, and the full internal REST API exposed by the FastAPI server to the Thouq app.

### 4.1 Conventions

| Property       | Specification                                     |
| -------------- | -------------------------------------------------- |
| Protocol       | HTTPS                                               |
| Data format    | JSON                                                |
| API style      | REST                                                |
| Backend        | Python, FastAPI                                     |
| Database       | PostgreSQL                                          |
| Authentication | Bearer token (registered user) or guest token (one outing only) |
| Base path      | `/api/v1`                                           |
| IDs            | UUID for every table except `restaurants`, which keeps the dataset's integer ids |

Every endpoint below is written as `METHOD /path` relative to the base path. "Requires: Authorization" means the request must carry a valid Bearer or guest token; where only one type is accepted, it is stated explicitly. Request and response bodies are JSON. Error responses follow the shape in Section 4.8.

### 4.2 External APIs

#### 4.2.1 OTP provider (SMS)

Used only by the auth service, to deliver the verification code described in Section 0. The provider is **Authentica** (authentica.sa), chosen in OPS-14 (#50) because it can deliver SMS to Saudi numbers immediately through its default sender name `Authentica`. Twilio was the other candidate, but Saudi Arabia blocks unregistered senders and Twilio's sender registration takes about two weeks.

The API server generates the 6-digit code, stores its hash in `otp_codes`, and checks it in `/auth/verify`. Authentica only delivers the code: the server calls `POST https://api.authentica.sa/api/v2/send-otp` with the phone and the code it generated. Authentica's own verify endpoint is not used. Switching providers later changes only the sending function.

- **Tested on 19 Oct 2026:** a code generated by us was delivered by SMS to a real Saudi phone from the sender `Authentica`, and Authentica's send and verify endpoints both responded as expected.
- **API key:** stored only in the `AUTHENTICA_API_KEY` environment variable (local `.env` and Render). Never committed to the repository.
- **Cost:** one credit per SMS. The account started with 100 free credits; more credits are needed before user testing.
- **Custom sender name (`Thouq`):** not used. It requires a paid request and official identification, so it is a possible later improvement, not a release requirement.
- **Local development:** a mock sender that logs the code can still be used locally, but release acceptance requires real delivery.

```
App  --HTTPS-->  FastAPI  --HTTPS-->  Authentica (SMS)
```

The app never calls Authentica directly, so its API key stays on the server.

#### 4.2.2 Maps

The app opens a restaurant's `maps_url` (stored on the `restaurants` row) directly in Google Maps. This needs no server request; the backend does not call a maps API at runtime.

#### 4.2.3 Restaurant data

As described in Section 1, the restaurants table is filled once by an offline import script from the team's dataset. No external restaurant API is called while the app is running. This keeps the recommendation and voting flow independent of a third party's availability, rate limits, or pricing.

### 4.3 Authentication API

| # | Method | Path | Story |
| - | ------ | ---- | ----- |
| 1 | POST | `/auth/request-code` | 1, 2 |
| 2 | POST | `/auth/verify` | 1, 2 |
| 3 | POST | `/auth/resend-code` | 2 |
| 4 | POST | `/auth/push-token` | 25 |
| 5 | POST | `/auth/logout` | 2 |

#### Request code

```http
POST /auth/request-code
```

Sends a verification code to a phone number, for both sign up and log in. The response is the same whether or not the number is registered. No account is created here; a new account is created only in `/auth/verify`. A phone number can request one code every 60 seconds. The server accepts Arabic digits and normalizes them to `05XXXXXXXX`.

Request
```json
{ "phone": "05XXXXXXXX" }
```

Response `200` — code sent
```json
{ "message": "verification code sent", "code_length": 6, "expires_in_seconds": 300 }
```

Response `422` — invalid phone format
```json
{ "error": { "code": "INVALID_PHONE", "message": "Phone number must be in the format 05XXXXXXXX." } }
```

Response `429` — a code was requested less than 60 seconds ago
```json
{ "error": { "code": "RATE_LIMITED", "message": "Please wait before requesting another code.", "retry_after_seconds": 42 } }
```

Response `503` — the SMS provider could not send the code
```json
{ "error": { "code": "SMS_SEND_FAILED", "message": "Could not send the code. Please try again." } }
```

#### Verify code

```http
POST /auth/verify
```

Checks the code against the `otp_codes` table. If the phone has no account yet, `name` is required and the account is created here. If the phone already has an account, `name` is ignored. On success the code is marked used and a token is returned. If `NAME_REQUIRED` is returned, the code is not marked used, so the app can send it again with a name.

Request
```json
{ "phone": "05XXXXXXXX", "code": "123456", "name": "string (required for a new account)" }
```

Response `200` — verified
```json
{
  "token": "jwt",
  "expires_in_seconds": 2592000,
  "user": { "id": "uuid", "name": "string", "has_saved_preferences": false }
}
```

The app uses `user.has_saved_preferences` to choose the next screen: `false` opens Taste preferences, `true` opens Home. A new account always starts with `false`. If the user leaves before saving preferences, the value stays `false`, so the next login opens Taste preferences again.

Response `401` — wrong code
```json
{ "error": { "code": "INVALID_CODE", "message": "This code is incorrect." } }
```

Response `401` — expired code
```json
{ "error": { "code": "CODE_EXPIRED", "message": "This code has expired. Request a new one." } }
```

Response `422` — new phone number without a name
```json
{ "error": { "code": "NAME_REQUIRED", "message": "Name is required to create a new account." } }
```

Response `429` — 5 wrong attempts on this code
```json
{ "error": { "code": "TOO_MANY_ATTEMPTS", "message": "Too many attempts. Request a new code.", "retry_after_seconds": 60 } }
```

#### Resend code

```http
POST /auth/resend-code
```

Sends a new code to a phone that already requested one through `/auth/request-code`. It works for both new and registered numbers. The previous code stops working once a new one is sent. A phone number can receive one code every 60 seconds.

Request
```json
{ "phone": "05XXXXXXXX" }
```

Response `200` — new code sent
```json
{ "message": "new code sent", "code_length": 6, "expires_in_seconds": 300 }
```

Response `404` — no code was requested for this phone
```json
{ "error": { "code": "NO_PENDING_CODE", "message": "Request a code first." } }
```

Response `429` — a code was sent less than 60 seconds ago
```json
{ "error": { "code": "RATE_LIMITED", "message": "Please wait before requesting another code.", "retry_after_seconds": 42 } }
```

Response `503` — the SMS provider could not send the code
```json
{ "error": { "code": "SMS_SEND_FAILED", "message": "Could not send the code. Please try again." } }
```

#### Register push token

```http
POST /auth/push-token
```
Requires: Authorization (registered user)

Stores the Expo device token used for push notifications (Section 1, Notifications).

Request
```json
{ "push_token": "string" }
```

Response `200`
```json
{ "message": "push token updated" }
```

#### Voting and result notifications (BE-25, #80)

No route of its own. One device token per account (the latest one saved above; logout clears it).

- **When:** "voting started" when the organizer generates the plan (everyone except the organizer), and "result" when voting ends by the last vote or by the organizer (everyone). Recipients are confirmed participants with an account and a token; guests on the web see the change on the page.
- **How:** a `notification_events` row per event and person is written in the same transaction as the stage change (migration `0011_notification_events`). Its unique key (outing, round, kind, account) means a repeated request records and sends nothing new. After the commit, a background task sends the pending rows through the Expo push service, with up to 3 attempts (waits 2 s and 5 s).
- **Failures:** never undo a vote, a plan or a result. Each row keeps `status` (`pending`, `sent`, `failed`), `attempts` and `last_error`. `DeviceNotRegistered` clears that token from the account. If recording itself fails, the action still succeeds and the error is logged.
- **Message:** Arabic title and body with the outing's name (and the winner for the result), plus `data: { "outing_id", "kind" }` so a tap opens the outing.
- **Config:** `PUSH_MODE=mock` (default, logs only) or `expo` (sends).

#### Log out

```http
POST /auth/logout
```
Requires: Authorization (registered user)

Ends **every** login token of this account, on every device, and clears its push token so no device receives notifications. Each login token carries the account's `token_version` (`ver`); logout raises the version, and every request compares the two (`current_user`, and `participant_of` for the outing endpoints), so a copied or stolen token stops working at once with `401 INVALID_TOKEN`. After a `204`, the app deletes the token from the device and opens the sign-up screen; the next login issues a token with the new version. Guest tokens are separate: they end a day after the outing starts, or when the organizer removes the guest (BE-29). Tokens issued before migration `0013` have no `ver` and count as version 0, so the deploy logs nobody out.

Response `204` — logged out (no body)

#### Expired or invalid token

Every endpoint that requires Authorization returns `401` when the token is missing, invalid, or expired. The app deletes the stored token and opens the sign-up screen; the user logs in again with a new code.

Response `401` — token expired (after 30 days)
```json
{ "error": { "code": "TOKEN_EXPIRED", "message": "Your session has expired. Please log in again." } }
```

Response `401` — token missing or invalid
```json
{ "error": { "code": "INVALID_TOKEN", "message": "Please log in again." } }
```

### 4.4 Groups API

| # | Method | Path | Story |
| - | ------ | ---- | ----- |
| 5 | POST | `/groups` | 16 |
| 6 | GET | `/groups` | 17 |
| 7 | GET | `/groups/{group_id}` | 17, 20 |
| 8 | POST | `/groups/{group_id}/outings` | 18, 19 |
| 9 | DELETE | `/groups/{group_id}/members/{user_id}` | 24 |

#### Create group

```http
POST /groups
```
Requires: Authorization

Creates the group, adds the caller as organizer and member, and starts its first outing in one call (Key decision: "Creating a group starts its first outing automatically").

Request
```json
{ "name": "string", "starts_at": "timestamptz", "district": "string" }
```

Response `201`
```json
{ "group_id": "uuid", "outing_id": "uuid", "invite_code": "string", "status": "invite" }
```

#### List my groups

```http
GET /groups
```
Requires: Authorization

Response `200`
```json
{
  "groups": [
    {
      "group_id": "uuid",
      "name": "string",
      "member_count": 5,
      "latest_outing": { "outing_id": "uuid", "status": "result", "starts_at": "timestamptz" }
    }
  ]
}
```

#### Group details

```http
GET /groups/{group_id}
```
Requires: Authorization, caller must be a member

Response `200`
```json
{
  "group_id": "uuid",
  "name": "string",
  "organizer_id": "uuid",
  "members": [ { "user_id": "uuid", "name": "string", "joined_at": "timestamptz" } ],
  "outings": [ { "outing_id": "uuid", "name": "string", "status": "result", "starts_at": "timestamptz" } ]
}
```

Response `403`
```json
{ "error": { "code": "NOT_A_GROUP_MEMBER", "message": "You are not a member of this group." } }
```

#### Start a new outing in a group

```http
POST /groups/{group_id}/outings
```
Requires: Authorization, caller must be the group's organizer

Creates a new outing under the group, adds every member as a participant with `attendance = pending` (the organizer is `confirmed` immediately), and sends an attendance-request push notification to the other members.

Request
```json
{ "name": "string", "starts_at": "timestamptz", "district": "string" }
```

Response `201`
```json
{ "outing_id": "uuid", "invite_code": "string", "status": "invite", "pending_participants": 4 }
```

Response `403`
```json
{ "error": { "code": "ORGANIZER_ONLY", "message": "Only the organizer can start a new outing." } }
```

#### Remove a group member

```http
DELETE /groups/{group_id}/members/{user_id}
```
Requires: Authorization, caller must be the organizer

Removes the member permanently from the group. Does not affect their rows in past outings.

Response `200`
```json
{ "message": "member removed from group" }
```

### 4.5 Outings API

| # | Method | Path | Story |
| -- | ------ | ---- | ----- |
| 10 | POST | `/outings/session` | 4, 5 |
|10a | GET | `/outings/by-code/{invite_code}` | 6, 7 |
| 11 | POST | `/outings/{invite_code}/join` | 6 |
| 12 | POST | `/outings/{invite_code}/join-guest` | 7 |
| 13 | GET | `/outings/{outing_id}` | 10, 20 |
| 14 | POST | `/outings/{outing_id}/attendance` | 19 |
| 15 | POST | `/outings/{outing_id}/start-preferences` | 10 |
| 16 | POST | `/outings/{outing_id}/start-voting` | 10, 11 (generates the plan, D05) |
| 17 | DELETE | `/outings/{outing_id}/participants/{participant_id}` | 24 |
|17a | POST | `/outings/{outing_id}/leave` | 24 (BE-29) |

#### Create a one-off session

```http
POST /outings/session
```
Requires: Authorization

Creates an outing with no group (`group_id = null`), generates its invite code, and adds the caller as the first, confirmed participant, with a copy of their saved preferences if they have any. The outing, its code and its organizer are saved in one transaction.

Request
```json
{ "name": "string", "starts_at": "2026-11-05T20:00:00+03:00", "district": "00100001141" }
```
`name` is 1–60 characters. `starts_at` must carry its time zone, must not have passed, and must be within 60 days. `district` is an `id` from `GET /districts`.

Response `201`
```json
{ "outing_id": "uuid", "invite_code": "K7QX", "invite_url": "string | null", "status": "invite" }
```
`invite_url` is the shareable link: the server setting `INVITE_BASE_URL` followed by the code. It is `null` while that setting is empty; the app then shares the code.

Response `422`
```json
{ "error": { "code": "INVALID_START_TIME", "message": "The start time has already passed." } }
```
or
```json
{ "error": { "code": "UNKNOWN_DISTRICT", "message": "Choose a district from the list." } }
```

#### List districts

```http
GET /districts
```
Requires: nothing

Response `200`, by Arabic name. `name_en` is left out when unknown.
```json
{ "districts": [ { "id": "00100001141", "name_ar": "العليا", "name_en": "Al Olaya" } ] }
```

Internally, this endpoint and group creation (4.4) share the same outing-creation logic; only the presence of a `group_id` differs. See Section 6, Technical Justifications.

#### Look up an invite code

```http
GET /outings/by-code/{invite_code}
```
Requires: nothing (the join screen calls it before the person has joined)

Finds the open outing with this code (any stage before `result`) so the join screen can show it before joining. The code is not case-sensitive and surrounding spaces are ignored. Nothing about the participants is returned except their number, and the organizer appears by first name only.

Response `200`
```json
{
  "outing_id": "uuid",
  "name": "عشاء الخميس",
  "organizer_name": "عاصم",
  "starts_at": "2026-11-05T17:00:00+00:00",
  "district": "00100001141",
  "status": "invite",
  "participants_count": 3,
  "can_join": true,
  "join_blocked_reason": null
}
```
`join_blocked_reason` is `null`, `OUTING_FULL`, or `JOINING_CLOSED`, the same codes the join endpoints answer with. `district` is an `id` from `GET /districts`.

Response `404`
```json
{ "error": { "code": "OUTING_NOT_FOUND", "message": "No open outing has this code. Check the code and try again." } }
```

Response `429` — too many tries with a code from the same address
```json
{ "error": { "code": "RATE_LIMITED", "message": "Too many tries. Please wait and try again.", "retry_after_seconds": 120 } }
```

Limits per client address, counted over the last 10 minutes:

| Limit | Applies to | Why |
| ----- | ---------- | --- |
| 30 requests that carry a code | This lookup and both join endpoints together | Guessing a code by trying many is slow |
| 10 guest joins | `POST /outings/{invite_code}/join-guest` | Filling an outing with fake guests is slow |

A group joining from one network shares one address, and 8 people fit inside both limits. A refused request is not counted. Behind Render's proxy, the server setting `CLIENT_IP_HEADER` names the header that carries the caller's real address; it is empty locally. The counts are kept in the server's memory, which holds while the API runs as one process; they move to the database or Redis before it runs as several.

#### Join with an invite code

```http
POST /outings/{invite_code}/join
```
Requires: Authorization (Bearer only)

Joining is accepted only while the outing's status is `invite` or `preferences`, and only while it has fewer than 8 participants. The caller is added as a confirmed participant who is not ready yet. If the outing belongs to a group, the caller is also added to `group_members` if not already a member. The caller's saved preferences, if any, are copied into a new row scoped to this outing.

Joining again returns the same participant and adds nobody, even after joining has closed. If that participant had declined, joining again confirms their attendance while joining is still open.

Response `200`
```json
{ "outing_id": "uuid", "participant_id": "uuid", "status": "invite" }
```

Responses `404` (`OUTING_NOT_FOUND`) and `429` (`RATE_LIMITED`) are the same as in the lookup above.

Response `409`
```json
{ "error": { "code": "OUTING_FULL", "message": "This outing already has 8 participants." } }
```
or
```json
{ "error": { "code": "JOINING_CLOSED", "message": "Voting has already started for this outing." } }
```

#### Join as a guest

```http
POST /outings/{invite_code}/join-guest
```
Requires: nothing (a guest has no token yet)

Same checks as joining above. Creates a confirmed participant row with no `user_id` that is not ready yet, and issues a temporary guest token, valid for this outing only, accepted by every endpoint a guest needs (preferences, voting, viewing the plan and the result). The token expires one day after the outing's `starts_at`. A guest has no account, so every call adds a new participant.

Request
```json
{ "guest_name": "string" }
```
`guest_name` is 1–40 characters after surrounding spaces are removed.

Response `201`
```json
{ "outing_id": "uuid", "participant_id": "uuid", "guest_token": "jwt", "status": "invite" }
```

Responses `404`, `409` and `429` are the same as for joining with an account.

#### Outing state (polling)

```http
GET /outings/{outing_id}
```
Requires: Authorization (Bearer or guest)

Returns the outing's full current state. The app calls this every few seconds while any outing screen is open; the screen shown is decided by `status` (Section 3, Front-end components — Interactions). The same endpoint also drives the tie-break countdown: the client compares `tiebreak_ends_at` to the current time.

Response `200`
```json
{
  "outing_id": "uuid",
  "name": "string",
  "status": "invite",
  "starts_at": "timestamptz",
  "district": "string",
  "invite_code": "string",
  "invite_url": "string | null",
  "tiebreak_ends_at": "timestamptz | null",
  "round_id": "uuid",
  "round_number": 1,
  "round_outcome": "null | no_matches",
  "me": { "participant_id": "uuid", "is_organizer": true },
  "actions": ["start_preferences"],
  "readiness": { "ready_count": 1, "total_count": 3 },
  "participants": [
    {
      "participant_id": "uuid",
      "name": "string",
      "attendance": "confirmed",
      "preferences_done": false,
      "is_organizer": true
    }
  ]
}
```
- `me` is the caller's own participant, so the app can mark its row.
- `invite_url` is the same shareable link that creation returns (`INVITE_BASE_URL` followed by the code), so the waiting room can share it; `null` while that setting is empty.
- `readiness` counts the confirmed participants who are ready, and all confirmed participants.
- `actions` lists what the caller can do now as organizer: `start_preferences` in the `invite` stage, and `start_voting` in the `preferences` stage once everyone confirmed is ready. In `voting`, it includes `end_voting`. It is empty for other participants and after the result.
- `participants` lists the organizer first, then the others by name, so the list keeps its order between polls. A participant summary carries only the name, attendance, readiness and whether the person is the organizer; never account ids, phone numbers or preferences.
- A guest token is accepted for its own outing only, and stops working once the guest is removed.

Response `403`
```json
{ "error": { "code": "NOT_A_PARTICIPANT", "message": "You are not part of this outing." } }
```

Response `404`
```json
{ "error": { "code": "OUTING_NOT_FOUND", "message": "This outing does not exist." } }
```

#### Confirm or decline attendance

```http
POST /outings/{outing_id}/attendance
```
Requires: Authorization

Request
```json
{ "attendance": "confirmed" }
```
`attendance` is `confirmed` or `declined`.

Response `200`
```json
{ "participant_id": "uuid", "attendance": "confirmed" }
```

Response `403`
```json
{ "error": { "code": "NOT_A_PARTICIPANT", "message": "You are not part of this outing." } }
```

#### Start the preferences stage

```http
POST /outings/{outing_id}/start-preferences
```
Requires: Authorization, caller must be the organizer

Moves `status` from `invite` to `preferences`. Asking again once the outing is in `preferences` answers `200` and changes nothing, so a double tap is safe. The allowed moves between stages are kept in one place (`outings/stages.py`); a stage is reached only from the one before it, never backwards. The request locks the outing's row, like a join, so it never overwrites a stage that another request has just changed.

Response `200`
```json
{ "outing_id": "uuid", "status": "preferences" }
```

Response `403`
```json
{ "error": { "code": "ORGANIZER_ONLY", "message": "Only the organizer can start this stage." } }
```

Response `409`
```json
{ "error": { "code": "INVALID_STATUS_TRANSITION", "message": "The outing cannot move from the voting stage to the preferences stage." } }
```

#### Generate the plan and open voting

```http
POST /outings/{outing_id}/start-voting
```
Requires: Authorization, caller must be the organizer

Generates the plan and moves `status` from `preferences` to `voting` (BE-17). Following release decision D05, it is accepted only when every confirmed participant is ready; marking ready never generates the plan by itself. Readiness and membership are checked under the outing's row lock, the same lock a join takes, so a person who joins at that moment is never left out. The plan items and the stage change are saved in one transaction, and voting closes joining and answers.

The engine (BE-14, BE-15) uses every confirmed participant's answers, the outing's district centre and its start time in Riyadh time. Restaurants whose opening days are not fully known are left out (D04). Up to 5 places are saved in `plan_items`, in rank order, with the Arabic reason.

Asking again once voting is open returns the stored plan; nothing is generated twice.

Response `200`: the plan, in the same shape as `GET /outings/{outing_id}/plan`, with `"status": "voting"`.

Response `200`, no matching restaurant: no plan is saved and no limit is relaxed (D04). The round is marked `no_matches`, so everyone sees it in the outing state; answers, Ready and generation are then refused in this round (`409 ROUND_ENDED`) and the organizer starts a new round, in which people can change their answers.
```json
{ "outing_id": "uuid", "status": "preferences", "round_id": "uuid", "round_outcome": "no_matches",
  "allergy_warning": [], "plan_items": [],
  "message": "No restaurant matches everyone's conditions. Start a new round to change answers." }
```

Response `403`: `ORGANIZER_ONLY`.

Response `409`
```json
{ "error": { "code": "NOT_EVERYONE_READY", "message": "Wait until everyone is ready.", "ready_count": 2, "total_count": 3 } }
```
or `INVALID_STATUS_TRANSITION` before the preferences stage.

Generation also saves who is in the round (`round_members`); the round's progress and result are counted on them.

#### Rounds and a retry in the same outing (BE-31, #90)

```http
POST /outings/{outing_id}/retry
{ "round_id": "uuid" }
```
Requires: Authorization, caller must be the organizer

Every outing has one current round (`round_id` and `round_number` in `GET /outings/{outing_id}`). The organizer can start the next one after a result, or after a round with `round_outcome: "no_matches"`, until a day after `starts_at`; the state then lists `retry_round` in the organizer's `actions`.

A retry keeps the outing, its invite code and link, its participants and their saved answers and limits. It starts round n + 1, moves the outing back to `preferences` (joining and leaving reopen), and clears everyone's readiness, so nothing is generated before everyone confirms again. Earlier rounds keep their plan, votes and winner. The new round's voting and result are announced again (BE-25 uses the round number in its key).

It runs under the outing's row lock: two retries at once create one round. Sending the same `round_id` again returns the round it created while that round is current, without changing anything; a request naming any older round gets `409 STALE_ROUND`.

Response `200`
```json
{ "outing_id": "uuid", "status": "preferences", "round_id": "uuid", "round_number": 2 }
```

Errors: `403 ORGANIZER_ONLY`; `409 STALE_ROUND` (missing or older `round_id`); `409 ROUND_RETRY_NOT_ALLOWED` (voting or answers still open, or the outing day has ended); `503 ROUND_RETRY_UNAVAILABLE`.

**Every request about a round names it.** The app sends the current `round_id` from the outing state:

| Request | Where `round_id` goes | Response adds |
|---|---|---|
| `GET /outings/{id}/preferences`, `/plan`, `/votes`, `/result` | query `?round_id=` | `round_id` |
| `PUT /outings/{id}/preferences` | in the body, next to the answers | `round_id` |
| `POST /outings/{id}/preferences/ready`, `/start-voting`, `/end-voting`, `/retry` | body `{ "round_id": "uuid" }` | `round_id` |
| `POST /outings/{id}/votes` | in the body, next to `plan_item_id` and `liked` | `round_id` |

A missing or older `round_id` is refused before anything changes:
```json
{ "error": { "code": "STALE_ROUND", "message": "This outing has moved to a new round. Reload it and continue there." } }
```
so a delayed vote, save or Ready from an earlier round never lands in a newer one. The app reloads the outing state and continues in the current round. Membership and organizer checks still come first (`403`). The frontend contract is `Docs/Session-Retry-Contract.md` (FE-27 #91).

#### Leave an outing, or remove a participant (BE-29, #88)

```http
POST   /outings/{outing_id}/leave
DELETE /outings/{outing_id}/participants/{participant_id}
```
Requires: Authorization (Bearer or guest). `leave`: any participant except the organizer. `DELETE`: the organizer only, never themselves.

Only in the `invite` and `preferences` stages. Both take the outing's row lock, the same lock plan generation takes, so a change racing with generation waits and is then refused; the saved plan's group never changes. The row is kept: leaving stores `attendance = declined` (the person may rejoin from the link while the outing is open), removal stores `removed` (migration `0010_participant_removed`; rejoining is refused). Either way the person drops out of the readiness count, the participant list and the 8-person count, and their old token gets `403` on every outing route.

Response `200`
```json
{ "outing_id": "uuid", "participant_id": "uuid", "attendance": "removed", "status": "preferences",
  "ready_count": 2, "total_count": 2 }
```

Errors:
- `409 MEMBERSHIP_LOCKED`: the plan is already generated.
- `409 ORGANIZER_CANNOT_LEAVE`: the organizer tried to leave or remove themselves.
- `403 ORGANIZER_ONLY`: a participant tried to remove someone.
- `404 PARTICIPANT_NOT_FOUND`: not in this outing, or already removed.
- With the old token: `403 REMOVED_FROM_OUTING` or `403 LEFT_OUTING`. A removed account joining again also gets `403 REMOVED_FROM_OUTING`.

### 4.6 Preferences API

| #  | Method | Path | Story |
| -- | ------ | ---- | ----- |
| 18 | GET | `/users/me/preferences` | 3 |
| 19 | PUT | `/users/me/preferences` | 3 |
| 20a | GET | `/outings/{outing_id}/preferences` | 8, 9 |
| 20 | PUT | `/outings/{outing_id}/preferences` | 8, 9 |
| 21 | POST | `/outings/{outing_id}/preferences/ready` | 11 |

Account storage is supplied by DB-14; these GET/PUT endpoints remain #63 work.
The server derives `user_id` from authentication and always filters by that ID;
clients cannot choose an owner. `is_saved` derives from row existence, not a stored
column. Legacy participant rows must never be selected as account defaults.
See the [approved account contract](https://github.com/shathaaa1110-arch/Portfolio-Project/issues/8).
The outing endpoints below (BE-13) find the caller's own participant row from the token, member or guest, so nobody can read or change another person's answers.

#### Get saved preferences

```http
GET /users/me/preferences
```
Requires: Authorization

Response `200`
```json
{
  "is_saved": true,
  "liked_cuisines": ["saudi_gulf", "grill"],
  "allergies": ["peanuts"],
  "budget_min": 50,
  "budget_max": 150,
  "max_distance_km": 10,
  "seating_needs": "family seating"
}
```
If nothing is saved yet, the same shape is returned with `"is_saved": false` and empty/`null` fields. When the app reopens with a stored token, it calls this endpoint to decide between Taste preferences and Home.

#### Save preferences

```http
PUT /users/me/preferences
```
Requires: Authorization

Creates the row on first use, updates it afterwards (`user_id` is unique).

Request: preference fields from the response above, without `is_saved`. All fields are optional. Budget values are whole SAR ≥ 0 with minimum ≤ maximum; distance is a finite number > 0. Lists map to PostgreSQL `text[]`. Seating text is limited to 200 characters by #63 request validation. A failed save preserves the last valid saved values.

Response `200`
```json
{ "message": "preferences saved" }
```

#### Read my preferences for one outing

```http
GET /outings/{outing_id}/preferences
```
Requires: Authorization (Bearer or guest)

The caller's own copy for this outing, to fill the form. A member starts from a copy of their saved defaults, made when they join or, for the organizer, when the session is created. A guest starts with nothing saved.

Response `200`: the same shape as `GET /users/me/preferences`, plus the caller's readiness.
```json
{ "is_saved": true, "liked_cuisines": ["levant"], "allergies": [], "budget_min": 30, "budget_max": 80,
  "max_distance_km": 5, "seating_needs": null, "preferences_done": false }
```

Response `403`: `NOT_A_PARTICIPANT`. Response `404`: `OUTING_NOT_FOUND`.

#### Edit preferences for one outing

```http
PUT /outings/{outing_id}/preferences
```
Requires: Authorization (Bearer or guest)

Edits the copy scoped to this outing only; the account's saved defaults are never touched. Accepted in the `invite` and `preferences` stages, and rejected once the outing has moved past them. The first save creates the copy and later saves replace every field, so a field left out is saved as empty. Validation is the same as for the account.

Saving clears the caller's readiness (`preferences_done = false`), so the plan is never built from answers the person has not confirmed. The request locks the outing's row like a join, so a save never slips in after voting has started.

Request: same shape as above.

Response `200`
```json
{ "message": "outing preferences updated", "preferences_done": false, "ready_count": 1, "total_count": 3 }
```

Response `422`: `VALIDATION_ERROR` with the field names; nothing is saved.

Response `409`
```json
{ "error": { "code": "PREFERENCES_LOCKED", "message": "Preferences can no longer be changed for this outing." } }
```

#### Mark preferences ready

```http
POST /outings/{outing_id}/preferences/ready
```
Requires: Authorization (Bearer or guest)

Sets `preferences_done = true` for the caller's participant row. Accepted only in the `preferences` stage, and only once the caller has a saved copy (an empty one counts). Asking again once ready answers `200` and changes nothing. `ready_count` and `total_count` count confirmed participants only; someone who declined does not hold the plan back.

This call never generates the plan, even for the last person. `all_ready: true` tells the organizer that the plan can now be generated; the organizer then generates it (BE-17). This follows release decision D05: the last Ready does not start generation by itself.

Response `200` — others still pending
```json
{ "participant_id": "uuid", "preferences_done": true, "all_ready": false, "outing_status": "preferences", "ready_count": 1, "total_count": 3 }
```

Response `200` — everyone is ready; the outing waits for the organizer
```json
{ "participant_id": "uuid", "preferences_done": true, "all_ready": true, "outing_status": "preferences", "ready_count": 3, "total_count": 3 }
```

Response `409`
```json
{ "error": { "code": "PREFERENCES_REQUIRED", "message": "Save your preferences before marking them ready." } }
```
or `PREFERENCES_NOT_OPEN` (the organizer has not started the preferences stage), or `PREFERENCES_LOCKED` (voting has started).

### 4.7 Plan and Restaurants API

| #  | Method | Path | Story |
| -- | ------ | ---- | ----- |
| 22 | GET | `/outings/{outing_id}/plan` | 11 |
| 23 | GET | `/restaurants/{restaurant_id}` | 21, 26 |
| 24 | GET | `/restaurants` | 22 |
| 25 | GET | `/users/me/recommendations` | 23, 31 |

#### Get an outing's plan

```http
GET /outings/{outing_id}/plan
```
Requires: Authorization

Returns the stored suggestions in rank order, the same for every participant, with the group's combined allergy warning (no names attached, as decided in Section 0). Accepts a login or a guest token.

Response `200`
```json
{
  "outing_id": "uuid",
  "status": "voting",
  "allergy_warning": ["peanuts", "shellfish"],
  "plan_items": [
    {
      "plan_item_id": "uuid",
      "rank": 1,
      "match_score": 87,
      "reason": "يناسب ذوقك، ضمن ميزانيتك ويبعد 1.9 كم",
      "restaurant": {
        "id": 101,
        "name_ar": "string",
        "name_en": "string",
        "cuisines": ["italian"],
        "district": "string",
        "price_tier": 3,
        "rating": 4.6,
        "spend_low": 40,
        "spend_high": 90,
        "maps_url": "string",
        "distance_km": 2.3
      }
    }
  ]
}
```
`distance_km` is computed at request time from the outing's `district` centre; it is not stored.

Response `409`: `PLAN_NOT_READY` before the plan is generated. Response `403`: `NOT_A_PARTICIPANT`.

#### Restaurant details

```http
GET /restaurants/{restaurant_id}
GET /restaurants/{restaurant_id}?outing_id=uuid
```
Requires: nothing, like browsing. With `outing_id`: Authorization (a login or that outing's guest token) of someone still in the outing (BE-27, #46).

Returns every stored field. Nothing is guessed: unknown hours, rating, spend, location or photo come back as `null`. `opening_hours` is `null` when neither the times nor `open_24h` are known; `days_open` below 7 means the days are not known. `reason` is `null` without `outing_id`, and also when this place was not one of that outing's suggestions.

Response `200`
```json
{
  "id": 101,
  "name_ar": "string",
  "name_en": "string",
  "cuisines": ["italian", "pizza"],
  "district": "العليا",
  "district_id": "00100001141",
  "price_tier": 3,
  "rating": 4.6,
  "rating_count": 120,
  "spend_low": 40,
  "spend_high": 90,
  "opening_hours": { "open_24h": false, "opens": "16:00", "closes": "01:30", "days_open": 7 },
  "summary": "string",
  "latitude": 24.69,
  "longitude": 46.68,
  "maps_url": "string",
  "image_url": null,
  "reason": "string | null"
}
```

Errors: `404 RESTAURANT_NOT_FOUND`; `422 VALIDATION_ERROR` for an id outside 1–2147483647 or a bad `outing_id`. Only with `outing_id`: `401 INVALID_TOKEN`/`TOKEN_EXPIRED`, `404 OUTING_NOT_FOUND`, `403 NOT_A_PARTICIPANT`, `403 REMOVED_FROM_OUTING`, `403 LEFT_OUTING`. `503 RESTAURANTS_UNAVAILABLE`.

#### Browse restaurants

```http
GET /restaurants?limit=20&offset=0
GET /restaurants?search=شاورما&cuisine=grill,levant&district_id=00100001141
```
Requires: nothing. Public browsing works without an account, outing, or group, and returns no account or session data.

A plain query against `restaurants`; it does not call the recommendation engine. Results are ordered by `quality_score`, then `rating`, best first. `limit` is 1–50 (default 20); `offset` starts at 0. Filters, all optional and combined with AND before paging (BE-27, #46): `search` matches names or cuisine labels; `cuisine` takes comma-separated category keys from the 18 used by preferences (`plan/cuisines.py`), expanded to their dataset codes (an unknown key is `422` with `fields: ["query.cuisine"]`); `district_id` takes an id from `GET /districts` (`422 UNKNOWN_DISTRICT` otherwise). Empty values are ignored. ID breaks ordering ties. DB-13 adds no ranking logic.

Response `200`
```json
{
  "restaurants": [
    {
      "id": 101,
      "name_ar": "string",
      "name_en": "string",
      "cuisines": ["italian"],
      "district": "string",
      "price_tier": 3,
      "rating": 4.6,
      "maps_url": null,
      "image_url": null
    }
  ],
  "total": 1234,
  "limit": 20,
  "offset": 0
}
```

`name_en`, `price_tier`, `rating`, `maps_url` and `image_url` may be null. Image URLs are additive; older frontend responses without this field retain the cuisine fallback. Saved-list summaries share this field. Deploy migration 0008 before the API update.

An empty dataset returns `200` with `"restaurants": []` and `"total": 0`.

Response `422` — `limit` or `offset` outside the allowed range
```json
{ "error": { "code": "VALIDATION_ERROR", "message": "Some fields are missing or invalid.", "fields": ["query.limit"] } }
```

Response `503` — the restaurants table cannot be read
```json
{ "error": { "code": "RESTAURANTS_UNAVAILABLE", "message": "Restaurants are not available right now. Please try again." } }
```

#### Personal recommendation

```http
GET /users/me/recommendations?limit=10&lat=24.69&lon=46.68
GET /users/me/recommendations?limit=10&district_id=00100001141
```
Requires: Authorization (an account; a guest pass is refused)

Runs the same engine and candidate rules as the group plan with one person: the caller's saved
preferences, at the current Riyadh time. Coordinates win over `district_id`; with neither, no
distances are shown. Nothing is stored (`User.viewSuggestions()`). `limit` is 1 to 20, default 10.

Response `200`, best first; an empty list means nothing open now matches
```json
{
  "restaurants": [
    { "id": 101, "name_ar": "string", "name_en": "string", "cuisines": ["italian"], "district": "string",
      "price_tier": 2, "rating": 4.5, "maps_url": "string", "spend_low": 40, "spend_high": 80,
      "match_score": 91, "reason": "string", "distance_km": 1.2 }
  ]
}
```

Response `422` — a distance limit is saved but no location was sent (`LOCATION_REQUIRED`), or only one of `lat`/`lon`
Response `404` — `district_id` is not a known district (`DISTRICT_NOT_FOUND`)

#### Saved restaurants (BE-33, #126)

All routes require an account token; a guest pass is refused (`401`). The account comes from the token only.

```http
GET    /users/me/saved-restaurants?limit=20&offset=0
GET    /users/me/saved-restaurants/ids
PUT    /users/me/saved-restaurants/{restaurant_id}
DELETE /users/me/saved-restaurants/{restaurant_id}
```

- List: newest save first (`saved_at`, migration `0007_saved_at`), `limit` 1–50 (default 20), `offset` ≥ 0. Each item is the same summary as `GET /restaurants`.
  Response `200`: `{ "restaurants": [ ... ], "total": 12, "limit": 20, "offset": 0 }`; nothing saved → empty list and `total: 0`.
- Ids: `{ "ids": [101, 205] }`, newest first, to fill the hearts after login.
- Save: `204`. Saving again keeps one row and its first time. Unknown restaurant → `404 RESTAURANT_NOT_FOUND`.
- Remove: `204`, also when the restaurant was not saved.
- Errors: `401 INVALID_TOKEN` / `TOKEN_EXPIRED`, `422 VALIDATION_ERROR` (bad `limit`, `offset` or id), `503 SAVED_UNAVAILABLE`.

### 4.8 Voting API

| #  | Method | Path | Story |
| -- | ------ | ---- | ----- |
| 26 | POST | `/outings/{outing_id}/votes` | 12 |
| 26a | GET | `/outings/{outing_id}/votes` | 12 |
| 27 | POST | `/outings/{outing_id}/end-voting` | 13 |
| 28 | ~~POST `/outings/{outing_id}/tiebreak-vote`~~ | not built: ties are settled automatically (D09) | 14 |
| 29 | GET | `/outings/{outing_id}/result` | 15 |

Everything here is about the current round: each request sends its `round_id`, and a missing or older one gets `409 STALE_ROUND` (BE-31, see section 4.5). Progress and support count the round's members (`round_members`).

#### Cast or change a vote

```http
POST /outings/{outing_id}/votes
```
Requires: Authorization (Bearer or guest), a confirmed participant of this outing

Accepted only while `status = voting`, for a plan item of this outing. Upserts the row (unique on participant, plan item and `is_tiebreak = false`), so changing Like to Pass updates the one answer. Takes the outing's row lock. When every member has answered every suggestion, this call ends voting in the same transaction (D07).

Request
```json
{ "plan_item_id": "uuid", "liked": true }
```

Response `200`
```json
{ "plan_item_id": "uuid", "liked": true, "voting_complete": false, "status": "voting",
  "items_count": 5, "members_count": 3, "completed_count": 1 }
```

Errors: `409 VOTING_NOT_OPEN` (not in voting, including after the result), `404 PLAN_ITEM_NOT_FOUND` (not this outing's plan), `403` (not a participant), `422` (bad body).

#### My votes and the group's progress

```http
GET /outings/{outing_id}/votes
```
Returns only the caller's own answers, for a reload, and counts for the group. Nobody sees another person's answers.

Response `200`
```json
{ "outing_id": "uuid", "status": "voting", "votes": [{ "plan_item_id": "uuid", "liked": true }],
  "answered_count": 1, "items_count": 5, "members_count": 3, "completed_count": 1 }
```

#### End voting early

```http
POST /outings/{outing_id}/end-voting
```
Requires: Authorization, caller must be the organizer (`actions` shows `end_voting` in the voting stage)

Settles the result with the votes saved so far (D07); missing votes are not counted as Pass. Asking again after the result returns the same result. Response: the result below.

#### Get the result

```http
GET /outings/{outing_id}/result
```
Requires: Authorization (Bearer or guest), a participant

Most likes wins. Equal likes go to the better stored recommendation rank, then the plan item id (D09); there is no tie-break vote or timer. Support = likes ÷ all members (D08); `completed_count` is shown separately. No likes means no winner (D10), and `no_winner_reason` tells `no_votes` apart from `everyone_passed`. The winner's plan item has `is_winner = true`.

Response `200`
```json
{
  "outing_id": "uuid", "status": "result",
  "winner": { "plan_item_id": "uuid", "restaurant_id": 101, "name_ar": "string", "name_en": "string",
              "district": "string", "maps_url": "string", "likes": 2, "support_percentage": 67 },
  "no_winner_reason": null,
  "members_count": 3, "completed_count": 2,
  "items": [{ "plan_item_id": "uuid", "rank": 1, "restaurant_id": 101, "name_ar": "string", "likes": 2, "support_percentage": 67 }]
}
```

Response `409` — not decided yet
```json
{ "error": { "code": "RESULT_NOT_READY", "message": "Voting has not finished for this outing." } }
```

### 4.9 Error format and status codes

Every error response has the same shape:

```json
{ "error": { "code": "SOME_ERROR_CODE", "message": "A human-readable explanation." } }
```

| Status | Meaning                        |
| ------ | ------------------------------- |
| 200    | Request successful              |
| 201    | Resource created                |
| 400    | Invalid request                 |
| 401    | Authentication required or invalid |
| 403    | Not allowed for this user        |
| 404    | Resource not found               |
| 409    | Conflict with the current state  |
| 422    | Validation error                 |
| 429    | Too many requests                |
| 500    | Internal server error            |

### 4.10 Story coverage

Every Must Have and Should Have story (Section 0) maps to at least one endpoint above:

| Story | Endpoint(s) |
| ----- | ----------- |
| 1 | `POST /auth/request-code`, `POST /auth/verify` |
| 2 | `POST /auth/request-code`, `POST /auth/verify`, `POST /auth/resend-code`, `POST /auth/logout` |
| 3 | `GET/PUT /users/me/preferences` |
| 4 | `POST /outings/session` |
| 5 | `invite_code` returned by outing/group creation |
| 6 | `POST /outings/{code}/join` |
| 7 | `POST /outings/{code}/join-guest` |
| 8 | `PUT /outings/{id}/preferences` |
| 9 | `PUT /outings/{id}/preferences` (guest token) |
| 10 | `POST /outings/{id}/start-preferences`, `POST /outings/{id}/start-voting` |
| 11 | `POST /outings/{id}/preferences/ready`, `GET /outings/{id}/plan` |
| 12 | `POST /outings/{id}/votes` |
| 13 | `POST /outings/{id}/end-voting` |
| 14 | `POST /outings/{id}/tiebreak-vote` |
| 15 | `GET /outings/{id}/result` |
| 16 | `POST /groups` |
| 17 | `GET /groups`, `GET /groups/{id}` |
| 18 | `POST /groups/{id}/outings` |
| 19 | `POST /outings/{id}/attendance`, push notification on outing creation |
| 20 | `GET /groups/{id}`, `GET /outings/{id}` (participant list) |
| 21 | `GET /restaurants/{id}` (`reason` field) |
| 22 | `GET /restaurants?search=` |
| 23 | `GET /users/me/recommendations` |
| 24 | `DELETE /outings/{id}/participants/{pid}`, `DELETE /groups/{id}/members/{uid}` |
| 25 | `POST /auth/push-token`; notifications sent by the group/outing, plan, and voting services |
| 26 | `maps_url` field on `restaurants` and on the result |
| 31 | `mood` input on `GET /users/me/recommendations` (not built) |

### 4.11 API architecture

```
React Native / Expo app (mobile + web guest path)
            │
            │ HTTPS / JSON, Bearer or guest token
            ▼
                 FastAPI (single entry point)
   ┌───────────────────────────────────────────┐
   │ Auth · Group & Outing · Preference ·       │
   │ Plan · Voting                              │
   └───────────────┬─────────────────┬──────────┘
                    │                 │
                    ▼                 ▼
             PostgreSQL        External services
       users, groups,          OTP provider (SMS)
       outings, participants,
       preferences, restaurants,
       plan_items, votes
```

This mirrors the system architecture in Section 1: the app has one entry point, every service owns its own responsibility, and the only external dependency at runtime is the OTP provider. 

---

## 5. Source control management

This section documents the branching strategy, commit practices, code review process, and pull request workflow for the Thouq project. The strategy is adapted from the Gitflow model to fit the team's four-week development window and four-member team.

### 5.1 Repository and branch protection

The project lives in a single GitHub repository: `Portfolio-Project`. Branch protection rules are configured before the first sprint begins.

| Setting | `main` | `develop` |
| --- | --- | --- |
| Require pull request before merging | Yes | Yes |
| Required reviewers | 1 (from outside the author's area) | 1 |
| Require status checks to pass | Yes (when CI is added) | Yes (when CI is added) |
| Allow force push | No | No |
| Allow deletion | No | No |

### 5.2 Branching strategy

The project uses two permanent branches and three types of supporting branches.

#### Permanent branches

```mermaid
gitGraph
    commit id: "init"
    commit id: "hotfix-v0.0.2"
    branch release
    branch hotfix
    branch develop
    commit id: "setup"
    branch feature/auth
    commit id: "signup"
    commit id: "verify"
    checkout develop
    merge feature/auth id: "merge auth"
    branch feature/session
    commit id: "create-session"
    commit id: "join-flow"
    checkout release
    commit id: "release v0.0.3"
    merge develop id: "release merge"
    checkout develop
    merge feature/session id: "merge session"
    checkout hotfix
    commit id: "hotfix-0.0.2"
    merge develop id: "hotfix merge"
    checkout main
    merge develop id: "v0.1.0" tag: "v0.1.0"
```

| Branch | Purpose | Lifetime | Deploys to |
| --- | --- | --- | --- |
| `main` | Production-ready code. Every merge into `main` represents a release and is tagged with a version number | Permanent | Production |
| `develop` | Integration branch for the next release. Contains the latest completed features | Permanent | Staging |

#### Supporting branches

| Branch type | Naming convention | Branches from | Merges into | Purpose |
| --- | --- | --- | --- | --- |
| Feature | `feature/<short-name>` (e.g., `feature/auth`, `feature/voting`) | `develop` | `develop` | Develop one user story or a small group of related stories |
| Release | `release-<version>` (e.g., `release-0.1.0`) | `develop` | `main` and `develop` | Prepare a release: final bug fixes, version bump, documentation updates. No new features |
| Hotfix | `hotfix-<version>` (e.g., `hotfix-0.1.1`) | `main` | `main` and `develop` | Fix a critical bug found in production without waiting for the next release |

#### Branch rules

- Feature branches are short-lived: ideally one to three days, never longer than one sprint (two weeks).
- Merges always use `--no-ff` (no fast-forward) to preserve the history that a feature existed as a group of commits.
- A feature branch is deleted after it is merged.
- Release branches are created when `develop` is ready for a release candidate. The version number is assigned on the release branch.
- Hotfix branches are created from `main` (from the tag of the current production version) and merged into both `main` and `develop`.
- Tags follow semantic versioning: `v<major>.<minor>.<patch>` (e.g., `v0.1.0`, `v0.1.1`).

### 5.3 Commit practices

| Practice | Rule |
| --- | --- |
| Commit frequency | At least once per working session. Small, focused commits that each do one thing |
| Commit message format | Imperative mood, present tense, max 72 characters for the subject line. Example: `Add verification code endpoint` |
| Message body | Optional, but required when the change is not obvious from the subject. Explains *why*, not *what* |
| Atomic commits | Each commit compiles and passes existing tests. No commits that break the build |
| Sensitive data | Never commit API keys, tokens, or credentials. Use environment variables and `.env` files listed in `.gitignore` |

Example commit messages:

```
Add OTP verification endpoint

The endpoint checks the code against the otp_codes table,
marks it as used, and returns a JWT for the matching user.
Covers story 2.
```

```
Fix participant count check on join

The previous query counted declined participants toward
the 8-person limit. Now only confirmed and pending
participants are counted.
```

### 5.4 Code review and pull requests

Every change reaches `develop` or `main` through a pull request (PR). Direct pushes to protected branches are blocked.

#### Pull request checklist

| # | Check | Responsibility |
| --- | --- | --- |
| 1 | PR title describes the change clearly | Author |
| 2 | PR description links to the user story or issue on the board | Author |
| 3 | The branch is up to date with its target (`develop` or `main`) | Author |
| 4 | All existing tests pass | Author (verified by CI when available) |
| 5 | New code has tests where applicable | Author |
| 6 | At least one reviewer from outside the author's area has approved | Reviewer |
| 7 | Review comments are resolved or addressed | Author |
| 8 | The merge uses `--no-ff` | Author or GitHub merge settings |

#### Review guidelines

- **Scope:** review the logic, not just the formatting. Check that the change matches the user story, handles errors, and does not break existing behaviour.
- **Timeliness:** reviews are completed within one working day. A PR left open for more than two days is raised at the next sync.
- **Tone:** comments are constructive and specific. Suggest an alternative when pointing out a problem.
- **Cross-area reviews:** the reviewer should be from a different area than the author (e.g., a back-end PR is reviewed by the front-end or QA member), as stated in the Project Charter under Accountability.

#### Review assignment

| Author's area | Reviewer |
| --- | --- |
| Front-end (Shatha, Fahad) | Asem or Hassan |
| Back-end / API (Asem) | Shatha, Fahad, or Hassan |
| Database / QA (Hassan) | Asem or Shatha |

### 5.5 Merge strategy

```mermaid
flowchart LR
    A["Feature branch"] -->|PR + review| B["develop"]
    B -->|Release branch + PR| C["main"]
    C -->|Tag| D["v0.1.0"]
    C -->|Hotfix branch + PR| B
```

1. **Feature → develop:** author creates a PR, at least one reviewer approves, CI passes (when available), and the merge uses `--no-ff`. The feature branch is deleted.
2. **develop → main (release):** a release branch is created from `develop`, final fixes are made, the version number is bumped, and the release branch is merged into both `main` (tagged) and `develop`. The release branch is deleted.
3. **main → develop (hotfix):** a hotfix branch is created from `main`, the fix is made, the patch version is bumped, and the hotfix branch is merged into both `main` (tagged) and `develop`. The hotfix branch is deleted.

### 5.6 Sprint workflow example

This is how the branching strategy maps to a typical sprint:

```
Sprint 1 — Foundation (weeks 7–8)

Day 1:
  git checkout -b feature/db-schema develop
  # Hassan: create tables, seed restaurant data
  # commit, push, open PR

Day 2:
  # Asem reviews and approves the PR
  git checkout develop
  git merge --no-ff feature/db-schema
  git branch -d feature/db-schema

  git checkout -b feature/auth develop
  # Asem: sign-up and verify endpoints

Day 3–4:
  git checkout -b feature/session-create develop
  # Asem: session creation and invite code
  # Meanwhile, Fahad works on feature/join-screen

Day 5:
  # PRs for auth and session-create are reviewed and merged
  # Fahad rebases feature/join-screen on develop

End of sprint:
  git checkout -b release-0.1.0 develop
  # bump version, fix any issues found
  git checkout main
  git merge --no-ff release-0.1.0
  git tag -a v0.1.0 -m "Sprint 1: foundation"
  git checkout develop
  git merge --no-ff release-0.1.0
  git branch -d release-0.1.0
```

### 5.7 Conflict resolution

| Situation | Action |
| --- | --- |
| Merge conflict on a PR | The author resolves the conflict locally, pushes the resolution, and notifies the reviewer |
| Two features touching the same file | The team coordinates during the daily check-in; one feature merges first, the second rebases |
| Disagreement on an approach | The area owner decides (API owner for cross-area technical decisions, PM for scope); the reasoning is written on the PR |

---

## 6. Quality assurance

This section defines the testing strategy, the tools and methods used, the test plan for each API endpoint, and the deployment pipeline for staging and production. Hassan Alhuzali owns QA; every team member writes tests for their own code.

### 6.1 Testing strategy

Thouq uses three levels of testing, each serving a different purpose:

| Level | What it tests | Scope | Speed | When it runs | Owner |
| --- | --- | --- | --- | --- | --- |
| Unit tests | Individual functions, classes, and methods in isolation | Narrow: one function or one class | Fast (seconds) | On every commit, in CI | Each developer for their own code |
| Integration tests | Interactions between services, and between the API and the database | Medium: two or more components together | Moderate (seconds to minutes) | On every PR, in CI | Each developer; Hassan reviews |
| End-to-end (E2E) tests | Complete user workflows from the API entry point to the database and back | Broad: full request-response cycle | Slower (minutes) | On staging before a release, and during sprint review | Hassan |

```mermaid
flowchart TD
    subgraph Testing["Testing pyramid"]
        direction TB
        E2E["E2E tests<br/>5–10 critical journeys<br/>curl against staging"]
        INT["Integration tests<br/>API + database<br/>pytest + test database"]
        UNIT["Unit tests<br/>functions and classes<br/>pytest"]
    end

    UNIT --- INT --- E2E

    style UNIT fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    style INT fill:#EEEDFE,stroke:#534AB7,color:#26215C
    style E2E fill:#FAEEDA,stroke:#854F0B,color:#412402
```

The testing pyramid is intentional: many fast unit tests at the base, fewer integration tests in the middle, and a small set of targeted E2E tests at the top. This keeps the feedback loop fast for developers while still catching issues at the system boundaries.

### 6.2 Unit tests

Unit tests verify individual functions and methods in isolation. They use mocks or stubs for external dependencies (database, OTP provider) so they run without infrastructure.

**Framework:** pytest (Python, back-end)

**What is tested:**

| Component | Examples |
| --- | --- |
| Recommendation engine | Filters correctly by budget ceiling, excludes restaurants outside the distance limit, scores cuisine matches, returns the correct number of results, handles conflicting preferences |
| Auth service | Generates a valid token, rejects an expired code, rejects a reused code, rate-limits resend requests |
| Voting service | Counts likes correctly, detects a tie, resolves a tie by rank when the timer expires, prevents duplicate votes |
| Preference service | Copies saved preferences to an outing, rejects edits after voting starts |
| Outing service | Rejects joining when the outing is full (8 participants), rejects joining after voting starts, validates status transitions |

**Naming convention:** `test_<function>_<scenario>_<expected>`, for example:

```python
def test_recommend_excludes_over_budget():
    """A restaurant with spend_low above the group's lowest budget_max is excluded."""

def test_settle_result_tie_falls_back_to_rank():
    """When tie-break votes are also tied, the item with the best rank wins."""

def test_join_outing_full_returns_409():
    """Joining an outing with 8 participants returns 409 OUTING_FULL."""
```

**Coverage target:** all Must Have stories (1–20) have at least one unit test for the happy path and one for the primary failure path.

### 6.3 Integration tests

Integration tests verify that two or more components work together correctly. They run against a real PostgreSQL test database (seeded with known data) and call the FastAPI endpoints directly.

**Framework:** pytest with FastAPI's `TestClient` and a test database

**What is tested:**

| Test area | What it checks |
| --- | --- |
| Auth flow | Sign up → verify → receive token → use token on a protected endpoint |
| Session creation | Create outing → invite code is unique → join with the code → participant count increments |
| Preference flow | Save preferences → join outing → preferences are copied → edit for outing → account defaults unchanged |
| Plan generation | All participants ready → plan is generated → correct number of plan items → outing status moves to `voting` |
| Voting flow | Cast votes → all voted → result settled → winner marked → consensus percentage correct |
| Guest flow | Join as guest → receive guest token → enter preferences → vote → see result |
| Error handling | Wrong token → 401, wrong role → 403, invalid state transition → 409 |

**Database setup:** each test run starts with a clean database seeded by a fixture script. The seed data includes a fixed set of restaurants (a subset of the Riyadh dataset), a test user, and a test group.

### 6.4 End-to-end tests with curl

End-to-end tests validate the complete user journey from the API's perspective, using `curl` as the testing tool. Each test is a shell script that calls the API endpoints in sequence, checks the HTTP status codes and response bodies, and fails on the first unexpected result.

**Tool:** curl (command-line HTTP client)

**Why curl:** it requires no additional dependencies, works on every developer's machine and in CI, and tests the API exactly as the app will call it — over HTTP with JSON bodies. It also makes the tests readable and easy to share with the team.

#### 6.4.1 E2E test scripts

Each script covers one critical user journey end to end:

**Test 1 — Sign up, log in, and save preferences**

```bash
#!/bin/bash
set -e
BASE_URL="http://localhost:8000/api/v1"

echo "=== Test 1: Sign up, log in, save preferences ==="

# 1. Request a code
REQ=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/auth/request-code" \
  -H "Content-Type: application/json" \
  -d '{"phone": "0500000001"}')
HTTP_CODE=$(echo "$REQ" | tail -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: request-code expected 200, got $HTTP_CODE"; exit 1; }
echo "  request-code: OK"

# 2. Verify code and create the account (mock OTP returns a fixed code in test mode)
VERIFY=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/auth/verify" \
  -H "Content-Type: application/json" \
  -d '{"phone": "0500000001", "code": "123456", "name": "Test User"}')
HTTP_CODE=$(echo "$VERIFY" | tail -1)
BODY=$(echo "$VERIFY" | head -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: verify expected 200, got $HTTP_CODE"; exit 1; }
TOKEN=$(echo "$BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")
echo "  verify: OK (token received)"

# 3. Save preferences
PREFS=$(curl -s -w "\n%{http_code}" -X PUT "$BASE_URL/users/me/preferences" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"liked_cuisines": ["italian", "japanese"], "allergies": ["peanuts"], "budget_min": 50, "budget_max": 150, "max_distance_km": 10, "seating_needs": ""}')
HTTP_CODE=$(echo "$PREFS" | tail -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: save prefs expected 200, got $HTTP_CODE"; exit 1; }
echo "  save preferences: OK"

# 4. Verify preferences were saved
GET_PREFS=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL/users/me/preferences" \
  -H "Authorization: Bearer $TOKEN")
HTTP_CODE=$(echo "$GET_PREFS" | tail -1)
BODY=$(echo "$GET_PREFS" | head -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: get prefs expected 200, got $HTTP_CODE"; exit 1; }
CUISINES=$(echo "$BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['liked_cuisines'])")
echo "  get preferences: OK (cuisines=$CUISINES)"

echo "=== Test 1 PASSED ==="
```

**Test 2 — Create session, join as guest, and collect preferences**

```bash
#!/bin/bash
set -e
BASE_URL="http://localhost:8000/api/v1"

echo "=== Test 2: Create session, join as guest, collect preferences ==="

# 1. Organizer logs in (assumes test user exists)
VERIFY=$(curl -s -X POST "$BASE_URL/auth/verify" \
  -H "Content-Type: application/json" \
    -d '{"phone": "0500000001", "code": "123456"}')
ORG_TOKEN=$(echo "$VERIFY" | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")

# 2. Create a session
SESSION=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/outings/session" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ORG_TOKEN" \
  -d '{"name": "Thursday dinner", "starts_at": "2026-12-01T19:00:00+03:00", "district": "00100001141"}')
HTTP_CODE=$(echo "$SESSION" | tail -1)
BODY=$(echo "$SESSION" | head -1)
[ "$HTTP_CODE" = "201" ] || { echo "FAIL: create session expected 201, got $HTTP_CODE"; exit 1; }
OUTING_ID=$(echo "$BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['outing_id'])")
INVITE_CODE=$(echo "$BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['invite_code'])")
echo "  create session: OK (code=$INVITE_CODE)"

# 3. Guest joins
GUEST=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/outings/$INVITE_CODE/join-guest" \
  -H "Content-Type: application/json" \
  -d '{"guest_name": "Guest Ahmed"}')
HTTP_CODE=$(echo "$GUEST" | tail -1)
BODY=$(echo "$GUEST" | head -1)
[ "$HTTP_CODE" = "201" ] || { echo "FAIL: join guest expected 201, got $HTTP_CODE"; exit 1; }
GUEST_TOKEN=$(echo "$BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['guest_token'])")
echo "  guest join: OK"

# 4. Guest enters preferences
GPREFS=$(curl -s -w "\n%{http_code}" -X PUT "$BASE_URL/outings/$OUTING_ID/preferences" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $GUEST_TOKEN" \
  -d '{"liked_cuisines": ["saudi", "lebanese"], "allergies": [], "budget_min": 30, "budget_max": 100, "max_distance_km": 5, "seating_needs": ""}')
HTTP_CODE=$(echo "$GPREFS" | tail -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: guest prefs expected 200, got $HTTP_CODE"; exit 1; }
echo "  guest preferences: OK"

# 5. Check outing state shows two participants
STATE=$(curl -s -X GET "$BASE_URL/outings/$OUTING_ID" \
  -H "Authorization: Bearer $ORG_TOKEN")
PCOUNT=$(echo "$STATE" | python3 -c "import sys,json; print(len(json.load(sys.stdin)['participants']))")
[ "$PCOUNT" = "2" ] || { echo "FAIL: expected 2 participants, got $PCOUNT"; exit 1; }
echo "  outing state: OK (participants=$PCOUNT)"

echo "=== Test 2 PASSED ==="
```

**Test 3 — Full decision flow: preferences → plan → vote → result**

```bash
#!/bin/bash
set -e
BASE_URL="http://localhost:8000/api/v1"

echo "=== Test 3: Full decision flow ==="

# Setup: create session with organizer and guest (reuse from Test 2 setup)
# ... (session creation and join steps) ...

# 1. Organizer starts preferences stage
START_PREFS=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/outings/$OUTING_ID/start-preferences" \
  -H "Authorization: Bearer $ORG_TOKEN")
HTTP_CODE=$(echo "$START_PREFS" | tail -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: start-preferences expected 200, got $HTTP_CODE"; exit 1; }
echo "  start preferences: OK"

# 2. Both mark ready
curl -s -X POST "$BASE_URL/outings/$OUTING_ID/preferences/ready" \
  -H "Authorization: Bearer $ORG_TOKEN" > /dev/null
READY=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/outings/$OUTING_ID/preferences/ready" \
  -H "Authorization: Bearer $GUEST_TOKEN")
HTTP_CODE=$(echo "$READY" | tail -1)
BODY=$(echo "$READY" | head -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: mark ready expected 200, got $HTTP_CODE"; exit 1; }
ALL_READY=$(echo "$BODY" | python3 -c "import sys,json; print(json.load(sys.stdin).get('all_ready', False))")
echo "  all ready: $ALL_READY"

# 3. Get the plan
PLAN=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL/outings/$OUTING_ID/plan" \
  -H "Authorization: Bearer $ORG_TOKEN")
HTTP_CODE=$(echo "$PLAN" | tail -1)
BODY=$(echo "$PLAN" | head -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: get plan expected 200, got $HTTP_CODE"; exit 1; }
ITEM_COUNT=$(echo "$BODY" | python3 -c "import sys,json; print(len(json.load(sys.stdin)['plan_items']))")
echo "  plan generated: OK ($ITEM_COUNT items)"

# 4. Extract plan item IDs and vote
ITEM1=$(echo "$BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['plan_items'][0]['plan_item_id'])")

# Organizer votes like on first item
curl -s -X POST "$BASE_URL/outings/$OUTING_ID/votes" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ORG_TOKEN" \
  -d "{\"plan_item_id\": \"$ITEM1\", \"liked\": true}" > /dev/null

# Guest votes like on first item
curl -s -X POST "$BASE_URL/outings/$OUTING_ID/votes" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $GUEST_TOKEN" \
  -d "{\"plan_item_id\": \"$ITEM1\", \"liked\": true}" > /dev/null

# (Vote on remaining items similarly...)

# 5. Organizer ends voting
END=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/outings/$OUTING_ID/end-voting" \
  -H "Authorization: Bearer $ORG_TOKEN")
HTTP_CODE=$(echo "$END" | tail -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: end-voting expected 200, got $HTTP_CODE"; exit 1; }
echo "  end voting: OK"

# 6. Get the result
RESULT=$(curl -s -w "\n%{http_code}" -X GET "$BASE_URL/outings/$OUTING_ID/result" \
  -H "Authorization: Bearer $ORG_TOKEN")
HTTP_CODE=$(echo "$RESULT" | tail -1)
BODY=$(echo "$RESULT" | head -1)
[ "$HTTP_CODE" = "200" ] || { echo "FAIL: get result expected 200, got $HTTP_CODE"; exit 1; }
WINNER=$(echo "$BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['winner']['name_ar'])")
SUPPORT=$(echo "$BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['winner']['support_percentage'])")
echo "  result: OK (winner=$WINNER, support=$SUPPORT%)"

echo "=== Test 3 PASSED ==="
```

**Test 4 — Outing full: join rejected at 8 participants**

```bash
#!/bin/bash
set -e
BASE_URL="http://localhost:8000/api/v1"

echo "=== Test 4: Join rejected when outing is full ==="

# Setup: create session and add 7 guests (organizer + 7 = 8)
# ... (session creation) ...

for i in $(seq 1 7); do
  GUEST_JOIN=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/outings/$INVITE_CODE/join-guest" \
    -H "Content-Type: application/json" \
    -d "{\"guest_name\": \"Guest $i\"}")
  HTTP_CODE=$(echo "$GUEST_JOIN" | tail -1)
  [ "$HTTP_CODE" = "201" ] || { echo "FAIL: guest $i join expected 201, got $HTTP_CODE"; exit 1; }
done
echo "  7 guests joined (total 8): OK"

# 9th person tries to join
REJECT=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/outings/$INVITE_CODE/join-guest" \
  -H "Content-Type: application/json" \
  -d '{"guest_name": "Guest 8"}')
HTTP_CODE=$(echo "$REJECT" | tail -1)
[ "$HTTP_CODE" = "409" ] || { echo "FAIL: 9th join expected 409, got $HTTP_CODE"; exit 1; }
ERROR_CODE=$(echo "$REJECT" | head -1 | python3 -c "import sys,json; print(json.load(sys.stdin)['error']['code'])")
[ "$ERROR_CODE" = "OUTING_FULL" ] || { echo "FAIL: expected OUTING_FULL, got $ERROR_CODE"; exit 1; }
echo "  9th join rejected: OK (OUTING_FULL)"

echo "=== Test 4 PASSED ==="
```

**Test 5 — Allergy aggregation: combined warning, no names**

```bash
#!/bin/bash
set -e
BASE_URL="http://localhost:8000/api/v1"

echo "=== Test 5: Allergy aggregation ==="

# Setup: create session, two participants with different allergies
# ... (session creation, two participants join) ...

# Participant 1 sets allergies: peanuts
curl -s -X PUT "$BASE_URL/outings/$OUTING_ID/preferences" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN1" \
  -d '{"liked_cuisines": ["italian"], "allergies": ["peanuts"], "budget_min": 50, "budget_max": 150, "max_distance_km": 10, "seating_needs": ""}' > /dev/null

# Participant 2 sets allergies: shellfish, dairy
curl -s -X PUT "$BASE_URL/outings/$OUTING_ID/preferences" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN2" \
  -d '{"liked_cuisines": ["japanese"], "allergies": ["shellfish", "dairy"], "budget_min": 30, "budget_max": 100, "max_distance_km": 8, "seating_needs": ""}' > /dev/null

# Both mark ready, plan is generated
# ...

# Get plan and check allergy_warning
PLAN=$(curl -s -X GET "$BASE_URL/outings/$OUTING_ID/plan" \
  -H "Authorization: Bearer $TOKEN1")
ALLERGIES=$(echo "$PLAN" | python3 -c "import sys,json; print(sorted(json.load(sys.stdin)['allergy_warning']))")
echo "  allergy_warning: $ALLERGIES"
# Should contain [dairy, peanuts, shellfish] — combined, no names attached

echo "=== Test 5 PASSED ==="
```

#### 6.4.2 E2E test coverage

| # | Test script | Stories covered | Critical path |
| --- | --- | --- | --- |
| 1 | Sign up, log in, save preferences | 1, 2, 3 | Authentication and profile setup |
| 2 | Create session, join as guest, collect preferences | 4, 5, 7, 9 | Session creation and guest flow |
| 3 | Full decision flow: preferences → plan → vote → result | 8, 10, 11, 12, 13, 15 | Core product loop |
| 4 | Outing full: join rejected at 8 participants | 6, 7 | Capacity enforcement |
| 5 | Allergy aggregation: combined warning, no names | 9, 11 | Privacy and safety |
| 6 | Tie-break: tied vote → final vote → result | 12, 14 | Tie resolution |
| 7 | Group flow: create group → start new outing → confirm attendance | 16, 18, 19 | Group lifecycle |

### 6.5 Test plan by API endpoint

Every endpoint in Section 4 is tested at least once. The table below maps each endpoint to its test cases.

| Endpoint | Happy path | Failure paths |
| --- | --- | --- |
| `POST /auth/request-code` | Code sent (200) | Invalid phone (422), rate limited (429), SMS failed (503) |
| `POST /auth/verify` | Token returned (200), new account created | Wrong code (401), expired code (401), name required (422), too many attempts (429) |
| `POST /auth/resend-code` | New code sent (200) | No pending code (404), rate limited (429), SMS failed (503) |
| `POST /auth/push-token` | Token stored (200) | No auth (401) |
| `POST /auth/logout` | Push token cleared and every earlier token refused (204) | No auth, or a token from before a logout (401) |
| `POST /groups` | Group and first outing created (201) | No auth (401) |
| `GET /groups` | List returned (200) | No auth (401) |
| `GET /groups/{id}` | Details returned (200) | Not a member (403), not found (404) |
| `POST /groups/{id}/outings` | Outing created (201) | Not organizer (403) |
| `DELETE /groups/{id}/members/{uid}` | Member removed (200) | Not organizer (403) |
| `POST /outings/session` | Session created (201) | No auth (401) |
| `POST /outings/{code}/join` | Joined (200) | Outing full (409), voting started (409) |
| `POST /outings/{code}/join-guest` | Joined with guest token (201) | Outing full (409), voting started (409) |
| `GET /outings/{id}` | State returned (200) | Not a participant (403) |
| `POST /outings/{id}/attendance` | Attendance recorded (200) | Not a participant (403) |
| `POST /outings/{id}/start-preferences` | Status → preferences (200) | Not organizer (403), wrong stage (409) |
| `POST /outings/{id}/start-voting` | Status → voting (200) | Not organizer (403) |
| `DELETE /outings/{id}/participants/{pid}` | Removed (200) | Not organizer (403) |
| `GET /users/me/preferences` | Preferences returned (200) | No auth (401) |
| `PUT /users/me/preferences` | Saved (200) | No auth (401) |
| `PUT /outings/{id}/preferences` | Updated (200) | Locked after voting (409) |
| `POST /outings/{id}/preferences/ready` | Marked ready (200) | Already ready (409) |
| `GET /outings/{id}/plan` | Plan returned (200) | No plan yet (404) |
| `GET /restaurants/{id}` | Details returned (200), with the outing's reason for a member (200) | Not found (404), outing reason for a non-member (403) |
| `GET /restaurants` | List returned (200), filtered list (200), empty list (200) | Bad `limit`, unknown cuisine key or district (422), database unavailable (503) |
| `GET /users/me/recommendations` | Suggestions returned (200), empty list (200) | No auth or guest pass (401), distance limit without a location (422), unknown district (404) |
| `POST /outings/{id}/votes` | Vote recorded or changed (200); the last answer ends voting | Wrong stage (409), another outing's suggestion (404), not a participant (403) |
| `GET /outings/{id}/votes` | Own answers and counts (200) | Not a participant (403) |
| `POST /outings/{id}/end-voting` | Result settled (200) | Not organizer (403) |
| `GET /outings/{id}/result` | Winner, or no winner with a reason (200) | Not decided yet (409) |

### 6.6 Bug tracking

| Practice | Detail |
| --- | --- |
| Tool | GitHub Issues on the project repository |
| Labels | `bug`, `priority:high`, `priority:medium`, `priority:low`, `area:backend`, `area:frontend`, `area:database` |
| Bug report template | Title, steps to reproduce, expected behaviour, actual behaviour, environment (OS, device, API version), screenshots or curl output |
| Severity | **Critical:** blocks a Must Have story or causes data loss. **High:** breaks a Should Have story or a common path. **Medium:** incorrect behaviour in an edge case. **Low:** cosmetic or minor UX issue |
| Triage | Hassan reviews new bugs daily, assigns severity and owner, and links them to the relevant user story |
| Verification | The reporter (or Hassan) verifies the fix on staging before the issue is closed |

### 6.7 Deployment pipeline

The deployment pipeline moves code from a developer's machine through staging to production, with quality gates at each step.

```mermaid
flowchart LR
    DEV["Developer<br/>local machine"] -->|push to<br/>feature branch| PR["Pull request"]
    PR -->|CI checks pass<br/>+ reviewer approves| DEV_BRANCH["develop"]
    DEV_BRANCH -->|auto-deploy| STAGING["Staging<br/>environment"]
    STAGING -->|E2E tests pass<br/>+ team review| REL["Release branch"]
    REL -->|merge + tag| MAIN["main"]
    MAIN -->|manual deploy| PROD["Production<br/>environment"]

    classDef env fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    classDef gate fill:#FAEEDA,stroke:#854F0B,color:#412402
    class STAGING,PROD env
    class PR,REL gate
```

#### 6.7.1 Environments

| Environment | Purpose | URL | Deploys from | Database |
| --- | --- | --- | --- | --- |
| Local | Development and unit tests | `localhost:8000` | Developer's branch | Local PostgreSQL or Docker |
| Staging | Integration and E2E tests, team review, usability testing with real groups | Configured per deployment | `develop` (automatic) | Staging database (seeded with test data + restaurant dataset) |
| Production | Live app for real users | Configured per deployment | `main` (manual, after release) | Production database |

#### 6.7.2 Quality gates

| Gate | When | What must pass | Who decides |
| --- | --- | --- | --- |
| PR review | Before merge to `develop` | Unit tests pass, integration tests pass, at least one cross-area reviewer approves | Reviewer |
| Staging validation | Before creating a release branch | All E2E test scripts pass on staging, no critical or high bugs open | Hassan (QA) |
| Release approval | Before merge to `main` | Staging validation passed, PM confirms scope, version number bumped | Shatha (PM) |
| Production smoke test | After deploy to production | Tests 1–3 from the E2E suite run against production to confirm the deploy is healthy | Hassan |

Local database setup now uses PostgreSQL 18 with separate `thouq_dev` and
`thouq_test` databases and Alembic migrations. See the [database guide](../database/README.md)
for the executable setup, connection isolation diagram, and current test commands.
The DB-02 baseline establishes migration tracking only; application table migrations
and full journey validation remain separate work. The CI YAML below is a future
pipeline sketch, not a runnable validation record.

#### 6.7.3 CI pipeline (planned)

When CI is configured (GitHub Actions), the following jobs run automatically:

```yaml
# .github/workflows/ci.yml (planned)
name: CI
on:
  pull_request:
    branches: [develop, main]
  push:
    branches: [develop]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:18
        env:
          POSTGRES_DB: thouq_test
          POSTGRES_USER: thouq
          POSTGRES_PASSWORD: test
        ports:
          - 5432:5432
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: pytest tests/unit/ -v
      - run: pytest tests/integration/ -v
      - run: |
          # Start the server in test mode
          uvicorn app.main:app --host 0.0.0.0 --port 8000 &
          sleep 3
          # Run E2E smoke tests
          bash tests/e2e/test_01_signup_login.sh
          bash tests/e2e/test_02_session_guest.sh
```

#### 6.7.4 Rollback procedure

| Situation | Action |
| --- | --- |
| Production deploy fails smoke tests | Revert to the previous release tag: `git checkout main && git reset --hard <previous-tag> && git push --force-with-lease` |
| Critical bug found in production | Create a hotfix branch from `main`, fix, merge into `main` and `develop`, tag, and deploy |
| Database migration fails | Migrations are reversible; run the down migration and redeploy the previous version |

### 6.8 Testing schedule

| Phase | Testing activity | Owner |
| --- | --- | --- |
| Sprint 1 (weeks 7–8) | Write unit tests for auth, outing, and preference services. Write integration tests for the session-creation and join flows. Run E2E tests 1 and 2 on staging | Hassan + each developer |
| Sprint 2 (weeks 9–10) | Write unit tests for the recommendation engine and voting service. Write integration tests for the plan and voting flows. Run all E2E tests on staging | Hassan + each developer |
| Closure (weeks 11–12) | Run the full E2E suite. Test with five real groups. Fix bugs. Verify fixes on staging. Final production smoke test | Hassan |

### 6.9 Recommendation engine test cases

The recommendation engine is the most complex component and has its own dedicated test suite. These are unit tests, but they are listed separately because they test a critical product requirement: zero constraint violations.

| # | Test case | Input | Expected result |
| --- | --- | --- | --- |
| 1 | Budget filter | Group lowest `budget_max` = 80 SAR | No restaurant with `spend_low` > 80 in the result |
| 2 | Distance filter | Group shortest `max_distance_km` = 3 km | No restaurant farther than 3 km from the meeting area |
| 3 | Cuisine match scoring | Two participants like Italian, one likes Japanese | Italian restaurants score higher than Japanese |
| 4 | No matching restaurants | Filters leave zero restaurants | The engine returns an empty list with a message, not an error |
| 5 | Brand deduplication | Two branches of the same brand are in the area | Only one branch appears in the plan |
| 6 | Meal fit | Outing at 20:00 (dinner) | No restaurants with `meal_fit_dinner = 0` in the result |
| 7 | Mixed preferences | One participant wants Italian, one wants Japanese, one wants Saudi | The plan includes a mix, not just the majority's preference |
| 8 | Single participant | Only the organizer (no group input) | The engine returns results based on the organizer's preferences alone |
| 9 | All preferences empty | Participants joined but entered no preferences | The engine returns restaurants ranked by `quality_score` and `group_fit` |
| 10 | Result count | Normal input | The engine returns exactly three restaurants (or fewer if fewer qualify) |
