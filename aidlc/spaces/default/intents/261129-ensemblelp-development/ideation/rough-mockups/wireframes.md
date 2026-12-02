# Rough wireframes

## Studio desktop

```text
┌ EnsembleLP / Forecast the time. Inspect the liquidity. ┐
│ SYNTHETIC / LOCAL ONLY                                  │
├ Forecast → Aggregate → Apply → Observe → Account ────────┤
│ Alice vector / weights       │ Bob vector / weights      │
│ [five labelled fields]       │ [five labelled fields]    │
│ [Compute synthetic target]   │ exact sum / dirty state   │
├ Target occupancy mass        │ Execution boundary         │
│ 30% → 35% centre             │ Allocation: NOT_ATTEMPTED  │
│ initial/current bars + table │ Tx: null / Obs: NOT_STARTED│
├ Observation / calibration / economics / evidence lenses ─┤
```

## Phone

```text
EnsembleLP
SYNTHETIC / LOCAL ONLY
[Studio] [Observation] [Calibration] [Economics] [Evidence]
Alice card (stacked five fields)
Bob card (stacked five fields)
[Compute synthetic target]
Target 35% + exact table (labelled horizontal scroll)
Execution unavailable rows
Evidence digest/download
```

The actual UI must preserve the same semantics as these wireframes; visual polish cannot remove the unavailable states or exact vector values.
