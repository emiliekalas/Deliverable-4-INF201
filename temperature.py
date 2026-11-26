class Temperature:

    _TOLERANCE = 1e-9
    _VALID_UNITS = {"C", "F", "K"}


    @classmethod
    def _validate_unit(cls, unit: str) -> str:
        if not isinstance(unit, str) or unit.upper() not in cls._VALID_UNITS:
            raise ValueError(f"Invalid unit '{unit}'. Valid units are: C, F, K.")
        return unit.upper()


    def __init__(self, value: float, unit: str):
        unit = self._validate_unit(unit)
        self._value = float(value)
        self._unit = unit
        if self.to_kelvin() < -self._TOLERANCE:
            raise ValueError("Temperature cannot be below absolute zero (0 K).")


    @property
    def value(self) -> float:
        return self._value


    @property
    def unit(self) -> str:
        return self._unit


    def to_celsius(self) -> float:
        if self._unit == "C":
            return self._value
        elif self._unit == "F":
            return (self._value - 32) * 5 / 9
        else: # self._unit == "K":
            return self._value - 273.15


    def to_fahrenheit(self) -> float:  
        if self._unit == "C":
            return (self._value * 9 / 5) + 32
        elif self._unit == "F":
            return self._value
        else: # self._unit == "K":
            return (self._value - 273.15) * 9 / 5 + 32


    def to_kelvin(self) -> float:
        if self._unit == "C":
            return self._value + 273.15
        elif self._unit == "F":
            return (self._value - 32) * 5 / 9 + 273.15
        else: # self._unit == "K"
            return self._value

        
    def convert_to(self, target_unit: str) -> "Temperature":
        target = self._validate_unit(target_unit)
        if target == "C":
            return Temperature(self.to_celsius(), "C")
        if target == "F":
            return Temperature(self.to_fahrenheit(), "F")
        return Temperature(self.to_kelvin(), "K")


    def __repr__(self) -> str:
        return f"Temperature({self._value!r}, {self._unit!r})"


    def __str__(self) -> str:
        return f"{self._value:.2f} °{self._unit}" if self._unit != "K" else f"{self._value:.2f} K"


    def __eq__(self, other):
        if not isinstance(other, Temperature):
            return NotImplemented
        return abs(self.to_kelvin() - other.to_kelvin()) <= self._TOLERANCE


    def __ne__(self, other):
        if not isinstance(other, Temperature):
            return NotImplemented
        return not self == other


    def __lt__(self, other):
        if not isinstance(other, Temperature):
            return NotImplemented
        return self.to_kelvin () < other.to_kelvin() - self._TOLERANCE


    def __le__(self, other):
        if not isinstance(other, Temperature):
            return NotImplemented
        return self.to_kelvin() <= other.to_kelvin() + self._TOLERANCE


    def __gt__(self, other):
        if not isinstance(other, Temperature):
            return NotImplemented
        return self.to_kelvin() > other.to_kelvin() + self._TOLERANCE


    def __ge__(self, other):
        if not isinstance(other, Temperature):
            return NotImplemented
        return self.to_kelvin() >= other.to_kelvin() - self._TOLERANCE
