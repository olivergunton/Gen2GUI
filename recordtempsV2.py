## Good to be run from command line so thonny can be used for control of system
## cd Adam_scripts/
## python3 recordtemps.py
## Use Ctrl-C on terminal to stop, pressing x on graph will not work
print("RECORD TEMPERATURES")
print("Press ctrl-C to terminate at any point")
print("Or close the terminal window")

from time import sleep
from datetime import datetime
from daqhats import mcc134, HatIDs, HatError, TcTypes
from daqhats_utils import select_hat_device, tc_type_to_string
import customtkinter as ctk

# Initialize the GUI
ctk.set_appearance_mode("system")  # Modes: system (default), light, dark
ctk.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green
app = ctk.CTk()
app.title('Label each thermocouple')
app.geometry('600x300')

labels = ['','','','']
TCs = [0, 1, 2, 3]

# Create label and entry widgets for TC labels
entries = []
for i in range(4):
    ctk.CTkLabel(app, text=f"TC {i} label:").grid(row=i, column=0, padx=10, pady=5, sticky="w")
    entry = ctk.CTkEntry(app)
    entry.grid(row=i, column=1, padx=10, pady=5)
    entries.append(entry)

# Function to collect labels from entries and close the input GUI
def collect_labels():
    global labels
    
    for i, entry in enumerate(entries):
        label_text = entry.get().strip()
        labels[i] = f"{i} - {label_text}"
        
    app.destroy()  # Exit the GUI mainloop and continue the script
submit_btn = ctk.CTkButton(app, text="Submit labels", command=collect_labels)
submit_btn.grid(row=4, column=0, columnspan=2, pady=15)

def appClose():
    global labels
    labels = ['0 - 0', '1 - 1', '2 - 2', '3 - 3']
    app.destroy()

app.protocol('WM_DELETE_WINDOW', appClose)

app.mainloop()  # Wait here until labels are submitted via GUI

# After GUI closes, proceed with the rest of the script

# Set filename to be today's date
days = ['MON','TUES','WED','THUR','FRI','SAT','SUN']
months = ['','JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
now = datetime.now()
filename = '/home/pi/TestRigCode/TESTDATA/TEMPS_{}_{}_{}.csv'.format(days[now.weekday()],now.day,months[now.month])

# Initialise thermocouple board MCC 134
address = select_hat_device(HatIDs.MCC_134)
hat = mcc134(address)

tc_type = TcTypes.TYPE_K

for TC in TCs:
    hat.tc_type_write(TC, tc_type)

# Show temp on LCD (optional)
LCD_ON = False
if LCD_ON:
    import RPi_I2C_LCD_driver
    display = RPi_I2C_LCD_driver.lcd()
    display.lcd_clear()
    display.line1("      BAROCAL")

try:
    while True:
        # Read Values
        values = [0,1,2,3]
        values_s = ['','','','']
        
        for TC in TCs:
            values[TC] = hat.t_in_read(TC)
            values_s[TC] = '{:.3f}'.format(values[TC]) # Printable form
        
        # Get time
        now = datetime.now()
        secs_since_midnight = (now - now.replace(hour=8,minute=0,second=0,microsecond=0)).total_seconds()
        
        # Write to file
        with open(filename,'a') as file:
            file.write(str(now.time()) + ','
                       + str(secs_since_midnight) + ','
                       + values_s[0] + ','
                       + values_s[1] + ','
                       + values_s[2] + ','
                       + values_s[3] + ','
                       + labels[0] + ','
                       + labels[1] + ','
                       + labels[2] + ','
                       + labels[3] + '\n')
        
        if LCD_ON:
            display.line3("Current Temp: "+value_s)
            
        sleep(0.4)  # Capture temperature regularly
        
except Exception as e:
    print("EXCEPTION:\n",e)
    if LCD_ON:
        display.lcd_clear()
    pass


#updated july 25th