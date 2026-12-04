# Campus Events Information Service

A read-only Flask API for the eight campus events provided in Homework 4. The project includes event lookup, case-insensitive category filtering, average attendance, local MapReduce category counts, and NetworkX collaboration analysis.

## Installation

Run these commands in the project directory (Python 3):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install flask networkx pylint
```

`unittest` is included with Python and requires no installation.

## Run the application

With the virtual environment activated:

```bash
python hw4.py
```

This prints every organizer's degree centrality and identifies all organizers tied for the highest value, then starts Flask at `http://127.0.0.1:5000`. Press Ctrl+C to stop the server.

Alternatively, start only the API using:

```bash
python -m flask --app hw4 run
```

## Browser demonstration

All endpoints use GET and return JSON.

| URL | Result |
| --- | --- |
| http://127.0.0.1:5000/ | API name and endpoint list |
| http://127.0.0.1:5000/events | All eight events |
| http://127.0.0.1:5000/events/2 | Event with ID 2 |
| http://127.0.0.1:5000/events/999 | JSON error with HTTP status 404 |
| http://127.0.0.1:5000/events/category/academic | Academic events, regardless of capitalization |
| http://127.0.0.1:5000/events/category/Sports | Empty list for a category with no matches |
| http://127.0.0.1:5000/analytics/categories | Category counts produced by the Map and Reduce helpers |

Example response from `/analytics/categories` (key order may vary):

```json
{"Academic": 3, "Career": 2, "Service": 2, "Technology": 1}
```

The API provides no create, update, or delete routes and no HTML pages.

## Tests and code quality

```bash
python test_hw4.py -v
python -m pylint hw4.py
```

The tests cover the core helpers, category aggregation, API responses, and collaboration analysis. `pylint_report_1.txt` preserves the initial report; `pylint_report_2.txt` contains the report for the completed code. To refresh the second report after changes:

```bash
python -m pylint hw4.py > pylint_report_2.txt 2>&1
```

## Network analysis and reflection

The undirected graph contains five organizers and six collaboration edges. Data Club and Computing Society share the highest degree centrality at 0.75. The interpretation and neural-network concept reflection are in `reflection.md`.

## Submission

Include `hw4.py`, `test_hw4.py`, both Pylint reports, `reflection.md`, and `README.md` in the GitHub repository. Submit the repository URL on Canvas. Do not commit the local `.venv` or `__pycache__` directories.
