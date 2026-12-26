import pytest
from jetfuelburn import ureg
import pint
from jetfuelburn.rangeequation import range_equation
from .helpers import approx_with_units
from jetfuelburn.utility.physics import _calculate_mach_from_airspeed
from jetfuelburn.utility.aerodynamics import poll_schumann_drag_polars

from .fixtures.rangeequation import breguet_range_fuel_calculation_data_1


class TestCalculateFuelConsumptionBreguet:

    def test_valid_input_units(self):
        """
        Test that the function accepts valid units and returns a mass in kg.
        """
        R = 3000 * ureg.kilometer
        LD = 18
        m_after = 60 * ureg.metric_ton
        V = 850 * ureg.kph
        TSFC = 0.6 * (ureg.lb / ureg.lbf / ureg.hour)

        result = range_equation.calculate(R, LD, m_after, V, TSFC)

        assert result.check("[mass]")
        assert result.units == ureg.kg
        assert result.magnitude > 0

    def test_zero_range(self):
        """
        Test that zero range results in zero fuel consumption.
        """
        R = 0 * ureg.meter
        LD = 18
        m_after = 60000 * ureg.kg
        V = 200 * ureg.meter / ureg.second
        TSFC = 15 * (ureg.mg / ureg.N / ureg.second)

        result = range_equation.calculate(R, LD, m_after, V, TSFC)

        assert result.magnitude == 0
        assert result.units == ureg.kg

    @pytest.mark.parametrize(
        "invalid_input",
        [
            {"R": -100 * ureg.km, "msg": "Range must be greater than zero"},
            {"LD": 0.5, "msg": "Lift-to-Drag ratio must be greater than 1"},
            {
                "m_after_cruise": -50 * ureg.kg,
                "msg": "Mass after cruise must be greater than zero",
            },
            {"V": 0 * ureg.kph, "msg": "Cruise speed must be greater than zero"},
            {
                "TSFC": -5 * (ureg.mg / ureg.N / ureg.s),
                "msg": "Thrust Specific Fuel Consumption must be greater than zero",
            },
        ],
    )
    def test_raises_value_error_on_invalid_magnitudes(self, invalid_input):
        """
        Test that specific value errors are raised for physically impossible inputs.
        """
        # Default valid values
        params = {
            "R": 2000 * ureg.nmi,
            "LD": 18,
            "m_after_cruise": 100 * ureg.metric_ton,
            "V": 800 * ureg.kph,
            "TSFC": 17 * (ureg.mg / ureg.N / ureg.s),
        }

        expected_msg = invalid_input.pop("msg")
        params.update(invalid_input)

        with pytest.raises(ValueError, match=expected_msg):
            range_equation.calculate(**params)

    def test_raises_dimensionality_error(self):
        """
        Test that passing incorrect units (e.g., time instead of length) raises an error
        via the @ureg.check decorator.
        """
        with pytest.raises((ValueError, pint.errors.DimensionalityError)):
            range_equation.calculate(
                R=500 * ureg.second,  # Invalid: Time instead of Length
                LD=18,
                m_after_cruise=50000 * ureg.kg,
                V=200 * ureg.mps,
                TSFC=0.0001 * (ureg.sec / ureg.meter),
            )

    def test_calculate_from_fixture(self, breguet_range_fuel_calculation_data_1):
        """
        Test using a data fixture.
        """
        input_data, expected_data = breguet_range_fuel_calculation_data_1

        # Call the function using the keys from your fixture input_data
        calculated_data = range_equation.calculate(
            R=input_data["R"],
            LD=input_data["LD"],
            m_after_cruise=input_data["m_after_cruise"],
            V=input_data["v_cruise"],  # Map fixture key 'v_cruise' to function arg 'V'
            TSFC=input_data["TSFC"],  # Map fixture key 'TSFC' to function arg 'TSFC'
        )

        assert approx_with_units(
            value_check=calculated_data, value_expected=expected_data, rel=1e-2
        )


