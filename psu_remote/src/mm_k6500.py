import re
from .psu import PSU
from .helpers import get_logger

class K6500(PSU):
    """
    Keithley DMM 6500 multimeter mixin for the PSU class

    10 channels, assuming a scan card has been installed
    """

    def __init__(self, verbose=False, log_level="INFO"):
        super().__init__(channels=10, verbose=verbose, log_level=log_level)
        self.logger = get_logger("K6500", verbose=verbose, log_level=log_level)
        self.visa_commands = {
            #NB: Trailing spaces in these strings are important
            "get_id": "*IDN?",
            "reset": "*RST",
            # "get_error": "SYST:ERR?",
            # "set_source": "SOUR:FUNC ",
            # "get_current": "MEAS:CURR?",
            "get_voltage": "MEAS:VOLT?",
            "set_channel": "route:close",  # NOTE, special set channel treatment below
            "get_channel": "route:multiple:close?",
            "get_channel_voltage": "ROUT:OPEN:ALL;:ROUT:CLOS (@{channel});:READ?"
        }

    def set_channel(self, channel):
        """Select output channel"""
        if not self.visa_commands["set_channel"]:
            raise NotImplementedError
        channel = self._check_channel(channel)
        # open all and close selected channel (no response left in buffer)
        command = (f"route:open:all; "
                   f"{self.visa_commands['set_channel']} (@{channel})")
        return self._write_message(command)

    def get_channel(self):
        """query channel"""
        if not self.visa_commands["get_channel"]:
            raise NotImplementedError
        query = self._query_message(self.visa_commands["get_channel"])
        return re.search('(?<=\\@)(.*?)(?=\\,)', query).group(1)
