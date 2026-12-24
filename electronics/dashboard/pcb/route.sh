#!/bin/sh
# KiCad 7 + freerouting 1.9 ister. FR=freerouting.jar
set -e
/usr/bin/python3 gen_pcb.py; cp bozkir250_dash.kicad_pcb /tmp/unrouted.kicad_pcb; rm -f dash.ses
xvfb-run -a timeout 2400 java -jar ${FR:-/tmp/fr.jar} -de dash.dsn -do dash.ses -mp 25 -mt 1 -oit 5 > route.log 2>&1
/usr/bin/python3 finish_pcb.py
