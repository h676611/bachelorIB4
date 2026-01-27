from .psu import PSU
from .helpers import get_logger

class HMP4040(PSU):
    """Rohde & Schwarz HMP4040 PSU mixin for the PSU class"""

    def __init__(self, verbose=False, log_level="INFO"):
        super().__init__(channels=4,verbose=verbose, log_level=log_level)
        self.logger = get_logger("HMP4040", verbose=verbose, log_level=log_level)
        self.visa_commands = {
            #NB: Trailing spaces in these strings are important
            "get_id": "*IDN?",
            "set_channel": "INST OUT",
            "get_channel": "INST:NSEL?",
            "get_error": "SYST:ERR?",
            "set_output": "OUTP ",
            "set_output_all": "OUTP:GEN ",
            "set_source": "SOUR FUNC ",
            #"set_autorange": "SET AUTORANGE CMD",
            "set_current": "CURR ",
            "set_voltage": "VOLT ",
            "get_current": "MEAS:CURR?",
            "get_voltage": "MEAS:VOLT?",
            "set_current_limit": "VOLT ILIM ",
            "set_voltage_limit": "CURR VLIM ",
            "get_display_current": "CURR?",
            "get_display_voltage": "VOLT?",
            "get_display_output": "OUTP:SEL?",
            "get_current_limit": "VOLT ILIM?",
            "get_voltage_limit": "CURR VLIM?",
            "set_remote": {"mixed": "SYST:MIX", "local": "SYST:LOC",
                           "remote": "SYST:REM"},
            #"get_channel_voltage":         "INST OUT{channel};MEAS:VOLT?",
            #"get_channel_current":         "INST OUT{channel};MEAS:CURR?",
            #"get_channel_set_voltage":     "INST OUT{channel};VOLT?",
            #"get_channel_set_current":     "INST OUT{channel};CURR?",
            #"set_channel_voltage":         "INST OUT{channel};VOLT {voltage}",
            #"set_channel_current":         "INST OUT{channel};CURR {voltage}",
            #"set_channel_current_voltage": "INST OUT{channel};CURR {current};VOLT {voltage}",
            "set_current_voltage": "CURR {current};VOLT {voltage}",
            }

    def set_current_voltage(self, current, voltage):
        """
        Set current and voltage

        R&S devices seem to have a hard time grouping commands,
        so this is sent as separate commands. Not thread safe.
        """
        if not self.visa_commands["set_current_voltage"]:
            raise NotImplementedError
        current = str(current * self.current_unit_mult)
        voltage = str(voltage * self.voltage_unit_mult)
        curr_cmd = (self.visa_commands["set_current_voltage"].split(";")[0]
                    .format(current))
        volt_cmd = (self.visa_commands["set_current_voltage"].split(";")[1]
                    .format(voltage))
        msg = self.write_message(curr)
        return (self.write_message(curr_cmd) +
                "\n" +
                self._write_message(volt_cmd))
