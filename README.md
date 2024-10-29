# PSU Hub

A GUI for connecting to lab peripherals in the detector lab at the University of Bergen

## Install

in main folder, clone required projects:

`git clone ssh://git@gitlab.cern.ch:7999/shellesu/julabo_remote.git`

`git clone ssh://git@gitlab.cern.ch:7999/shellesu/psu_remote.git`

`git clone ssh://git@gitlab.cern.ch:7999/shellesu/influx_scripts.git`

create virtual environment

`python -m venv env`

run setup.sh, this will enable the virtual environment, update dependencies and fix the python path

`. setup.sh`

