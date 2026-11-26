import pytest

from temperature import Temperature


# 1. Initialization

def test_value_and_unit_are_stored():
    t = Temperature(25, "C")
    assert t.value == 25.0
    assert t.unit == "C"


def test_unit_is_required():
    with pytest.raises(TypeError):
        Temperature(25)


@pytest.mark.parametrize("unit", ["C", "F", "K", "c", "f", "k"])
def test_units_are_case_insensitive(unit):
    t = Temperature(25, unit)
    assert t.unit == unit.upper()


def test_value_is_read_only():
    t = Temperature(25, "C")
    with pytest.raises(AttributeError):
        t.value = 30


def test_unit_is_read_only():
    t = Temperature(25, "C")
    with pytest.raises(AttributeError):
        t.unit = "F"


# 2. Validation

@pytest.mark.parametrize("unit", ["X", "", "Celsius", "CF", " C", None, 5])
def test_invalid_unit_raises_value_error(unit):
    with pytest.raises(ValueError):
        Temperature(10, unit)


@pytest.mark.parametrize("value, unit", [
    (-273.16, "C"),
    (-459.68, "F"),
    (-0.01, "K"),
    (-1, "K"),
    (-500, "C"),
])
def test_below_absolute_zero_raises_value_error(value, unit):
    with pytest.raises(ValueError):
        Temperature(value, unit)


@pytest.mark.parametrize("value, unit", [
    (-273.15, "C"),
    (-459.67, "F"),
    (0, "K"),
])
def test_absolute_zero_is_allowed(value, unit):
    assert Temperature(value, unit).to_kelvin() == pytest.approx(0, abs=1e-9)


def test_invalid_target_unit_raises_value_error():
    with pytest.raises(ValueError):
        Temperature(10, "C").convert_to("X")


# 3. Conversions

# Reference points: name, Celsius, Fahrenheit, Kelvin
REFERENCE_POINTS = [
    ("absolute zero", -273.15, -459.67, 0.0),
    ("C-F crossover", -40.0, -40.0, 233.15),
    ("freezing water", 0.0, 32.0, 273.15),
    ("body temperature", 37.0, 98.6, 310.15),
    ("boiling water", 100.0, 212.0, 373.15),
]


@pytest.mark.parametrize("name, c, f, k", REFERENCE_POINTS)
def test_conversions(name, c, f, k):
    celsius = Temperature(c, "C")
    fahrenheit = Temperature(f, "F")
    kelvin = Temperature(k, "K")

    assert celsius.to_celsius() == pytest.approx(c, abs=1e-9)
    assert celsius.to_fahrenheit() == pytest.approx(f, abs=1e-9)
    assert celsius.to_kelvin() == pytest.approx(k, abs=1e-9)

    assert fahrenheit.to_celsius() == pytest.approx(c, abs=1e-9)
    assert fahrenheit.to_fahrenheit() == pytest.approx(f, abs=1e-9)
    assert fahrenheit.to_kelvin() == pytest.approx(k, abs=1e-9)

    assert kelvin.to_celsius() == pytest.approx(c, abs=1e-9)
    assert kelvin.to_fahrenheit() == pytest.approx(f, abs=1e-9)
    assert kelvin.to_kelvin() == pytest.approx(k, abs=1e-9)


@pytest.mark.parametrize("name, c, f, k", REFERENCE_POINTS)
def test_convert_to(name, c, f, k):
    original = Temperature(c, "C")

    converted_f = original.convert_to("F")
    converted_k = original.convert_to("k")

    assert isinstance(converted_f, Temperature)
    assert converted_f.value == pytest.approx(f, abs=1e-9)
    assert converted_f.unit == "F"

    assert converted_k.value == pytest.approx(k, abs=1e-9)
    assert converted_k.unit == "K"

    # The original temperature should remain unchanged
    assert original.value == c
    assert original.unit == "C"


# 4. Round-trip conversions

@pytest.mark.parametrize("value", [-273.15, -40, 0, 25, 37, 100, 1234.5678])
def test_round_trip_conversion(value):
    original = Temperature(value, "C")
    result = original.convert_to("F").convert_to("K").convert_to("C")

    assert result.unit == "C"
    assert result.value == pytest.approx(value, abs=1e-9)
    assert result == original


# 5. Cross-unit comparisons

def test_equality_across_units():
    assert Temperature(0, "C") == Temperature(32, "F")
    assert Temperature(0, "C") == Temperature(273.15, "K")
    assert Temperature(-40, "C") == Temperature(-40, "F")


def test_inequality_across_units():
    assert Temperature(0, "C") != Temperature(33, "F")
    assert Temperature(0, "C") != Temperature(1, "K")


def test_equality_uses_tolerance():
    assert Temperature(25, "C") == Temperature(25 + 1e-10, "C")
    assert Temperature(25, "C") != Temperature(25 + 1e-6, "C")


def test_ordering_across_units():
    assert Temperature(0, "C") < Temperature(33, "F")
    assert Temperature(0, "C") <= Temperature(32, "F")
    assert Temperature(100, "C") > Temperature(211, "F")
    assert Temperature(100, "C") >= Temperature(212, "F")


def test_comparison_with_other_types():
    t = Temperature(0, "C")

    assert t.__eq__(5) is NotImplemented
    assert t.__ne__(5) is NotImplemented
    assert t.__lt__(5) is NotImplemented
    assert t.__le__(5) is NotImplemented
    assert t.__gt__(5) is NotImplemented
    assert t.__ge__(5) is NotImplemented

    assert (t == 5) is False
    assert (t != 5) is True

    with pytest.raises(TypeError):
        t < 5


# 6. Formatting

@pytest.mark.parametrize("value, unit, expected", [
    (25, "C", "25.00 °C"),
    (98.6, "F", "98.60 °F"),
    (273.15, "K", "273.15 K"),
    (-40, "c", "-40.00 °C"),
    (36.666, "C", "36.67 °C"),
])
def test_str(value, unit, expected):
    assert str(Temperature(value, unit)) == expected


@pytest.mark.parametrize("value, unit, expected", [
    (25, "C", "Temperature(25.0, 'C')"),
    (98.6, "f", "Temperature(98.6, 'F')"),
    (273.15, "K", "Temperature(273.15, 'K')"),
])
def test_repr(value, unit, expected):
    assert repr(Temperature(value, unit)) == expected
