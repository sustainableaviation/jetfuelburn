---
hide:
  - toc
---

# Model Comparison

## Aircraft Type Coverage by Model

The table compares five aircraft types across `jetfuelburn` models and two external models.
For rows marked **—**, check the [required inputs](#models-without-an-aircraft-lookup) to see whether the model applies to your flight.

| Model                                                                                             | A220-300 | A320neo | A330-300   | A340-300 | B777-300ER | Comment                                    |
|---------------------------------------------------------------------------------------------------|:--------:|:-------:|:----------:|:--------:|:----------:|--------------------------------------------|
| **[US DOT Statistics (2024)][jetfuelburn.statistics.usdot]**                                     | ✓        | ✓       | ✓          | ✗        | ✓*         | includes the 777-300                       |
| **[AIM2015][jetfuelburn.reducedorder.aim2015]**                                                  | ✗        | ✗       | ✓          | ✗        | ✓          |                                            |
| **[EEA Emission Inventory 2009][jetfuelburn.reducedorder.eea_emission_inventory_2009]**          | ✗        | ✗       | ✓*         | ✗ (A342) | ✓*         | A330 and B777 families                     |
| **[Lee et al][jetfuelburn.reducedorder.lee_etal]**                                               | ✗        | ✗       | ✗ (A332)   | ✗        | ✗ (B772)   |                                            |
| **[myclimate][jetfuelburn.reducedorder.myclimate]**                                              | ✗        | ✗       | ✓*         | ✗        | ✓*         | A330 and B777 families                     |
| **[Seymour et al][jetfuelburn.reducedorder.seymour_etal]**                                       | ✓        | ✓       | ✓          | ✓        | ✓          |                                            |
| **[Yanto et al][jetfuelburn.reducedorder.yanto_etal]**                                           | ✗        | ✗       | ✓          | ✓        | ✗ (B773)   |                                            |
| **[Gössling et al][jetfuelburn.reducedorder.gossling_etal]**                                     | ✗        | ✗       | ✗          | ✗        | ✗          | business/private jets only                 |
| **[Turgut et al][jetfuelburn.reducedorder.turgut_etal]**                                         | ✗        | ✗       | ✗          | ✗        | ✗          | cruise fuel-flow rate, narrow-body only    |
| **[Bruder et al. (2026)][jetfuelburn.reducedorder.bruder_etal]**                                 | —        | —       | —          | —        | —          | 101–600 seats                              |
| **[Montlaur et al. (2025)][jetfuelburn.reducedorder.montlaur_etal]**                             | —        | —       | —          | —        | —          | 50–365 seats                               |
| **[Sacchi et al. (2023)][jetfuelburn.reducedorder.sacchi_etal]**                                 | —        | —       | —          | —        | —          | passenger capacity and occupancy           |
| **[Breguet Range Equation][jetfuelburn.rangeequation.range_equation.calculate]**                 | —        | —       | —          | —        | —          | cruise performance data                    |
| **[Payload/Range Diagram][jetfuelburn.diagrams.payload_range]**                                   | —        | —       | —          | —        | —          | aircraft weights and diagram points        |
| **[Google's Travel Impact Model](https://github.com/google/travel-impact-model)**                 | ✓        | ✓       | ✓          | ✓        | ✓          | external model                             |
| **[Poll-Schumann (pycontrails)](https://py.contrails.org/notebooks/AircraftPerformance.html)**   | ✓        | ✓       | ✓          | ✓        | ✓          | external model                             |

!!! note "Model Coverage"
    - ✓ indicates coverage for the listed aircraft type.
    - ✓* indicates a group of variants that includes the listed aircraft type.
    - ✗ indicates that the model lacks the listed variant. Codes in parentheses identify a related variant the model supports.
    - — indicates that the model uses inputs such as seat count or aircraft performance data without an aircraft type lookup.
    - Use [`models_for_aircraft()`][jetfuelburn.reducedorder.models_for_aircraft] to find reduced-order models by exact aircraft code, or `list_aircraft()` to see a model's available codes.

## Models without an aircraft lookup

For Bruder et al. and Montlaur et al., the valid range of flight distances depends on the number of available seats.

| Model | Required inputs | Result |
|-------|-----------------|--------|
| [Breguet Range Equation][jetfuelburn.rangeequation.range_equation.calculate] | Cruise distance, lift-to-drag ratio, mass after cruise, airspeed and thrust-specific fuel consumption | Cruise fuel |
| [Payload/Range Diagram][jetfuelburn.diagrams.payload_range] | Flight distance, operating empty weight, maximum takeoff weight and points from the diagram | Fuel and payload mass |
| [Sacchi et al. (2023)][jetfuelburn.reducedorder.sacchi_etal] | Flight distance, passenger capacity, passengers on board and year (2018 or later) | Fuel per flight including reserve |
| [Montlaur et al. (2025)][jetfuelburn.reducedorder.montlaur_etal] | Flight distance and seating capacity (50–365) | Fuel per available seat-kilometre |
| [Bruder et al. (2026)][jetfuelburn.reducedorder.bruder_etal] | Flight distance and seating capacity (101–600) | Fuel per flight |

