import pytest

from onebigmap.contract.enums import Unit
from onebigmap.contract.formats import _DECIMALS, format_number


@pytest.mark.parametrize(
    ("value", "unit", "text"),
    [
        # The spec's three rounding examples. Python's format() gets each one wrong.
        (0.15, Unit.METERS, "0.2"),
        (2.25, Unit.PERCENT, "2.3"),
        (1494.5, Unit.USD_PER_ACRE, "1495"),
        # A value that rounds to zero prints no minus sign.
        (-0.04, Unit.METERS, "0.0"),
        (-0.0004, Unit.FRACTION, "0.000"),
        # Half away from zero holds below zero too.
        (-2.25, Unit.PERCENT, "-2.3"),
        # One case per unit, with no thousands separators.
        (0.0305, Unit.FRACTION, "0.031"),
        (12.04, Unit.PERCENT, "12.0"),
        (1234.56, Unit.METERS, "1234.6"),
        (640.48, Unit.ACRES, "640.5"),
        (1234567.0, Unit.USD_PER_ACRE, "1234567"),
        (2500, Unit.USD_PER_ACRE, "2500"),
        (0, Unit.FRACTION, "0.000"),
    ],
)
def test_formats(value, unit, text):
    assert format_number(value, unit) == text


def test_takes_the_units_plain_string():
    assert format_number(0.15, "m") == "0.2"


@pytest.mark.parametrize("value", [True, False, "2.3", None])
def test_rejects_a_non_number(value):
    with pytest.raises(TypeError):
        format_number(value, Unit.METERS)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_rejects_a_non_finite_number(value):
    with pytest.raises(ValueError):
        format_number(value, Unit.METERS)


@pytest.mark.parametrize("unit", ["kV", "kv", "usd", "count", "metres", "", "categorical"])
def test_rejects_an_unknown_unit(unit):
    with pytest.raises(ValueError):
        format_number(1.0, unit)


def test_every_unit_has_a_number_format():
    assert set(Unit) <= _DECIMALS.keys()


def test_only_units_have_number_formats():
    assert _DECIMALS.keys() == set(Unit)


@pytest.mark.parametrize(
    ("value", "unit", "text"),
    [
        (0.15, Unit.ACRES, "0.2"),  # binary storage: format() gives 0.1
        (2.25, Unit.ACRES, "2.3"),  # banker's rounding: format() gives 2.2
        (-2.25, Unit.ACRES, "-2.3"),  # half away from zero, not toward +inf
        (-0.04, Unit.ACRES, "0.0"),  # negative zero
        (2.5, Unit.USD_PER_ACRE, "3"),  # round(2.5) gives 2
    ],
)
def test_rounding_edge_cases(value, unit, text):
    assert format_number(value, unit) == text


def test_a_bool_is_not_a_number_even_though_it_is_an_int():
    with pytest.raises(TypeError):
        format_number(True, Unit.ACRES)


def test_numpy_float64_formats():
    np = pytest.importorskip("numpy")
    assert format_number(np.float64(1.25), Unit.ACRES) == "1.3"