class TestCalculateFuelConsumptionBreguetImproved:

    def test_valid_input_units(self):
        """
        Test that the improved function runs with standard inputs and extra improved parameters.
        """
        R = 2500 * ureg.nmi
        LD = 16
        m_after = 80000 * ureg.kg
        V = 450 * ureg.knot
        V_hw = 20 * ureg.knot
        TSFC = 0.55 * (ureg.lb / ureg.lbf / ureg.hour)

        result = range_equation.calculate_improved(R, LD, m_after, V, V_hw, TSFC)

        assert result.check("[mass]")
        assert result.units == ureg.kg
        assert result.magnitude > 0

    def test_zero_range(self):
        """Test zero range returns zero mass."""
        result = range_equation.calculate_improved(
            R=0 * ureg.km,
            LD=18,
            m_after_cruise=50000 * ureg.kg,
            V=800 * ureg.kph,
            V_headwind=0 * ureg.kph,
            TSFC=17 * (ureg.mg / ureg.N / ureg.s),
        )
        assert result.magnitude == 0

    @pytest.mark.parametrize(
        "invalid_input",
        [
            {"R": -100 * ureg.km, "msg": "Range must be greater than zero"},
            {"LD": 1, "msg": "Lift-to-Drag ratio must be greater than 1"},
            {
                "m_after_cruise": -50 * ureg.kg,
                "msg": "Mass after cruise must be greater than zero",
            },
            {"V": 0 * ureg.kph, "msg": "Cruise speed must be greater than zero"},
            {
                "V_headwind": 800 * ureg.kph,
                "msg": "Headwind must be less than the cruise speed",
            },
            {
                "TSFC": -5 * (ureg.mg / ureg.N / ureg.s),
                "msg": "Thrust Specific Fuel Consumption must be greater than zero",
            },
            {
                "lost_fuel_fraction": 1.5,
                "msg": "Lost fuel fraction must be between 0 and 1",
            },
            {
                "recovered_fuel_fraction": -0.1,
                "msg": "Recovered fuel fraction must be between 0 and 1",
            },
        ],
    )
    def test_raises_value_error_on_invalid_magnitudes(self, invalid_input):
        params = {
            "R": 2000 * ureg.nmi,
            "LD": 18,
            "m_after_cruise": 100 * ureg.metric_ton,
            "V": 800 * ureg.kph,
            "V_headwind": 50 * ureg.kph,
            "TSFC": 17 * (ureg.mg / ureg.N / ureg.s),
        }
        expected_msg = invalid_input.pop("msg")
        params.update(invalid_input)
        with pytest.raises(ValueError, match=expected_msg):
            range_equation.calculate_improved(**params)

    def test_equivalence_to_standard_breguet(self):
        """
        Verify that the improved function returns the same result as the standard function
        when there is no wind, no lost fuel, and no recovered fuel.
        """
        # Shared Parameters
        R = 3000 * ureg.km
        LD = 19.5
        m_after = 120 * ureg.metric_ton
        V = 230 * ureg.meter / ureg.second
        TSFC = 16 * (ureg.mg / ureg.N / ureg.second)

        # 1. Standard Calculation
        val_standard = range_equation.calculate(
            R=R, LD=LD, m_after_cruise=m_after, V=V, TSFC=TSFC
        )

        # 2. Improved Calculation (with effects nullified)
        val_improved = range_equation.calculate_improved(
            R=R,
            LD=LD,
            m_after_cruise=m_after,
            V=V,
            V_headwind=0 * ureg.mps,  # No Wind
            TSFC=TSFC,
            lost_fuel_fraction=0.0,  # No lost fuel
            recovered_fuel_fraction=0.0,  # No recovered fuel
        )

        # 3. Assert Approximately Equal using helper
        assert approx_with_units(val_improved, val_standard)

    @pytest.mark.parametrize(
        "distance_km, headwind_kph, expected_kg",
        [
            (100, 0, 1870.2515),
            (1000, -50, 5559.5245),
            (1000, 0, 5822.5319),
            (1000, 50, 6121.4111),
        ],
    )
    def test_wind_and_fuel_corrections(self, distance_km, headwind_kph, expected_kg):
        # Eq. (19), with flight time R/(V - V_headwind) and net losses of
        # 1.42% of takeoff mass. The prescribed landing mass is 100 tonnes.
        result = range_equation.calculate_improved(
            R=distance_km * ureg.km,
            LD=18,
            m_after_cruise=100 * ureg.metric_ton,
            V=800 * ureg.kph,
            V_headwind=headwind_kph * ureg.kph,
            TSFC=17 * ureg("mg/(N*s)"),
        )
        assert approx_with_units(result, expected_kg * ureg.kg)

    @pytest.mark.parametrize("lost, recovered", [(1, 0), (0, 1)])
    def test_impossible_fuel_fraction(self, lost, recovered):
        with pytest.raises(ValueError, match="landing mass"):
            range_equation.calculate_improved(
                1000 * ureg.km,
                18,
                100 * ureg.metric_ton,
                800 * ureg.kph,
                0 * ureg.kph,
                17 * ureg("mg/(N*s)"),
                lost,
                recovered,
            )

    def test_raises_dimensionality_error(self):
        """
        Test that the improved function also checks dimensions via @ureg.check.
        """
        with pytest.raises((ValueError, pint.errors.DimensionalityError)):
            range_equation.calculate_improved(
                R=2000 * ureg.nmi,
                LD=18,
                m_after_cruise=100 * ureg.kg,
                V=800 * ureg.kph,
                V_headwind=50 * ureg.gram,  # Invalid: Mass instead of Speed
                TSFC=17 * (ureg.mg / ureg.N / ureg.s),
            )


