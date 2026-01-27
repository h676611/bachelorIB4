from .psu import PSU
from .helpers import get_logger

class K2450(PSU):
    """Keithley 2450 mixin for the PSU class"""

    def __init__(self, verbose=False, log_level="INFO"):
        super().__init__(channels=1,verbose=verbose, log_level=log_level)
        self.logger = get_logger("K2450", verbose=verbose, log_level=log_level)
        self.visa_commands = {
            #NB: Trailing spaces in these strings are important
            "get_id": "*IDN?",
            #"set_channel": "SET CHANNEL CMD",
            #"get_channel": "GET CHANNEL CMD",
            "get_error": "SYST:ERR?",
            "set_output": "OUTP ",
            "set_output_all": "OUTP:GEN ",
            "set_source": "SOUR:FUNC ",
            "set_autorange": "SOUR:CURR:RANG:AUTO ",
            "set_current": "SOUR:CURR ",
	    "set_voltage_range": "SOUR:VOLT:RANG ",
            "set_voltage": "SOUR:VOLT ",
            "get_current": "MEAS:CURR?",
            "get_voltage": "MEAS:VOLT?",
            "set_current_limit": "SOUR:VOLT:ILIMIT ",
            "set_voltage_limit": "SOUR:CURR:VLIMIT ",
            "get_display_current": "SOUR:CURR?",
            "get_display_voltage": "SOUR:VOLT?",
            "get_display_output": "OUTP?",
            "get_current_limit": "SOUR:VOLT:ILIMIT?",
            "get_voltage_limit": "SOUR:CURR:VLIMIT?",
            #"set_remote": {"mixed": "SYST:MIX", "local": "SYST:LOC",
            #               "remote": "SYST:REM"}
            "set_four_wire_sense": ":SENSe:CURRent:RSENse "
            }
