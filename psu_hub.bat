call env/Scripts/activate

pip install -r requirements.txt

export PYTHONPATH=$PYTHONPATH:$(pwd)/psu_remote/
export PYTHONPATH=$PYTHONPATH:$(pwd)/influx_scripts/
export PYTHONPATH=$PYTHONPATH:$(pwd)/julabo_remote/

python src/main_window.py
