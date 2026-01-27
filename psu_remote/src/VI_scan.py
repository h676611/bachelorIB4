import csv
from datetime import datetime
import matplotlib.pyplot as plt
import pandas
from statistics import stdev, mean
import time

from .helpers import inclusive_range, get_logger

class VI():
    """ VI tester class"""
    def __init__(self, psu, config, verbose=False, log_level="INFO"):
        self.config = config
        self.psu = psu
        self.logger = get_logger(__name__, verbose=verbose, log_level=log_level)
        self.headers = ["Time", "Current", "Voltage", "Sigma_voltage"]
        self.delimiter = "\t"

        self.steps = inclusive_range(self.config["start"], self.config["end"],
                                     self.config["step"])
        if min(self.steps) < 0.0001:
            raise ValueError("Do not include zero in the current range")
        self.reset()

    def reset(self):
        self.measurements = []
        self.start = time.time()
        self.timestamp_start = datetime.now().replace(microsecond=0).isoformat()
        self.psu.set_output(0)

        #self.psu.set_autorange(True) not implemented for hmp4040 yet
        #self.psu.set_source("CURR") not implemented for hmp4040 yet

        self.psu.set_voltage(self.config["limit"])


    def save(self):
        """Write measurements to file"""
        with open(self.config["fname"], "w+") as outcsv:
            writer = csv.DictWriter(outcsv, self.headers,
                                delimiter=self.delimiter)
            writer.writeheader()
            writer.writerows(self.measurements)
        self.logger.info("Saved output to ", self.config["fname"])

    def scan(self):
        """Perform the VI scan"""

        if self.config["show"]:
            self.init_show()

        for step in self.steps:
            self.psu.set_current(step)
            self.psu.set_output(1)
            time.sleep(self.config["step_time"])
            now = time.time()
            measurement = {key: None for key in self.headers}
            measurement["Time"] = now - self.start
            measurement["Current"] = step
            voltages = [float(self.psu.get_voltage())
                        for _ in range(self.config["samples"])]
            avg = mean(voltages)
            sig = 0
            if self.config["samples"] > 1:
                sig = stdev(voltages)
            measurement["Voltage"] = avg
            measurement["Sigma_voltage"] = sig
            self.measurements.append(measurement)
            self.psu.get_current()
            self.psu.set_output(0)
            self.logger.info(("Time: {:3d} [s] — Current: {:2f} [%] —"
              + " Voltage: {:.2e} [I] — Sigma Voltage: {:.2e} [I]").format(
                  int(measurement["Time"]), step, avg, sig))

            if self.config["show"]:
                self.update_show()

        self.save()
        if self.config["plot"]:
            self.plot()

        self.psu.ramp_down()

    def init_show(self):
        """Quick and dirty plotting while program runs"""
        plt.ion()
        plt.figure()

    def update_show(self, save=False):
        """Quick and dirty plotting while program runs"""
        vs = [i["Voltage"] for i in self.measurements]
        cs = [i["Current"] for i in self.measurements]
        plt.plot(vs, cs)
        plt.xlabel("Voltage [V]")
        plt.ylabel("Current [I]")
        plt.pause(0.0001)
        plt.show()
        plt.clf()

    def plot(self):
        """Make proper plots of the results"""
        results = pandas.read_csv(self.config["fname"], delimiter=self.delimiter)
        figure_title = self.config["tag"] + "_" + self.timestamp_start

        plt.figure()
        plt.title(figure_title)
        plt.errorbar(results["Current"], results["Voltage"],
                     results["Sigma_voltage"], capsize = 2, linestyle="None",
                     fmt=".k", ecolor="k")
        plt.xlabel("Current [I]")
        plt.ylabel("Voltage [V]")
        outpath = self.config["fname"].replace(".csv","_VI.png")
        plt.savefig(outpath)
        self.logger.info("Saved VI plot to ", outpath)

        plt.figure()
        plt.title(figure_title)
        plt.plot(results["Time"], results["Voltage"], linestyle="None",
                 color="k", marker="o")
        plt.xlabel("time [s]")
        plt.ylabel("Voltage [V]")
        outpath = self.config["fname"].replace(".csv","_Vt.png")
        plt.savefig(outpath)
        self.logger.info("Saved Vt plot to ", outpath)

        plt.figure()
        plt.title(figure_title)
        plt.plot(results["Time"], results["Current"], linestyle="None",
                 color="k", marker="o")
        plt.xlabel("Time [s]")
        plt.ylabel("Current [I]")
        outpath = self.config["fname"].replace(".csv","_It.png")
        plt.savefig(outpath)
        self.logger.info("Saved It plot to ", outpath)
