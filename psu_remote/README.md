# PSU Remote

NB: This project is still in development.

A python module for remote controlling power supply units.

The PSU class can communicate with the PSU through pyvisa, or remote controll
another PSU class intstance using ZeroMQ. This will allow several processes on
the same computer to access the same PSU.

## Install

Check out the repository

`git clone ssh://git@gitlab.cern.ch:7999/shellesu/psu_remote.git`

I recommend create a virtual python environment

`python -m venv env`

now do

`. setup.py`

on linux and mac, or

`call setup.bat`

on windows to activate the virtual environment and set the necessary python paths

Install the required python packages using

`pip install -r requirements.txt`

To get the Visa adresses of any connected power supplies, run the script

`scripts/list_resources.py`

## Usage

### Command Line Remote Controllers
Use scripts/hmp4040_remote.py and scripts/k2450_remote.py to send commands to
the PSUs via command line arguments. To see the available commands, run

`scripts/hmp4040_remote --help`

`scripts/k2450_remote --help`

`scripts/k6500_remote --help`

### IV Scans
So far, a IV scan routine (setting a voltage and measuring the current) has
only been developed for the Keithley 2450 PSU. To run an IV scan, use the script

`scripts/k2450_IVscan.py`

The parameters can be set using command line arguments (use argument `--help` to
see all available arguments) or as a JSON config file. Config files are given to
the IV scan script using the `--config` argument.

### VI Scans
So far, a VI scan routine (setting a current and measuring the drawn voltage)
has only been developed for the Roede and Schwartz HMP4040 PSU. To run a VI
scan, use the script

`scripts/hmp4040_VIscan.py`

The parameters of the scan can be set using command line arguments
(use argument `--help` to see all available arguments) or as a JSON config file.
Config files are given to the IV scan script using the `--config` argument.

## Components
The PSU class is a generic class emulating a power supply unit. To controll a
specific brand and make of PSU, the idea is to create mixin classes to this
generic class, changing the behaviour of the parent class where appropriate.
See for example the HMP4040 mixin class. Out of the box, without any mixins, the
PSU class is only set up to communicate with the DummyPSU class.

The DummyPSU class can emulate some basic PSU functionality. This enables
testing of the module without having an actual PSU to connect to via pyvisa.

The PSU class contains functionality for communicating with a PSU through VISA
commands, or through a ZeroMQ message queue to a different PSU class instance.
This allows for multiple processes to access the same PSU from the same PC.
The scripts `scripts/leader_psu.py` and `scripts/follower_psu.py` can be used
to explore this functionality.

The `scripts/` respository contains scripts for remotely controlling power
supplies and for performing measurements.

The `config/` repository contains JSON config files for VI and IV scans.