class TestCalculateFuelConsumptionStepclimbArctan:

    def test_valid_input_units(self):
        """Test valid calculation for the arctan method."""
        result = range_equation.calculate_stepclimb_arctan(
            R=2000 * ureg.nmi,
            h=35000 * ureg.feet,
            K=0.045,
            C_D0=0.02,
            m_after_cruise=100 * ureg.metric_ton,
            S=122.6 * ureg.meter**2,
            V=800 * ureg.kph,
            TSFC=17 * (ureg.mg / ureg.N / ureg.s),
        )
        assert result.check("[mass]")
        assert result.units == ureg.kg
        assert result.magnitude > 0

    def test_zero_range(self):
        """Test zero range returns zero mass."""
        result = range_equation.calculate_stepclimb_arctan(
            R=0 * ureg.nmi,
            h=35000 * ureg.feet,
            K=0.045,
            C_D0=0.02,
            m_after_cruise=100 * ureg.metric_ton,
            S=122.6 * ureg.meter**2,
            V=800 * ureg.kph,
            TSFC=17 * (ureg.mg / ureg.N / ureg.s),
        )
        assert result.magnitude == 0

    @pytest.mark.parametrize(
        "invalid_input",
        [
            {"R": -100 * ureg.km, "msg": "Range must be greater than zero"},
            {"h": -100 * ureg.ft, "msg": "Altitude must be greater than zero"},
            {
                "m_after_cruise": -50 * ureg.kg,
                "msg": "Mass after cruise must be greater than zero",
            },
            {
                "S": 0 * ureg.m**2,
                "msg": "Wing reference area must be greater than zero",
            },
            {"S": 1.0 * ureg.m**2, "msg": "no positive fuel mass exists"},
            {"R": 20000 * ureg.nmi, "msg": "no positive fuel mass exists"},
            {"K": 0, "msg": "Lift-dependent drag factor must be greater than zero"},
            {
                "C_D0": -0.01,
                "msg": "Zero-lift drag coefficient must be greater than zero",
            },
            {"V": 0 * ureg.kph, "msg": "Cruise speed must be greater than zero"},
            {
                "TSFC": -5 * (ureg.mg / ureg.N / ureg.s),
                "msg": "Thrust Specific Fuel Consumption must be greater than zero",
            },
        ],
    )
    def test_raises_value_error_on_invalid_magnitudes(self, invalid_input):
        params = {
            "R": 2000 * ureg.nmi,
            "h": 35000 * ureg.feet,
            "K": 0.045,
            "C_D0": 0.02,
            "m_after_cruise": 100 * ureg.metric_ton,
            "S": 122.6 * ureg.meter**2,
            "V": 800 * ureg.kph,
            "TSFC": 17 * (ureg.mg / ureg.N / ureg.s),
        }

        expected_msg = invalid_input.pop("msg")
        params.update(invalid_input)

        with pytest.raises(ValueError, match=expected_msg):
            range_equation.calculate_stepclimb_arctan(**params)


