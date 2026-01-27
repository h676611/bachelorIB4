from datetime import datetime
import json
import pprint
import sys, os
sys.path.append(os.getcwd())

from helpers import (check_path, common_parser, hmp4040_parser, VI_parser,
                     check_dryrun)
from src.psu_hmp4040 import HMP4040
from src.VI_hmp4040 import VI_HMP4040

"""
A script for performing VI measurements through remote control of a
Rohde & Schwarz power supply unit
"""

def make_parser():
    parser = common_parser()
    parser = VI_parser(parser)
    parser = hmp4040_parser(parser)
    parser.description = ("A script for taking VI measurements through remote"
                       + " control of a Rohde & Schwarz HMP4040 PSU")

    return parser

def main(inargs=None):
    parser = make_parser()
    args= parser.parse_args(inargs)

    check_dryrun(args)

    args = vars(args)
    if args["config"]:
        with open(args["config"], "r") as f:
            json_conf = json.load(f)
            for key, value in json_conf.items():
                if key not in args or args[key] == None:
                    args[key] = value
    if args["path"]:
        args["path"] = check_path(args["path"], args["verbose"])
    args["fname"] = (args["path"] + "VI_scan_" +
                     datetime.now().replace(microsecond=0).isoformat()
                     + "_" +args["tag"] + ".csv").replace(":",".")

    psu = HMP4040(verbose=args["verbose"])
    psu.connect_psu(args["mode"], args["address"], args["port"])
    if args["set_channel"]:
        psu.set_channel(args["set_channel"])
    scanner = VI(psu, args)
    scanner.scan()


if __name__ == "__main__":
    main()
