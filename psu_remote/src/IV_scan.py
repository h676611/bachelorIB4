import copy
import csv
from datetime import datetime
import matplotlib.pyplot as plt
import pandas
from statistics import stdev, mean
import time

from .helpers import inclusive_range, get_logger

class IV():
    """IV tester class"""
    def __init__(self, psu, config, verbose=False, log_level="INFO"):
        self.config = config
        self.logger = get_logger(__name__, verbose=verbose, log_level=log_level)
        self.psu = psu
        self.headers = ["Time", "Voltage", "Current", "Sigma_current"]
        self.delimiter = "\t"

        self.steps = inclusive_range(self.config["start"], self.config["end"],
                                self.config["step"])
        if self.config["hyst"]:
            #TODO catch exception if steps < 3 here
            reverse = copy.deepcopy(self.steps[1:-1])
            reverse.reverse()
            self.steps.extend(reverse)
            for _ in range(self.config["hyst_iters"]):
                self.steps.extend(self.steps)
        self.reset()

    def reset(self):
        self.measurements = []
        self.start = time.time()
        self.timestamp_start = datetime.now().replace(microsecond=0).isoformat()

        self.psu.set_autorange(True)
        self.psu.set_source("VOLT")
        self.psu.set_current_limit(self.config["limit"])
        self.psu.set_voltage(0)
        self.psu.set_output(True)

    def save(self):
        """Write measurements to file"""
        with open(self.config["fname"], "w+") as outcsv:
            writer = csv.DictWriter(outcsv, self.headers,
                                delimiter=self.delimiter)
            writer.writeheader()
            writer.writerows(self.measurements)
        self.logger.info(f"Saved output to {self.config['fname']}")

    def scan(self,):
        """Perform the IV scan"""

        if self.config["show"]:
            self.init_show()

        for step in self.steps:
            now = time.time()
            measurement = {key: None for key in self.headers}
            measurement["Time"] = now - self.start
            self.psu.set_voltage(step)
            time.sleep(self.config["step_time"]) #TODO take into account time spent in loop?
            #measurement["Voltage"] = float(self.psu.get_voltage())
            measurement["Voltage"] = step
            currents = [float(self.psu.get_current())
                        for _ in range(self.config["samples"])]
            avg = mean(currents)
            sig = 0
            if self.config["samples"] > 1:
                sig = stdev(currents)
            measurement["Current"] = avg
            measurement["Sigma_current"] = sig
            self.measurements.append(measurement)
            self.logger.info(("Time: {:3d} [s] — Voltage: {:2d} [%] —"
                              + " Current: {:.2e} [I] — Sigma current: {:.2e} [I]").format(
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
        plt.errorbar(results["Voltage"], results["Current"],
                     results["Sigma_current"], capsize = 2, linestyle="None", fmt=".k", ecolor="k")
        plt.xlabel("Voltage [V]")
        plt.ylabel("Current [I]")
        outpath = self.config["fname"].replace(".csv","_IV.png")
        plt.savefig(outpath)
        self.logger.info(f"Saved IV plot to {outpath}")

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
