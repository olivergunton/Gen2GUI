from system4 import *
import threading
import sys

m=Motor()

HOLD_TIME = 0
FLOW_TIME = 120

FLOW_DUTY_CYCLE = 100 # Use to adjust flow rate, approximately a percentage of 12V

TARGET_PRESSURE = 900
PRESSURE_LOW_LIM = 850 # If below, step to reach pressure

RELEASED_HIGH_LIM = 50 # If above, release again

# End warning is used to signal to keep pressure and keep release functions
# that they should stop keeping because a switch in pressures is approaching
# WARN_TIME must be greater than the time it takes to step or release in the
# functions below (including any time.sleep)
WARN_TIME = 4
END_WARN = False
def endWarning():
    global END_WARN
    END_WARN = False
    time.sleep(HOLD_TIME + FLOW_TIME - WARN_TIME)
    END_WARN = True

# Times the cycle and signals switching the pump on
def timeCycle():
    if HOLD_TIME != 0:
        print("Turn Pump Off")
        #pump.off()
        time.sleep(HOLD_TIME)
        print("Turn Pump On")
        #pump.on(FLOW_DUTY_CYCLE)
    time.sleep(FLOW_TIME)


# Sets and keeps the pressure using more crude stepping on 1
def setPressureKeep1():
    if pt1.readBar() < PRESSURE_LOW_LIM:
        m.step(65000,PSC=35)
        time.sleep(0.2)
    if pt1.readBar() < PRESSURE_LOW_LIM:
        m.step(65000,PSC=35)
        time.sleep(0.2)
    if pt1.readBar() < PRESSURE_LOW_LIM:
        m.step(65000,PSC=35)
        time.sleep(0.2)
    if pt1.readBar() < PRESSURE_LOW_LIM:
        m.step(65000,PSC=35)
        time.sleep(0.2)
    while pt1.readBar() < PRESSURE_LOW_LIM:
        m.step(5000,PSC=50)
        time.sleep(0.2)
        
    while END_WARN is False:
        if pt1.readBar() < PRESSURE_LOW_LIM:
            m.step(1500,PSC=80)
            time.sleep(1)

# Sets and keeps the pressure using more crude stepping on 2
def setPressureKeep2():
    if pt2.readBar() < PRESSURE_LOW_LIM:
        m.step(65000,PSC=35)
        time.sleep(0.2)
    if pt2.readBar() < PRESSURE_LOW_LIM:
        m.step(65000,PSC=35)
        time.sleep(0.2)
    if pt2.readBar() < PRESSURE_LOW_LIM:
        m.step(65000,PSC=35)
        time.sleep(0.2)
    if pt2.readBar() < PRESSURE_LOW_LIM:
        m.step(65000,PSC=35)
        time.sleep(0.2)
    while pt2.readBar() < PRESSURE_LOW_LIM:
        m.step(5000,PSC=50)
        time.sleep(0.2)
        
    while END_WARN is False:
        if pt2.readBar() < PRESSURE_LOW_LIM:
            m.step(1500,PSC=80)
            time.sleep(1)
            
# Releases and keeps released on 1
def releasePressureKeep1():
    prv1.release(2,debug=True)
    
    while END_WARN is False:
        if pt1.readBar() > RELEASED_HIGH_LIM:
            prv1.release(pause=1,debug=True)
            time.sleep(1)
            
# Releases and keeps released on 2
def releasePressureKeep2():
    prv2.release(2,debug=True)

    while END_WARN is False:
        if pt2.readBar() > RELEASED_HIGH_LIM:
            prv2.release(pause=1,debug=True)
            time.sleep(1)

def cycle():
    ''' Runs one cycle. Allows the pump to be off for HOLD_TIME then on for FLOW_TIME.
PVM 1 is pressurised first while PVM2 is released, after HOLD_TIME + FLOW_TIME this is switched.
If only run once, PVM 2 will be at high pressure, ensure this is released with prv2.release()'''
    
    # ---- Start of first half of cycle ----
    
    # Set up warning so that keep functions don't overrun
    endWarner = threading.Thread(target = endWarning)
    endWarner.start()
    
    # Set up timer for cycle
    cycleTimer = threading.Thread(target = timeCycle)
    cycleTimer.start()

    # Set ppvs
    ppv1.disable(debug=True)
    ppv2.enable(debug=True)
    
    # Release 2
    pressureReleaser = threading.Thread(target = releasePressureKeep2)
    pressureReleaser.start()
    
    time.sleep(1)
    
    # Pressurise 1
    pressureSetter = threading.Thread(target = setPressureKeep1)
    pressureSetter.start()

    time.sleep(2)

    # Switch valves
    print("Switching Valves")
    valve1.on()
    valve2.off()
    valve3.off()
    valve4.on()
    
    # Wait for end of cycle time
    
    cycleTimer.join()
    
    # ---- Start of second half of cycle ----
    
    # Set up warning so that keep functions don't overrun
    endWarner = threading.Thread(target = endWarning)
    endWarner.start()
    
    # Set up timer for cycle
    cycleTimer = threading.Thread(target = timeCycle)
    cycleTimer.start()

    # Set ppvs
    ppv2.disable(debug=True)
    ppv1.enable(debug=True)
    
    # Release 1
    pressureReleaser = threading.Thread(target = releasePressureKeep1)
    pressureReleaser.start()
    
    time.sleep(1)
    
    # Pressurise 2
    pressureSetter = threading.Thread(target = setPressureKeep2)
    pressureSetter.start()

    time.sleep(2)

    # Switch valves
    print("Switching Valves")
    valve1.off()
    valve2.on()
    valve3.on()
    valve4.off()
    
    # Wait for end of cycle time
    
    cycleTimer.join()
    
if __name__ == '__main__':
    try:
        cyclesnumber = int(sys.argv[1])
    except (IndexError, ValueError):
        print("error")
        sys.exit(1)
    for x in range(cyclesnumber):
        cycle()