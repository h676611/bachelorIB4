call env/Scripts/activate

pip install -r requirements.txt

set PYTHONPATH=%PYTHONPATH%;%CD%\psu_remote
set PYTHONPATH=%PYTHONPATH%;%CD%\influx_scripts
set PYTHONPATH=%PYTHONPATH%;%CD%\julabo_remote

python src/main_window.py
