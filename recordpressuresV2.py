## Good to be run from command line so thonny can be used for control of system
## cd Adam_scripts/
## python3 recordtemps.py
## Use Ctrl-C on terminal to stop, pressing x on graph will not work
print("RECORD PRESSURES")
print("Press ctrl-C to terminate at any point")
print("Or close the terminal window")

from time import sleep
from datetime import datetime
from ADCPi import ADCPi

# Voltage to pressure calibration
def VtoBar1(V):
    return (V - 0.85359)/0.0013816

def VtoBar2(V):
    return (V - 0.86237)/0.0014659

# Set filename to be today's date
days = ['MON','TUES','WED','THUR','FRI','SAT','SUN']
months = ['','JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
now = datetime.now()
filename = '/home/pi/TestRigCode/TESTDATA/PRESSURE_{}_{}_{}.csv'.format(days[now.weekday()],now.day,months[now.month])

# Initialise adc hat
adc = ADCPi(0x6A, 0x6B, 14)
adc.set_conversion_mode(1)

# Choose inputs
inputs = [1,2]
labels = ['PT 1','PT 2']

try:
    while True:
        # Read Values
        values = [1,2]
        values_s = ['','']
        
        values[0] = VtoBar1(adc.read_voltage(1))
        values_s[0] = '{:.3f}'.format(values[0]) # Printable form
        
        values[1] = VtoBar2(adc.read_voltage(5))
        values_s[1] = '{:.3f}'.format(values[1]) # Printable form
        
        # Get time
        now = datetime.now()
        secs_since_midnight = (now - now.replace(hour=8,minute=0,second=0,microsecond=0)).total_seconds()
        
        # Write to file
        with open(filename,'a') as file:
            file.write(str(now.time()) + ','
                       + str(secs_since_midnight) + ','
                       + values_s[0] + ','
                       + values_s[1] + ','
                       + labels[0] + ','
                       + labels[1] + '\n')
                   
        sleep(1) # Capture pressure often
        
except Exception as e:
    print("EXCEPTION:\n",e)
    pass



#pressure recorded to /home/pi/TestRigCode/TESTDATA/PRESSURE_<DAY>_<DATE>_<MONTH>.csv
#filename = '/home/pi/TestRigCode/TESTDATA/PRESSURE_{}_{}_{}.csv'.format(days[now.weekday()],now.day,months[now.month])



