import sys, os
sys.path.append(os.getcwd())

from src.psu_k2450 import K2450
from helpers import common_parser, remote_parser, k2450_parser, check_dryrun
from src.helpers import get_logger


def make_parser():
    parser = common_parser()
    parser = k2450_parser(parser)
    parser = remote_parser(parser)
    parser.description = ("Command line control of a"
                          + " Keithley 2450 power supply unit")

    return parser


def main(inargs=None):
    """
    A script enabling controll of Keithley 2450 PSU through the command line
    """
    parser = make_parser()
    args = parser.parse_args(inargs)
    check_dryrun(args)
    logger = get_logger("k2450_remote", verbose=args.verbose,
                        log_level=args.log_level)

    psu = K2450(args.verbose)
    psu.connect_psu(args.mode, args.address, args.port, args.remote)

    for arg in vars(args):
        if arg.startswith("set_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            getattr(psu, arg)(getattr(args, arg))
        if arg.startswith("get_") and getattr(args, arg) is not None:
            logger.debug("Running command: {}".format(arg))
            print(getattr(psu, arg)())


if __name__ == "__main__":
    main()
