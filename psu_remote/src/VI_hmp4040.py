from .VI_scan import VI

class VI_HMP4040(VI):
    """VI scan setup specific to the HMP4040 psu"""
    def reset(self):
        self.psu.set_voltage(self,config["limit"])
        super().reset()
