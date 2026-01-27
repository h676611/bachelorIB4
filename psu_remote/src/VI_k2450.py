from .VI_scan import VI

class VI_K2450(VI):
    """VI scan setup specific to the Keithley 2450 psu"""
    def reset(self):
        self.psu.set_voltage(self,config["limit"])
        self.psu.set_voltage_limit(self,config["limit"])
        #not sure how necessary this is, but the keitley has the compliance
        #setting, so why not.
        super().reset()
