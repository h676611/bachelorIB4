import sys, os
sys.path.append(os.getcwd())

from datetime import datetime
import json

from helpers import (check_path, common_parser, k2450_parser, IV_parser,
                     check_dryrun)
from src.psu_k2450 import K2450
from src.IV_scan import IV

"""
A script for performing IV measurements through remote control of a Keithley 2450
power supply unit
"""

def make_parser():
    parser = common_parser()
    parser = IV_parser(parser)
    parser = k2450_parser(parser)
    parser.description = ("A script for taking IV measurements through remote"
                          " control of a Keitley 2450 power supply unit")
    return parser


def main(inargs=None):
    parser = make_parser()
    args = parser.parse_args(inargs)

    check_dryrun(args)

    psu = K2450(verbose=args.verbose)
    psu.connect_psu(args.mode, args.address, args.port)

    args = vars(args)
    if args["path"]:
        args["path"] = check_path(args["path"], args["verbose"])
    if args["config"]:
        with open(args["config"], "r") as f:
            json_conf = json.load(f)
            for key, value in json_conf.items():
                if key not in args:
                    args[key] = value
    args["fname"] = (args["path"] + "/IV_scan_" +
                     datetime.now().replace(microsecond=0).isoformat()
                     + "_" +args["tag"] + ".csv").replace(":",".")

    scanner = IV(psu, args)
    scanner.scan()


if __name__ == "__main__":
    main()



#TODO: temp humidity (look up in influxDB - maybe keep to a separate script?)
