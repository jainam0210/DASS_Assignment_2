# Software Testing & Quality Assurance Suite

Three complementary testing projects completed in March 2026 for the **Design and Analysis of Software Systems** course at **IIIT Hyderabad**. Contributor: **Jainam Modi**.

The objective was to understand testing methodologies, identify software defects, document reproducible failures and validate behavior. Testing makes assumptions explicit: inspecting branches reveals logical errors, exercising module boundaries exposes inconsistent state, and checking an API against its contract detects externally visible defects.

## Components and attribution

| Component | Method | Project contribution |
| --- | --- | --- |
| MoneyPoly | White-box testing | Tested and corrected a course-provided Python game; the original application was not developed by the contributor. |
| StreetRace Manager | Integration testing | Developed a modular Python CLI and scenarios connecting its modules as part of this project. |
| QuickCart | Black-box REST API testing | Developed automated API tests and defect reports for a provided service; its internal implementation was not developed by the contributor. |

## Repository and technologies

- `whitebox/code/`: MoneyPoly application; `whitebox/tests/`: behavioral tests; `whitebox/diagrams/`: control flow graph; `whitebox/report.pdf`: analysis and fixes.
- `integration/code/`: StreetRace modules, CLI and [architecture report](integration/code/report.md); `integration/tests/`: scenarios, fixtures, orchestration helpers and [test catalog](integration/tests/report.md); `integration/diagrams/`: call graph; `integration/report.pdf`: original report.
- `blackbox/tests/`: fourteen API test iterations; `blackbox/report.pdf`: test descriptions and defect evidence.

Stack: Python 3, pytest, Requests, Pylint and Docker for the externally supplied QuickCart image. MoneyPoly and StreetRace use in-memory Python objects; no database or web framework is established by the supplied application source. No dependency manifest or pinned environment is provided.

## MoneyPoly: white-box testing

MoneyPoly is a turn-based property trading CLI with players, a board, dice, cards, a bank, properties and game orchestration. Source inspection guides tests of internal decisions and state transitions.

The [control flow graph](whitebox/diagrams/Task_1.1_CFG.jpeg) accompanies the analysis. Relevant branch paths include doubles versus ordinary rolls, passing GO versus ordinary movement, affordable versus rejected purchases, mortgaged versus rent-bearing properties, jail release and bankruptcy cleanup. Tests target both normal and exceptional paths; this is branch-oriented test design, not a measured branch coverage claim.

The existing suite covers dice ranges and streaks, bank transactions, player movement and assets, property ownership and mortgages, board lookups, card decks, UI input, winner selection, rent, purchases, jail and elimination. Edge cases include negative collections, exact purchase funds, mixed ownership and transferring money between both parties.

The report documents **11 logical defects**, whose corrections are present in the source: six-sided dice range; complete-group ownership using `all`; salary on passing GO; ignoring non-positive bank collections; reducing reserves for loans; including property prices in net worth; choosing the highest-worth winner; resetting houses on bankruptcy; accepting exact-funds purchases; crediting rent to owners; and debiting jail fines from players. These are historical project fixes, not changes made by this documentation update.

Pylint analysis records seven cleanup iterations covering docstrings, unused imports/variables, formatting, long lines, initialization and exception handling. Some design and import diagnostics were suppressed, so warning removal must not be equated with eliminating every underlying issue. No verified aggregate Pylint score or numerical code/branch coverage measurement is available.

## StreetRace Manager: integration testing

Eight implemented domain modules are coordinated by `main.py`:

| Module | Responsibility |
| --- | --- |
| `registration.py` | Validate and register unique crew identities and roles. |
| `crew_management.py` | Assign roles and skills (1–100), and retrieve assignments. |
| `inventory.py` | Maintain cars, parts, tools, cash and snapshots. |
| `race_management.py` | Define races and store driver/car entries. |
| `results.py` | Record results and aggregate wins and prize rankings. |
| `mission_planning.py` | Match required roles against available crew roles. |
| `sponsorships.py` | Track contract win targets and return completion payouts. |
| `garage_upgrades.py` | Validate affordability and return upgrade costs/stat changes. |

