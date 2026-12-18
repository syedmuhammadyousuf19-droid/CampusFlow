# CampusFlow response checks

One warm session per run, fictional data. These observations depend on host load and network latency. They are not time guarantees.

## Public navigation baseline before changes

The browser recorded pointer-down until Streamlit returned to idle plus two animation frames. Dropdown opening was measured to listbox appearance plus one frame. Each page was visited once per viewport in Chromium. Deferred charts and intentional animations can finish later.

| Page | Mobile picker opens (ms) | Mobile page (ms) | Desktop sidebar page (ms) |
|---|---:|---:|---:|
| Students | 121 | 408 | 271 |
| Courses | 32 | 284 | 281 |
| Registrations | 30 | 251 | 271 |
| Results & merit | 22 | 279 | 328 |
| Scholarships | 23 | 226 | 228 |
| Prerequisites | 35 | 349 | 372 |
| Service desk | 24 | 307 | 380 |
| Campus routes | 42 | 322 | 401 |
| Documents | 45 | 323 | 303 |
| Visualizer | 29 | 595 | 332 |
| Compare trees | 23 | 530 | 548 |
| Performance | 28 | 573 | 598 |
| Memory | 29 | 372 | 301 |
| Textbook guide | 30 | 388 | 425 |
| Dashboard | 22 | 337 | 436 |

## Local checks after changes

Run `python -m benchmarks.controls > controls.csv` with the development requirements installed. [Full run](control-timings.csv) covers 330 Streamlit AppTest interactions, including all 56 Visualizer examples, operation choices and their action buttons. The median Python rerun including test harness overhead was 76.77 ms, with 95% at or below 241.85 ms. The slowest sample was 670.88 ms on Access in the positional list. Browser and network latency are excluded. Some selections intentionally repeat defaults. The benchmark checks for exceptions and app errors. Functional assertions are in the pytest suite.

A separate local Chromium session exercised 17 expandable sections and the session export. Opening took 10–61 ms and closing took 517–572 ms including Streamlit's collapse transition. The download event arrived in 20 ms. Both route dropdowns changed the rendered path. The Visualizer accepted Previous immediately after Next. Graph operation histories are now separated by direction. Controls embedded in browser, OS, Streamlit host or Plotly toolbars were outside this check.
