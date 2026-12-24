"""Bozkir 250 gosterge paneli karti: devre tanimi (tek kaynak). Sema, PCB, BOM buradan uretilir."""
R='Device:R';C='Device:C';Z='Device:D_Zener';SK='Device:D_Schottky'
FR,FC='Resistor_SMD:R_0603_1608Metric','Capacitor_SMD:C_0603_1608Metric';C8,C12,C20='Capacitor_SMD:C_0805_2012Metric','Capacitor_SMD:C_1206_3216Metric','Capacitor_SMD:C_1210_3225Metric'
SMA,SMB,S323='Diode_SMD:D_SMA','Diode_SMD:D_SMB','Diode_SMD:D_SOD-323'
P={}
def add(r,s,v,f,n,at,mpn='',g=''):P[r]=dict(sym=s,val=v,fp=f,nets=n,at=at,mpn=mpn,grp=g)
def res(r,v,a,b,at,g,f=FR):add(r,R,v,f,{'1':a,'2':b},at,f'%1 {f.split("_")[2]}',g)
def cap(r,v,a,at,g,f=FC,b='GND'):add(r,C,v,f,{'1':a,'2':b},at,'X7R',g)
# --- J1 arac konnektoru
J1=['KL30','GND','KL15','GND','CANH','CANL','IN_LEFT','IN_RIGHT','IN_HIGH','IN_NEUTRAL','IN_OIL','IN_STAND','IN_BTNA','IN_BTNB','IN_FUEL','IN_WHEEL']
add('J1','Connector_Generic:Conn_02x08_Odd_Even','Arac 16p','Connector_Molex:Molex_Micro-Fit_3.0_43045-1600_2x08_P3.00mm_Horizontal',{str(i+1):n for i,n in enumerate(J1)},(98,66,180),'Molex 43045-1600','Konnektor')
g='Guc'
add('F1','Device:Polyfuse','1,1A 33V','Fuse:Fuse_1812_4532Metric',{'1':'KL30','2':'VF'},(112,66,90),'Bourns MF-MSMF110/33X',g)
add('D1',SK,'SS16',SMA,{'2':'VF','1':'VP'},(112,58,90),'SS16 60V 1A',g)
add('D2',Z,'SMBJ33A',SMB,{'1':'VP','2':'GND'},(119,58,90),'SMBJ33A',g)
cap('C1','4u7/100V','VP',(119,50,90),g,C20);cap('C2','220n/100V','VP',(114.5,50,90),g,C8)
add('U2','Regulator_Switching:LMR36510ADDA','LMR36510ADDA','Package_SO:Texas_HTSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.95x4.9mm_Mask2.4x3.1mm_ThermalVias',{'1':'GND','2':'VP','3':'VP','5':'FB5','6':'VCC5','7':'BST5','8':'SW5','9':'GND'},(108,43,0),'TI LMR36510ADDAR',g)
cap('C3','1u','VCC5',(102,47.5,90),g);cap('C4','100n','BST5',(114.5,41,90),g,FC,'SW5')
add('L1','Device:L','22u 1,5A','Inductor_SMD:L_Changjiang_FNR6045S',{'1':'SW5','2':'+5V'},(117,34,0),'Changjiang FNR6045S220MT',g)
cap('C5','22u/16V','+5V',(120,26.5,90),g,C12);cap('C6','22u/16V','+5V',(116,26.5,90),g,C12)
res('R1','100k','+5V','FB5',(110,36,0),g);res('R2','24k9','FB5','GND',(106,36,0),g)
add('U3','Regulator_Switching:AP63203WU','AP63203WU','Package_TO_SOT_SMD:TSOT-23-6',{'1':'+3V3','2':'+5V','3':'+5V','4':'GND','5':'SW3','6':'BST3'},(104,26,0),'Diodes AP63203WU-7',g)
cap('C7','10u/16V','+5V',(110,27,90),g,C8);cap('C8','100n','BST3',(104,22,0),g,FC,'SW3')
add('L2','Device:L','3u9 3A','Inductor_SMD:L_Changjiang_FNR4030S',{'1':'SW3','2':'+3V3'},(97.5,25,0),'Changjiang FNR4030S3R9MT',g)
cap('C9','22u/6V3','+3V3',(97,31,0),g,C8);cap('C10','22u/6V3','+3V3',(97,33.8,0),g,C8)
g='Arka isik'
add('U4','Driver_LED:TPS61165DBV','TPS61165DBV','Package_TO_SOT_SMD:SOT-23-6',{'1':'+5V','2':'BL_PWM','3':'SWL','4':'GND','5':'COMPL','6':'LEDK'},(105,11,0),'TI TPS61165DBVR',g)
add('L3','Device:L','10u 1A','Inductor_SMD:L_Changjiang_FNR4030S',{'1':'+5V','2':'SWL'},(111.5,8,0),'Changjiang FNR4030S100MT',g)
add('D3',SK,'SS14',SMA,{'2':'SWL','1':'LEDA'},(111,14.5,180),'SS14',g);cap('C11','1u/50V','LEDA',(103,16,0),g,C8);cap('C12','220n','COMPL',(100,11,90),g);res('R3','5R1','LEDK','GND',(100,6.5,90),g);cap('C13','4u7','+5V',(118,8,90),g,C8);res('R4','10k','BL_PWM','GND',(97,11,90),g)
g='Islemci'
E={'1':'GND','40':'GND','41':'GND','2':'+3V3','3':'EN','27':'BOOT','13':'USB_DN','14':'USB_DP','39':'A_FUEL','15':'A_VBAT','38':'IGN','36':'WHEEL','37':'TXD0','4':'R3','5':'R4','6':'R5','7':'R6','8':'R7','9':'G2','10':'G3','11':'G4','12':'G5','17':'G6','18':'G7','19':'B3','20':'B4','21':'B5','22':'B6','23':'B7','24':'PCLK_M','25':'DE','31':'HSYNC','32':'VSYNC','33':'DISP','34':'BL_PWM','35':'CAN_TX','30':'CAN_RX','28':'SDA','29':'SCL','26':'CAN_STB'}
add('U1','RF_Module:ESP32-S3-WROOM-1','ESP32-S3-WROOM-1-N8R2','RF_Module:ESP32-S3-WROOM-1',E,(16.5,36,90),'Espressif ESP32-S3-WROOM-1-N8R2',g)
cap('C14','22u/6V3','+3V3',(12,53.5,0),g,C8);cap('C15','100n','+3V3',(12,50.8,0),g);res('R5','10k','+3V3','EN',(17,50.8,0),g);cap('C16','1u','EN',(17,53.5,0),g);res('R6','10k','+3V3','BOOT',(37,28,90),g)
add('SW1','Switch:SW_Push','BOOT','Button_Switch_SMD:SW_SPST_B3U-1000P',{'1':'BOOT','2':'GND'},(37,20,90),'Omron B3U-1000P',g);add('SW2','Switch:SW_Push','RESET','Button_Switch_SMD:SW_SPST_B3U-1000P',{'1':'EN','2':'GND'},(34,57,0),'Omron B3U-1000P',g)
res('R7','33R','PCLK_M','PCLK',(37,33,0),g)
add('J3','Connector_Generic:Conn_01x04','USB servis','Connector_JST:JST_PH_B4B-PH-K_1x04_P2.00mm_Vertical',{'1':'VUSB','2':'USB_DN','3':'USB_DP','4':'GND'},(22,70,0),'JST B4B-PH-K-S',g)
add('U5','Power_Protection:USBLC6-2SC6','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6',{'1':'USB_DN','6':'USB_DN','3':'USB_DP','4':'USB_DP','2':'GND','5':'VUSB'},(24,62,90),'ST USBLC6-2SC6',g)
add('D4',SK,'SS14',SMA,{'2':'VUSB','1':'+5V'},(33,66,0),'SS14',g)
g='CAN'
add('U6','Interface_CAN_LIN:TCAN334G','TCAN334GDR','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{'1':'CAN_TX','2':'GND','3':'+3V3','4':'CAN_RX','5':'GND','6':'CANL','7':'CANH','8':'CAN_STB'},(45,54,0),'TI TCAN334GDR',g)
cap('C17','100n','+3V3',(40,49.5,0),g);res('R8','10k','CAN_STB','GND',(45,49.5,0),g)
add('D5','Power_Protection:NUP2105L','NUP2105L','Package_TO_SOT_SMD:SOT-23',{'1':'CANL','2':'CANH','3':'GND'},(53,57,0),'onsemi NUP2105LT1G',g)
add('JP1','Jumper:SolderJumper_2_Open','120R secim','Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm',{'1':'CANH','2':'CTERM'},(51,51,0),'',g);res('R9','120R','CTERM','CANL',(57,51,0),g,'Resistor_SMD:R_1206_3216Metric')
g='Ekran'
L=['LEDK','LEDA','GND','+3V3','GND','GND','GND','R3','R4','R5','R6','R7','GND','GND','G2','G3','G4','G5','G6','G7','GND','GND','GND','B3','B4','B5','B6','B7','GND','PCLK','DISP','HSYNC','VSYNC','DE',None,'GND',None,None,None,None]
add('J2','Connector_Generic:Conn_01x40','LCD 4.3in 40p','Connector_FFC-FPC:Hirose_FH12-40S-0.5SH_1x40-1MP_P0.50mm_Horizontal',{str(i+1):n for i,n in enumerate(L) if n},(66,7,180),'Hirose FH12-40S-0.5SH(55)',g)
cap('C18','10u','+3V3',(82,12.5,0),g,C8);cap('C19','100n','+3V3',(86.5,12.5,0),g);res('R10','10k','DISP','GND',(52,13,0),g)
g='Girisler'
add('U7','Interface_Expansion:TCA9534','TCA9534PWR','Package_SO:TSSOP-16_4.4x5mm_P0.65mm',{'1':'GND','2':'GND','3':'GND','4':'X_LEFT','5':'X_RIGHT','6':'X_HIGH','7':'X_NEUTRAL','9':'X_OIL','10':'X_STAND','11':'X_BTNA','12':'X_BTNB','8':'GND','14':'SCL','15':'SDA','16':'+3V3'},(66,28,0),'TI TCA9534PWR',g)
cap('C20','100n','+3V3',(66,23,0),g);res('R11','4k7','+3V3','SDA',(56,25,90),g);res('R12','4k7','+3V3','SCL',(59,25,90),g)
ch=[('LEFT',1),('RIGHT',1),('HIGH',1),('NEUTRAL',0),('OIL',0),('STAND',0),('BTNA',0),('BTNB',0)]
for i,(n,hi) in enumerate(ch):
    x=46+i*6.2;res(f'R{20+i}','100k' if hi else '10k','IN_'+n,'X_'+n,(x,43.5,90),g)
    res(f'R{30+i}','33k' if hi else '10k','X_'+n,'GND',(x,39.5,270),g) if hi else res(f'R{30+i}','10k','+5V','IN_'+n,(x+2.4,43.5,270),g)
    cap(f'C{30+i}','100n','X_'+n,(x+2.4,39.5,90) if hi else (x,39.5,90),g);add(f'D{20+i}',Z,'BZT52C4V7',S323,{'1':'X_'+n,'2':'GND'},(x+.6,34.8,90),'BZT52C4V7S',g)
res('R40','220R','+5V','IN_FUEL',(96,53,90),g,'Resistor_SMD:R_1206_3216Metric');res('R41','10k','IN_FUEL','A_FUEL',(99.5,53,90),g);cap('C40','100n','A_FUEL',(102,53,90),g);add('D30',Z,'BZT52C3V3',S323,{'1':'A_FUEL','2':'GND'},(105,53,90),'BZT52C3V3S',g)
res('R42','2k2','+5V','IN_WHEEL',(97,39.5,0),g);res('R43','10k','IN_WHEEL','WHEEL',(97,42,0),g);res('R44','20k','WHEEL','GND',(97,44.5,0),g);cap('C41','1n','WHEEL',(97,47,0),g)
res('R45','100k','VP','A_VBAT',(108,53,90),g);res('R46','10k','A_VBAT','GND',(104,58,0),g);cap('C42','100n','A_VBAT',(104,60.5,0),g)
res('R47','100k','KL15','IGN',(60,64,90),g);res('R48','27k','IGN','GND',(57,64,90),g);cap('C43','100n','IGN',(54,64,90),g);add('D31',Z,'BZT52C3V6',S323,{'1':'IGN','2':'GND'},(51,64,90),'BZT52C3V6S',g)
g='Isik sensoru'
add('U8','Sensor_Optical:LTR-303ALS-01','LTR-303ALS-01','OptoDevice:Lite-On_LTR-303ALS-01',{'1':'+3V3','3':'GND','4':'SCL','6':'SDA'},(6,70,0,'B'),'Lite-On LTR-303ALS-01',g);cap('C44','100n','+3V3',(6.5,66,0),g)
add('TP1','Connector:TestPoint','TXD0','TestPoint:TestPoint_Pad_D1.5mm',{'1':'TXD0'},(31,20.5,0),'','Test')
for i,(x,y) in enumerate([(4,4),(122,4),(4,72+0),(122,72)]):
    add(f'H{i+1}','Mechanical:MountingHole','M3','MountingHole:MountingHole_3.2mm_M3',{},(x if i!=2 else 42,y,0),'','Mekanik')
W,H=126,76
