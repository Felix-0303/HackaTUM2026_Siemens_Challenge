Headless policy benchmark used for report v3, section "Measured on the simulator".
Unzip HackaTUM11-Datacenter-VM-Package.zip OUTSIDE this repo, then in a venv with
flask==3.1.3 flask-httpauth==4.8.1 flask-restx==1.3.0 requests==2.32.3 pyyaml==6.0.2 (tested: Python 3.13):
  mkdir -p /tmp/claude-501
  SIM_ROOT=/path/to/datacenter/code python bench.py 20
Options (environment): POL=comma list of policies, TICKS=180, TAG=suffix, SIMULATION_TIME_SCALE.
Contains a replica of the reference agent's rule table: challenge-derived, do not publish.
