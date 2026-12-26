# Fuel Burn Calculations

!!! tip
    This page lists a selection of the fuel burn calculations available in the `jetfuelburn` package.  
    For a full list, see the **API Reference**.

## Range Equation

Using the Breguet range equation is perhaps the most well-known approach to computing the range of an aircraft.
Of course, the equation can also be solved for the fuel required to fly a given distance.

While mass-after-cruise and range are straightforward inputs,
the lift-to-drag ratio (L/D) and specific fuel consumption (TSFC) are often more difficult to obtain.

!!! note
    First, we import the `jetfuelburn` package and the `pint` package unit registry. \
    All code editors on this page will remember these imports and later variable definitions.

```pyodide session='fuel' install='jetfuelburn'
import jetfuelburn
from jetfuelburn import ureg
from jetfuelburn.rangeequation import range_equation

range_equation.calculate(
    R=2000*ureg.nmi,
    LD=18,
    m_after_cruise=100*ureg.metric_ton,
    V=800*ureg.kph,
    TSFC=17*(ureg.mg/ureg.N/ureg.s),
)
```

!!! note
    For additional information, compare the function documentation:
    [`jetfuelburn.rangeequation.range_equation.calculate`][]


## Payload/Range Diagrams

Using payload/range diagrams is another common method for calculating fuel burn of aircraft.
This method is particularly popular due to the excellent data availability. After all, the payload/range diagram is a standard feature of aircraft performance manuals.

```pyodide session='fuel'
from jetfuelburn.diagrams import payload_range

payload_range.calculate(
    d=2000*ureg.nmi,
    oew=142.4*ureg.metric_ton,
    mtow=280*ureg.metric_ton,
    range_point_A=500*ureg.nmi,
    payload_point_B=54*ureg.metric_ton,
    range_point_B=5830*ureg.nmi,
    payload_point_C=25*ureg.metric_ton,
    range_point_C=8575*ureg.nmi,
    range_point_D=9620*ureg.nmi,
)
```

!!! note
    For additional information, compare the function documentation:
    [`jetfuelburn.diagrams.payload_range.calculate`][]

## Reduced-Order Models

Both the range equation and payload/range diagrams cannot capture the full complexity of fuel burn calculations.
For example, they do not explicitly consider the impact of climb/descent phases. This is why researchers have developed _reduced order models_.

Researchers fit these models to data from sources such as flight simulations, operational records and payload/range diagrams.
The inputs depend on the model. Some require only a distance and an aircraft type or seat count.

#### Bruder et al. (2026)

The [FlightClim fuel model][jetfuelburn.reducedorder.bruder_etal] selects a regression using
the number of available seats. For a great-circle distance, include the authors' 95 km allowance
for departure and arrival. Skip this addition if the flight distance already includes it.

```pyodide session='fuel'
from jetfuelburn.reducedorder import bruder_etal

great_circle_distance = 1405 * ureg.km
bruder_etal.calculate(
    distance=great_circle_distance + 95 * ureg.km,
    available_seats=180,
)
```

This flight uses about 4,523 kg of fuel according to the published regression.

#### Yanto et al. (2017-2019)

Models keyed by aircraft type provide a `list_aircraft()` method for looking up supported aircraft.

```pyodide session='fuel'
from jetfuelburn.reducedorder import yanto_etal
yanto_etal.list_aircraft()[0:10]
```

Fuel consumption calculations are then performed using the `calculate` function.

```pyodide session='fuel'
yanto_etal.calculate(
    acft='A321',
    R=2200*ureg.km,
    PL=18*ureg.metric_ton
)
```

!!! note
    For additional information, compare the function documentation:
    [`jetfuelburn.reducedorder.yanto_etal`][]

#### Seymour et al. (2020)

!!! warning
    Note that Seymour et al. use "average weights" for every aircraft.
    The only variable input is therefore the great-circle distance between origin and destination.

```pyodide session='fuel'
from jetfuelburn.reducedorder import seymour_etal
seymour_etal.calculate(
    acft='A321',
    R=2200*ureg.km,
)
```

!!! note
    For additional information, compare the function documentation:
    [`jetfuelburn.reducedorder.seymour_etal`][]

#### Lee et al. (2010)

!!! warning
    Note that Lee et al. use weight [N] instead of mass [kg] as input.

```pyodide session='fuel'
from jetfuelburn.reducedorder import lee_etal
lee_etal.calculate(
    acft='B732',
    W_E=265825*ureg.N,
    W_MPLD=156476*ureg.N,
    W_MTO=513422*ureg.N,
    W_MF=142365*ureg.N,
    S=91.09*ureg.m ** 2,
    C_D0=0.0214,
    C_D2=0.0462,
    c=(2.131E-4)/ureg.s,
    h=9144*ureg.m,
    V=807.65*ureg.kph,
    d=2000*ureg.nmi
)
```

!!! note
    For additional information, compare the function documentation:
    [`jetfuelburn.reducedorder.lee_etal`][]

#### AIM2015 (Dray et al. 2019)

!!! warning
    Note that the AIM2015 model uses 'representative' aircraft (in different size classes) instead of specific aircraft types.
    See the function documentation for a list of available size classes.

```pyodide session='fuel'
from jetfuelburn.reducedorder import aim2015
aim2015.calculate(
    acft_size_class=8,
    D_climb=300*ureg.km,
    D_cruise=(15000-300-200)*ureg.km,
    D_descent=200*ureg.km,
    PL=55.5*ureg.metric_ton
)
```

!!! note
    For additional information, compare the function documentation:
    [`jetfuelburn.reducedorder.aim2015`][]


## Helper Functions (Aerodynamics/Atmospheric Physics)

The `jetfuelburn` package also includes helper functions for basic atmospheric physics problems.
Some reduced-order models call these internally - but they can also be used independently.

```pyodide session='fuel'
from jetfuelburn.utility.physics import _calculate_airspeed_from_mach
_calculate_airspeed_from_mach(
    mach_number=0.8,
    altitude=10000*ureg.m
)
```
