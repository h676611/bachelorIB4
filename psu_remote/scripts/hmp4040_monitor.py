import sys, os
sys.path.append(os.getcwd())
import argparse
import csv
import datetime
import time

from helpers import common_parser, monitor_parser, hmp4040_parser, KeyboardThread
from src.psu_hmp4040 import HMP4040
from src.helpers import get_logger

def make_parser():
    parser = common_parser()
    parser = monitor_parser(parser)
    parser = hmp4040_parser(parser)
    parser.description = ("A script monitoring voltage and current of a "
                       + "R&S HMP4040 power supply unit")

    return parser

def main(inargs=None):
    """ A script monitoring R&S HPM4040 voltage and power through the
    command line
    """

    parser = make_parser()
    args = parser.parse_args(inargs)
    logger = get_logger("hmp4040_monitor", verbose="True",
                        log_level=args.log_level)

    psu = HMP4040(args.verbose)
    psu.connect_psu(args.mode, args.address, args.port, args.remote)

    channel = args.set_channel or 1
    psu.set_channel(channel)

    kthread = KeyboardThread()
    kill_program = False
    exit_instruction = "Press any key to exit monitor."

    logger.info(exit_instruction)
    iteration = 0
    start = datetime.datetime.now()
    data = {"measurement": [], "timestamp": [], "time": [], "voltage": [],
            "current": []}

    while not kill_program:
        kill_program = kthread.kill

        voltage = psu.get_voltage()
        current = psu.get_current()
        duration = datetime.datetime.now() - start

        data["measurement"].append(iteration)
        data["timestamp"].append(datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3])
        data["time"].append(duration.total_seconds())
        data["voltage"].append(voltage)
        data["current"].append(current)

        logger.info("voltage: {}, current: {}".format(voltage, current))

        #todo write to csv in log folder. timestamped file name, channel name
        if iteration % 100 == 0 and iteration != 0:
            logger.info(exit_instruction)

        iteration+=1
        time.sleep(args.delay)

    #save output
    if args.save_output:
        now = datetime.datetime.now().strftime("%d-%m-%Y_%H.%M.%S")
        outfile = "output/hmp4040_monitor_channel_{}_{}.csv".format(channel, now)
        
        try:
            with open(outfile, "w") as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(data.keys())
                writer.writerows(zip(*data.values()))
            logger.info("monitor data written to {}".format(outfile))
        except IOError:
            logger.error("I/O error")


if __name__ == "__main__":
    main()
