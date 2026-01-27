import sys, os
sys.path.append(os.getcwd())

from src.mm_k6500 import K6500
from helpers import common_parser, k6500_parser, mm_parser, check_dryrun
from src.helpers import get_logger


def make_parser():
    parser = common_parser()
    parser = k6500_parser(parser)
    parser = mm_parser(parser)
    parser.description = ("Command line readout of a Keithley DMM6500 multimeter")
    return parser

def main(inargs=None):
    """
    A script enabling remote readout of a Keithley DMM 6500 mutlimter through the
    command line
    """
    parser = make_parser()
    args = parser.parse_args(inargs)
    check_dryrun(args)
    logger = get_logger("k6500_remote", verbose=args.verbose,
                        log_level=args.log_level)

    psu = K6500(args.verbose)
    psu.connect_psu(args.mode, args.address, args.port, args.remote)

    for arg in vars(args):
        if arg.startswith("set_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            getattr(psu, arg)(getattr(args, arg))
    for arg in vars(args):
        if arg.startswith("get_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            if arg=="get_channel_voltage":
                print(getattr(psu, arg)(getattr(args,arg)))
            else:
                print(getattr(psu, arg)())


if __name__ == "__main__":
    main()
