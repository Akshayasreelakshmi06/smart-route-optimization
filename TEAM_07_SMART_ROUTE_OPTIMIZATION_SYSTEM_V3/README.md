# TEAM 07 Smart Route Optimization System - Version 3

Version 3 keeps the working A* route finder and adds **simulated traffic-aware routing**.

## Main features
- A* search using `heapq`
- NetworkX graph representation
- Road distance in kilometres
- Traffic state on each road: Low / Medium / High
- Traffic-aware edge cost
- Best route, total distance and nodes explored
- Route map and traffic information
- Tkinter GUI

## Run
```text
py -3.14 -m pip install -r requirements.txt
py -3.14 main.py
```

## Important project note
Traffic values in V3 are **simulated/static demonstration data**, not live traffic from Google Maps or GPS. This is intentional so the project does not claim an API integration that has not been implemented.