Domain modules are deliberately decoupled. The CLI imports them and applies cross-module rules; the [call graph](integration/diagrams/Task_2.1_Call_Graph.jpeg) and architecture report provide supporting material. Registration supplies member names as IDs; crew assignments gate driver race entry and mission readiness. Results feed prize cash into inventory; sponsorship wins return payouts to inventory. Garage purchases consume current cash and return changes that orchestration applies to car statistics and funds. Repair workflows require a mechanic.

Tests use fixtures and `integration_helpers.py` to implement these interactions. Scenarios include registration/role gating, duplicate entries, exact and cumulative cash flows, rankings, duplicate required roles, role normalization, sponsorship thresholds and one-time payouts, insufficient-funds rejection without state changes, stacked upgrades and combined race/repair/upgrade workflows. They validate interface contracts and state consistency across modules, but helper-based scenarios do not prove every interactive CLI path. No distinct historical StreetRace defect/fix inventory is established by the reports; scenarios intended to prevent bugs are not counted as discovered defects.

## QuickCart: black-box REST API testing

QuickCart exposes shopping operations through HTTP at `http://localhost:8080`. Tests use Requests and pytest without inspecting server internals. Fourteen iterations cover administrative users/carts, orders/products, coupons/tickets/addresses, profiles, addresses, products, carts, coupons, checkout, wallets, loyalty, orders/invoices, reviews and support tickets.

Assertions validate HTTP status codes, JSON shapes, identifiers, field values and state changes across requests. Invalid-input tests exercise missing headers/fields, wrong types, malformed identifiers and immutable fields. Boundary analysis covers quantities, monetary thresholds, string lengths and ratings. Business checks compare product prices, cart arithmetic, wallet debits, loyalty redemption, invoice tax and cash-on-delivery limits. Some tests skip when suitable server data is absent or conditionally inspect optional fields; results depend on service state.

The original report contains **26 numbered bug reports**, including invalid phone/pincode acceptance, stale address responses, mutable protected fields, price inconsistencies, inactive product exposure, invalid cart quantities, cart arithmetic errors, missing-product handling, COD limits, incorrect wallet arithmetic, loyalty rejection, invoice GST, order status handling, invalid reviews and ticket-length boundaries. Several entries overlap (notably wallet/cart arithmetic); 26 is a report-entry count, not a deduplicated root-cause count. No QuickCart fix is verified because server internals are unavailable. No internal coverage is claimed.

## Test inventory and workflow

Counts below describe source-defined pytest functions and parametrization expansion, not a fresh passing run. Loop iterations inside functions are not separate pytest cases.

| Component | Test functions | Source-expanded cases |
| --- | ---: | ---: |
| MoneyPoly | 67 | 67 |
| StreetRace Manager | 33 | 74 |
| QuickCart | 259 | 277 |
| **Total** | **359** | **418** |

Counts were checked by parsing test definitions and literal parametrization lists; actual pytest collection remains unverified in this environment.

Start with source/contracts and reports, identify branches or interactions, run the relevant suite, compare observed behavior with expected rules, record reproducible defects, and rerun existing regression cases after historical corrections.

With Python 3, pytest and Requests already available, run from the repository root:

```bash
python3 whitebox/code/main.py
python3 integration/code/main.py
python3 -m pytest whitebox/tests/
python3 -m pytest integration/tests/
python3 -m pytest blackbox/tests/
```

Run the suites separately to avoid import-path interactions. The API suite requires a running service and mutates its data. The original README gives this Docker procedure:

```bash
docker load -i quickcart_image_x86.tar
docker run -p 8080:8080 quickcart
```

The image archive is absent from this checkout. Obtain an authorized compatible course image separately; the image name/tag and startup have not been verified here. Do not use production data. During this documentation review, collection could not run because the available Python environment lacks pytest; no dependencies were installed and no passing results are claimed.

## Learning outcomes and limitations

The work demonstrates control flow reasoning, boundary value analysis, negative testing, regression testing, modular design, interface contracts, state-transition validation, defect reporting and separating expected behavior from observed evidence. The integration report historically lists 74 executed cases; this is not a current execution result.

All StreetRace state is in memory. API tests rely on seeded users/products, shared mutable state and fixed localhost configuration. MoneyPoly dice-range checks include random sampling. No automated coverage artifact, pinned dependency configuration or CI pipeline is provided. Endpoint coverage is described by feature area rather than an unverified endpoint total.


