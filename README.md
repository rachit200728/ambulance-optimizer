# Ambulance Dispatch Optimizer

Where should ambulances wait, and which one should go when a call comes in?
This project models a city as a weighted graph and simulates emergency
calls to compare placement and dispatch strategies.

![demo](docs/demo.gif)

## The problem

A city has K ambulances and many possible waiting spots. Calls arrive at
random times and places. Every minute of delay matters, so the questions are:

1. **Placement:** which K locations minimize expected response time?
2. **Dispatch:** when a call arrives, which free ambulance should go?

## Approach

- **City:** an 8x8 grid graph. Nodes have a demand weight (how often calls
  happen there), edges have travel times. Shortest paths via Dijkstra.
- **Calls:** a Poisson process (exponential gaps between calls), with call
  locations drawn in proportion to node demand.
- **Placement strategies:** random (baseline), greedy, and greedy followed by
  swap search, all minimizing demand-weighted average travel time (the
  p-median problem).
- **Simulation:** each ambulance is busy for travel + scene + hospital time.
  Calls wait in a queue if everyone is busy. Results are averaged over
  30 runs x 30 simulated days, and strategies are compared on identical calls.
- **Dispatch policies:** nearest free ambulance vs a coverage-aware rule that
  penalizes leaving high-demand areas uncovered.

## Results

Average response time in minutes (8 ambulances, mean over 30 runs, standard
errors are 0.02 to 0.19):

| Calls per hour | Random | Greedy | Optimized |
|---|---|---|---|
| 3 | 5.69 | 4.33 | **4.17** |
| 5 | 6.95 | **5.53** | 5.55 |
| 7 | 9.14 | **7.65** | 7.89 |
| 9 | 13.65 | **11.75** | 12.31 |

## Findings

1. **Placement matters a lot.** Optimized placement cuts average response time
   by 14% to 27% compared with random placement.
2. **The best placement depends on load.** Swap search wins when the system is
   lightly loaded (3/hour), the two tie at 5/hour, and plain greedy wins when
   ambulances are often busy (7 to 9/hour). My hypothesis is that swap search
   optimizes for the case where all ambulances are idle, which is less
   relevant when several are out on calls. I have not tested this yet.
3. **Coverage-aware dispatch helps only slightly.** It improved average
   response time by 0.01 to 0.06 minutes (about 0.5% at best) and left tail
   latency almost unchanged. Statistically visible at 9/hour, practically small.

## Limitations

- Synthetic grid city, not real road data.
- Ambulances return to their base after every call, and hospitals are not
  modelled separately.
- Service times are drawn uniformly between 20 and 40 minutes.
- Only one coverage-aware setting (alpha = 1) was compared in the final study.

## How to run

```bash
git clone https://github.com/rachit200728/ambulance-optimizer.git
cd ambulance-optimizer
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
pytest
python demo_step7b.py        # reproduces the results table
python demo_step6.py         # regenerates docs/demo.gif
```

## Roadmap

- Load real road networks from OpenStreetMap
- Placement that is robust when some ambulances are busy
- Hospitals as destinations, and time-varying demand (rush hour)
- A web dashboard where a dispatcher can drag ambulances and see coverage
```