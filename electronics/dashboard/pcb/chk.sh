python3 gen_sch.py && kicad-cli sch export netlist -o net.xml --format kicadxml bozkir250_dash.kicad_sch 2>&1 | tail -2; kicad-cli sch export pdf -o sch.pdf bozkir250_dash.kicad_sch 2>&1 | tail -1
