# CampusFlow
Smart University Management System implementing Data Structures and Algorithms using Python and Streamlit.

**Sindh Madressatul Islam University** · Software Engineering · Semester 3
**Data Structures (Theory)** · Python 3.11

CampusFlow connects university workflows to the data structures that implement them. The project demonstrates how to choose a representation, explain an invariant, compare asymptotic bounds and test an implementation against observable results. All demonstration records are fictional.

![Dashboard showing course enrollment and recent registrations](screenshots/dashboard.png)

## Presentation and report

[PowerPoint slides](documentation/CampusFlow_Presentation.pptx) · [PDF report](documentation/CampusFlow_Report.pdf) · [Editable Word report](documentation/CampusFlow_Report.docx) · [Live demo](https://campusflow-dsa.streamlit.app/)

In **Students**, type `06` to see Ali Mir, then clear the filter. In **Service desk**, compare FIFO with urgent service. In **Campus routes**, check why the three-edge walk from Gate to Engineering takes only seven minutes.

## Fees & vouchers

Open **Academics → Fees & vouchers**. Choose a student and semester. Adjust the semester charges, tuition scholarship percentage and due date. With Rs. 65,000 tuition, Rs. 5,000 other fees and 25% tuition relief, the balance is Rs. 53,750. Download the three-copy PDF. All amounts are whole PKR. Every document is fictional and cannot be used for payment.

In **Ledger**, queue a partial or full payment and process the oldest request. Undo restores the previous snapshot. Check overdue balances by the Karachi calendar date. **Student profile** includes marks, registrations, payments and a printable result card. The scholarship percentage is entered manually. A student with a voucher cannot be deleted while the voucher exists.

[Voucher view](screenshots/fees.png) · [Mobile](screenshots/fees-mobile.png) · [Ledger](screenshots/ledger.png) · [Student profile](screenshots/profile.png) · [Example voucher PDF](documentation/Example_voucher.pdf)

## Run locally

From the repository root, use Python 3.11 and a fresh virtual environment.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
streamlit run app.py
```

In Windows PowerShell, create the environment with `py -3.11 -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`. Open the local address printed by Streamlit. Use the Streamlit settings menu to switch themes. No keys or paid services are required.

## Finding your way around

On phones the sidebar closes after a page selection. Performance uses cards on narrow screens and a sortable, downloadable table on wider screens.

On a phone, tap the current page name above the heading to switch pages. The upper-left chevron opens the sidebar with collapsible Academics, Campus services and DSA learning sections. The dashboard also links directly to Students, Courses and Campus routes. Adding a student or course clears the fields and flags the new row. Duplicate IDs keep the form open for correction. Open the edit panel to change or delete an entry. Undo, Redo and JSON import/export are under Session tools. The Textbook guide opens one chapter at a time, with the complete matrix and theory notes available below it.

The campus diagram fits its container and stays fixed on tap. Choose From and To to change the highlighted walk. Path closures lets you block a road. Reset map restores the default endpoints, all paths and shortest-route mode. The green route uses the fictional walking times shown on the paths.

## Demonstration route

1. Open **Students**. Add an ID and name, register the student for a course, then undo and redo. Use **Service desk** to compare FIFO and urgent dispatch.
2. Enter scores under **Results & merit**. Choose a sort, request the kth rank and inspect **Scholarships**. Both use the mean of available marks. Missing scores are excluded and earlier records win ties. These are illustrative rules.
3. Open **Compare trees**. Enter `30 20 10` and choose AVL to see a right rotation. Keys on this page are strings. Use equal-width numbers or the visualizer for numeric ordering. Compare all six implementations on the same input.
4. Search for `spring` in **Documents**. Compare three matching rules, autocomplete and a Huffman round trip.
5. Close a path under **Campus routes** and compare Dijkstra with two network plans. Create a dependency cycle under **Prerequisites**.
6. In **Visualizer**, select Dynamic array. Choose Append, enter a number and press Append. Use Next step to follow the code. To replay multiple commands, enable Advanced JSON input, keep arguments `[[2,3,7]]` and enter `[["append",[8]],["insert",[1,4]],["pop",[0]]` as operations. Inspect the buffer and line events. Reset restores the example. Randomized algorithms replay with the same seed within a single run.
7. Use **Performance** for measured trials. Compare **Memory** with the theoretical costs in **Textbook guide**.

## Architecture

| Location | Responsibility |
|---|---|
| app.py, components/, assets/, .streamlit/ | Streamlit navigation, forms, tables, responsive CSS and theme settings |
| modules/fees.py, modules/finance.py, modules/printouts.py | Fee calculations, indexed ledger and PDF reports |
| modules/cloud.py, supabase/migrations/ | Optional Supabase Auth, revision checks and database policies |
| modules/state.py, data/sample.json | Validated session model, custom containers, import/export snapshots |
| modules/ | Results, search, planning, tree comparison and interactive examples |
| data_structures/ | Arrays, linked structures, priority queues, maps and trees |
| algorithms/ | Recursion, analysis, sorting, text, graphs and memory |
| visualizations/, utils/ | Plotly node and edge diagrams and bounded Python tracing |
| tests/, .github/workflows/tests.yml | Pytest, Streamlit AppTest and Python 3.11 CI |
| COVERAGE.md, documentation/THEORY.md | Section matrix, invariants, definitions, costs and examples |

The teaching implementations use basic Python containers for storage. Python's AST parser accepts arithmetic syntax, and the expression evaluator walks a custom tree. HTMLParser tokenizes tags. Plotly renders results. Tests use Python sorting and string search as reference answers. The core algorithms use custom sorting, heaps and graph traversal.

## Deploy on Streamlit Community Cloud

1. Make sure the GitHub branch contains this project with `app.py`, `requirements.txt` and `data/sample.json` at the paths shown above.
2. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) and connect the GitHub account with repository access.
3. Create an app from the existing repository. Choose `syedmuhammadyousuf19-droid/CampusFlow`, the branch containing this implementation, and `app.py`.
4. Under advanced settings choose Python 3.11. Leave secrets empty. See [browser storage and backups](documentation/STORAGE.md). Deploy and inspect the build log.
5. Check the dashboard and route planner. Export JSON, open a new session and import the file. Share the generated app URL after these checks.

### Data lifetime and limits

No login is required. Everyone can test adding, editing and deleting fictional records. Changes save in this browser profile. Wait for **Saved in this browser** before leaving. Other browsers start with an independent sample. **Export session** keeps a backup for another device. Under **Reset demo**, choose **Restore sample records** to restart. Clearing browser data or using private browsing may erase changes. Undo history is session-only. Import replaces the active records after validation. It can be undone within that session. The file contains students, courses, current registrations, pending tickets, marks, vouchers and queued payments. It excludes undo stacks, recent lookups, staff rotation, temporary graphs and demonstration inputs. Temporary merge files are deleted after use.

The separate Supabase project is private and disconnected from the public classroom demo. Do not upload personal data. Registration history tracks current entries in insertion order and withdrawal removes the entry. Marks may be entered independently of registration. JSON import is limited to 2 MB and 500 rows per collection. The prerequisite picker supports up to 50 courses. Timings vary with host load. Large trees may crowd the chart. Trace replay shows the first 350 events and selected locals. Some algorithms share a demonstration or are accessible through a dedicated page. The explorer does not expose every internal helper as an independent operation. Balancing events are textual and diagrams show the resulting structure.

## Verification and report images

Install requirements-dev.txt for the test suite. Run `python -m pytest -q` from the root. See [local test results](documentation/tests.txt). GitHub Actions runs the same suite on pushes and pull requests when enabled. The invariant tests check tree ordering, height, coloring and page occupancy across randomized insert/delete sequences.

[Desktop dashboard](screenshots/dashboard.png) · [Mobile dashboard](screenshots/mobile.png) · [Mobile menu](screenshots/menu.png) · [Campus routes](screenshots/routes.png) · [Mobile routes](screenshots/mobile-routes.png) · [Compare trees](screenshots/tree.png)

## Academic reference

Michael T. Goodrich, Roberto Tamassia and Michael H. Goldwasser. *Data Structures and Algorithms in Python*. Wiley, 2013. The [chapter matrix](COVERAGE.md) maps the topics to original Python implementations. See the [theory guide](documentation/THEORY.md) for complexity and correctness notes.

MIT license. See [LICENSE](LICENSE).
