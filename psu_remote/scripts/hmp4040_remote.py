import sys, os
sys.path.append(os.getcwd())

import argparse
import pprint

from helpers import common_parser, hmp4040_parser, remote_parser, check_dryrun
from src.psu_hmp4040 import HMP4040
from src.helpers import get_logger


def make_parser():
    parser = common_parser()
    parser = hmp4040_parser(parser)
    parser = remote_parser(parser)
    parser.descritpion = ("A script enabliong command line controll of a "
                          + "R&S HMP4040 power supply unit")

    return parser

def main(inargs=None):
    """A script enabling controll of R&S HMP4040 PSU through the command line"""
    parser = make_parser()
    args = parser.parse_args(inargs)
    check_dryrun(args)
    logger = get_logger("hmp4040_remote", verbose=args.verbose,
                        log_level=args.log_level)

    psu = HMP4040(args.verbose)
    psu.connect_psu(args.mode, args.address, args.port, args.remote)

    for arg in vars(args):
        if arg.startswith("set_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            if arg == "set_channel_current_voltage":
                channel = int(getattr(args,arg)[0])
                current = float(getattr(args,arg)[1])
                voltage = float(getattr(args,arg)[2])
                PSU.set_channel_current_voltage(channel, current, voltage)

            elif arg != "set_channel_current_voltage" and "set_channel_" in arg:
                channel = int(getattr(args,arg)[0])
                val = float(getattr(args,arg)[1])
                print(getattr(psu, arg)(channel, val))
            else:
                getattr(psu, arg)(getattr(args, arg))

    for arg in vars(args):
        if arg.startswith("get_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            if "get_channel_" in arg:
                print(getattr(psu, arg)(getattr(args,arg)))
            else:
                print(getattr(psu, arg)())


if __name__ == "__main__":
    main()