class TestCalculateFuelConsumptionStepclimbIntegration:

    @pytest.mark.parametrize(
        "override",
        [
            {"R": -1 * ureg.km},
            {"TSFC": -1 * ureg("mg/(N*s)")},
            {"TSFC": lambda M, h: 0 * ureg("mg/(N*s)")},
            {"LD": 0},
            {"LD": lambda L, M, h: 18 if L < 981000 * ureg.N else -1},
        ],
    )
    def test_invalid_integration_inputs(self, override):
        params = dict(
            m_after_cruise=100 * ureg.metric_ton,
            R=2000 * ureg.nmi,
            h=35000 * ureg.feet,
            M=0.78,
            TSFC=17 * ureg("mg/(N*s)"),
            LD=18,
        )
        with pytest.raises(ValueError):
            range_equation.calculate_stepclimb_integration(**(params | override))

    def test_valid_input_scalar(self):
        """Test integration method with scalar TSFC and LD inputs."""
        result = range_equation.calculate_stepclimb_integration(
            m_after_cruise=100 * ureg.metric_ton,
            R=2000 * ureg.nmi,
            h=35000 * ureg.feet,
            M=0.78,
            TSFC=17 * (ureg.mg / ureg.N / ureg.s),
            LD=18,
        )
        assert result.check("[mass]")
        assert result.units == ureg.kg
        assert result.magnitude > 0

    def test_valid_input_callable(self):
        """Test integration method with Callable TSFC and LD inputs."""

        # Define callables that accept specific arguments as required by _validate_physics_function_parameters
        def mock_tsfc(M, h):
            return 17 * (ureg.mg / ureg.N / ureg.s)

        def mock_ld(L, M, h):
            return 18

        result = range_equation.calculate_stepclimb_integration(
            m_after_cruise=100 * ureg.metric_ton,
            R=2000 * ureg.nmi,
            h=35000 * ureg.feet,
            M=0.78,
            TSFC=mock_tsfc,
            LD=mock_ld,
        )
        assert result.check("[mass]")
        assert result.units == ureg.kg
        assert result.magnitude > 0

    def test_callable_without_the_named_parameters_is_rejected(self):
        """A TSFC or LD function must accept the names it is called with."""
        params = dict(
            m_after_cruise=100 * ureg.metric_ton,
            R=2000 * ureg.nmi,
            h=35000 * ureg.feet,
            M=0.78,
        )
        with pytest.raises(ValueError, match="missing parameters"):
            range_equation.calculate_stepclimb_integration(
                TSFC=lambda x, y: 17 * (ureg.mg / ureg.N / ureg.s), LD=18, **params
            )
        with pytest.raises(ValueError, match="missing parameters"):
            range_equation.calculate_stepclimb_integration(
                TSFC=17 * (ureg.mg / ureg.N / ureg.s), LD=lambda L: 18, **params
            )

    def test_callable_with_kwargs_is_accepted(self):
        """A function taking **kwargs accepts any parameter name."""
        result = range_equation.calculate_stepclimb_integration(
            m_after_cruise=100 * ureg.metric_ton,
            R=2000 * ureg.nmi,
            h=35000 * ureg.feet,
            M=0.78,
            TSFC=lambda **kwargs: 17 * (ureg.mg / ureg.N / ureg.s),
            LD=lambda **kwargs: 18,
        )
        assert result.magnitude > 0

    @pytest.mark.parametrize(
        "invalid_input",
        [
            {
                "integration_mass_step": 0.5 * ureg.kg,
                "msg": "integration_mass_step must be at least 1 kg",
            },
            {
                "m_after_cruise": 0 * ureg.kg,
                "msg": "m_after_cruise must be greater than zero",
            },
            {"M": 0, "msg": "Mach number must be greater than zero"},
            {"h": -100 * ureg.ft, "msg": "Altitude must be non-negative"},
        ],
    )
    def test_raises_value_error_on_invalid_magnitudes(self, invalid_input):
        params = {
            "m_after_cruise": 100 * ureg.metric_ton,
            "R": 2000 * ureg.nmi,
            "h": 35000 * ureg.feet,
            "M": 0.78,
            "TSFC": 17 * (ureg.mg / ureg.N / ureg.s),
            "LD": 18,
            "integration_mass_step": 100 * ureg.kg,
        }

        expected_msg = invalid_input.pop("msg")
        params.update(invalid_input)

        with pytest.raises(ValueError, match=expected_msg):
            range_equation.calculate_stepclimb_integration(**params)

    def test_zero_range(self):
        """Test zero range integration returns zero fuel mass."""
        result = range_equation.calculate_stepclimb_integration(
            m_after_cruise=100 * ureg.metric_ton,
            R=0 * ureg.nmi,
            h=35000 * ureg.feet,
            M=0.78,
            TSFC=17 * (ureg.mg / ureg.N / ureg.s),
            LD=18,
        )
        assert result.magnitude == 0

    def test_raises_dimensionality_error(self):
        """Test dimensionality checks on arguments."""
        with pytest.raises((ValueError, pint.errors.DimensionalityError)):
            range_equation.calculate_stepclimb_integration(
                m_after_cruise=100 * ureg.meter,  # Invalid: Length instead of Mass
                R=2000 * ureg.nmi,
                h=35000 * ureg.feet,
                M=0.78,
                TSFC=17 * (ureg.mg / ureg.N / ureg.s),
                LD=18,
            )

    def test_integration_convergence(self):
        """Test that the integration method converges to a reasonable value as integration_mass_step decreases."""
        base_result = range_equation.calculate_stepclimb_integration(
            m_after_cruise=100 * ureg.metric_ton,
            R=2000 * ureg.nmi,
            h=35000 * ureg.feet,
            M=0.78,
            TSFC=17 * (ureg.mg / ureg.N / ureg.s),
            LD=18,
            integration_mass_step=100 * ureg.kg,
        )

        finer_result = range_equation.calculate_stepclimb_integration(
            m_after_cruise=100 * ureg.metric_ton,
            R=2000 * ureg.nmi,
            h=35000 * ureg.feet,
            M=0.78,
            TSFC=17 * (ureg.mg / ureg.N / ureg.s),
            LD=18,
            integration_mass_step=10 * ureg.kg,
        )

        assert approx_with_units(finer_result, base_result, rel=0.01)

    def test_equivalence_to_arctan_method(self):
        """Test that the integration method gives a similar result to the arctan method for the same inputs."""
        range = 2000 * ureg.nmi
        airspeed = 600 * ureg.kph
        altitude = 35000 * ureg.ft
        mach = _calculate_mach_from_airspeed(airspeed, altitude)
        m_after_cruise = 100 * ureg.metric_ton
        TSFC = 17 * (ureg.mg / ureg.N / ureg.s)

        arctan_result = range_equation.calculate_stepclimb_arctan(
            R=range,
            h=altitude,
            K=poll_schumann_drag_polars.get_basic_drag_parameters("A320").get("K"),
            C_D0=poll_schumann_drag_polars.get_basic_drag_parameters("A320").get("CD0"),
            m_after_cruise=m_after_cruise,
            S=poll_schumann_drag_polars.get_basic_drag_parameters("A320").get("S"),
            V=airspeed,
            TSFC=TSFC,
        )

        integration_result = range_equation.calculate_stepclimb_integration(
            m_after_cruise=m_after_cruise,
            R=range,
            h=altitude,
            M=mach,
            TSFC=TSFC,
            LD=poll_schumann_drag_polars.calculate_lift_to_drag_binder_function(
                acft="A320"
            ),
            integration_mass_step=100 * ureg.kg,
        )

        assert approx_with_units(integration_result, arctan_result, rel=0.05)
