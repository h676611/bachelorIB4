from .psu import PSU
from .helpers import get_logger


class K2400(PSU):
    """Keithley 2400 mixin for the PSU class"""

    def __init__(self, verbose=False, log_level="INFO"):
        super().__init__(channels=1, verbose=verbose, log_level=log_level)
        self.logger = get_logger("K2400", verbose=verbose, log_level=log_level)
        self.visa_commands = {
            # Note: Some commands may differ on the 2400 vs. 2450.
            # Adjust them if necessary for your particular 2400 SCPI requirements.
            "get_id": "*IDN?",
            "get_error": "SYST:ERR?",
            "set_output": "OUTP ",
            "set_output_all": "OUTP:GEN ",
            "set_source": "SOUR:FUNC ",
            "set_autorange": "SOUR:CURR:RANG:AUTO ",
            "set_current": "SOUR:CURR ",
            "set_voltage": "SOUR:VOLT ",
            "set_voltage_range": "SOUR:VOLT:RANG ",
            "get_current": "MEAS:CURR?",
            "get_voltage": "MEAS:VOLT?",
            "set_current_limit": "SOUR:VOLT:ILIMIT ",
            "set_voltage_limit": "SOUR:CURR:VLIMIT ",
            "get_display_current": "SOUR:CURR?",
            "get_display_voltage": "SOUR:VOLT?",
            "get_display_output": "OUTP?",
            "get_current_limit": "SOUR:VOLT:ILIMIT?",
            "get_voltage_limit": "SOUR:CURR:VLIMIT?",
            "set_four_wire_sense": ":SENSe:CURRent:RSENse "
        }

    def get_voltage(self):
        response = self._query_message(self.visa_commands["get_voltage"])
        try:
            voltage_str = response.split(",")[0].strip()
            return float(voltage_str)
        except (ValueError, IndexError) as e:
            self.logger.error(f"Could not parse voltage from response: '{response}'")
            raise ValueError(f"Could not parse voltage from response: '{response}'") from e

    def get_current(self):
        response = self._query_message(self.visa_commands["get_current"])
        try:
            current_str = response.split(",")[1].strip()  # Use second value which is typically actual current
            return float(current_str)
        except (ValueError, IndexError) as e:
            self.logger.error(f"Could not parse current from response: '{response}'")
            raise ValueError(f"Could not parse current from response: '{response}'") from e

    def set_voltage_range(self, rng: int):
        """Set the source voltage range on the Keithley 2400 (10 V or 100 V)."""
        rng = 100 if int(rng) >= 100 else 10
        # Chain the commands correctly so only one query is sent at the end
        self._query_message(
            f":SOUR:FUNC VOLT;:SOUR:VOLT:RANG {rng};:SOUR:VOLT:RANG?"
        )

