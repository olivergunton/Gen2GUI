#importing necessary packages
import customtkinter as ctk
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.animation as ani
import sys
import subprocess
from datetime import datetime
import csv
import time
import os
import signal
import atexit
import threading
import math

#subprocesses to record temps and pressures to separate csv files
recordingTemp = None
recordingPressure = None
def startRecording():
    global recordingTemp, recordingPressure
    try:
        print("Starting temperature recording...")
        recordingTemp = subprocess.Popen(['python3', '/home/pi/Desktop/TestRigCode/recordtempsV2.py'],start_new_session = True)                 #find filepath to V2 script
        print("recordtemps.py started successfully.")
    except Exception as e:
        print("Failed to start recordtemps.py:", e)

    try:
        print("Starting pressure recording...")
        recordingPressure = subprocess.Popen(['python3', '/home/pi/Desktop/TestRigCode/recordpressuresV2.py'],start_new_session = True)             #find filepath to V2 script
        print("recordpressures.py started successfully.")
    except Exception as e:
        print("Failed to start recordpressures.py:", e)

#Function to start recording temps and pressures
def stopRecording():
    global recordingTemp, recordingPressure
    if recordingTemp is not None:
        os.killpg(os.getpgid(recordingTemp.pid), signal.SIGTERM)
        recordingTemp = None    
    if recordingPressure is not None:
        os.killpg(os.getpgid(recordingPressure.pid), signal.SIGTERM)
        recordingPressure = None
startRecording()



#Creating the GUIwindow
ctk.set_appearance_mode("system")  # Modes: system (default), light, dark
ctk.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green
app = ctk.CTk()
app.title('Gen 2 GUI')
app.geometry('1200x750')

#header
header = ctk.CTkLabel(master=app, text="Gen-2 Data", font=("Arial", 20))
header.place(relx=0.85, rely=0.05, anchor='nw')




#creating the empty graphs

fig1, ax1 = plt.subplots()
canvas1 = FigureCanvasTkAgg(fig1, master=app)
canvas1.get_tk_widget().place(relx = 0, rely = 0, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas1.draw()

fig2, ax2 = plt.subplots(figsize=(6, 5))
canvas2 = FigureCanvasTkAgg(fig2, master=app)
canvas2.get_tk_widget().place(relx = 0.25, rely = 0, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas2.draw()

fig3, ax3 = plt.subplots(figsize=(6, 5))
canvas3 = FigureCanvasTkAgg(fig3, master=app)
canvas3.get_tk_widget().place(relx = 0, rely = 0.5, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas3.draw()

fig4, ax4 = plt.subplots(figsize=(6, 5))
canvas4 = FigureCanvasTkAgg(fig4, master=app)
canvas4.get_tk_widget().place(relx = 0.25, rely = 0.5, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas4.draw()

fig5, ax5 = plt.subplots(figsize=(6, 5))
canvas5 = FigureCanvasTkAgg(fig5, master=app)
canvas5.get_tk_widget().place(relx = 0.5, rely = 0, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas5.draw()

fig6, ax6 = plt.subplots(figsize=(6, 5))
canvas6 = FigureCanvasTkAgg(fig6, master=app)
canvas6.get_tk_widget().place(relx = 0.5, rely = 0.5, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas6.draw()



#initial zero values wrt instantaneous heating power
selected_option = None
input_value1 = None
input_value2 = None
FlowRate = 0
V = 0




#displaying mass flow rate in the GUI
FR = ctk.CTkLabel(app, text=f"Flow Rate = {FlowRate:.2f} kg/s")
FR.place(relx=0.85, rely=0.65, anchor='nw')

#initial zero values wrt average heating and cooling power
m = 0 #number of cycles
n = 0



#following code is to input either the voltage (calibration) or the flow rate, and it works out the mass flow rate
#this is used to calculate heating and cooling powers

#switch between voltage and flow rate
def submit():
    global selected_option, input_value1, input_value2, FR, FlowRate, V, m, n
    selected_option = option_var.get()
    input_value1 = entry1.get()
    if selected_option == "Voltage":
        FR.destroy()
        try:
            V = float(input_value1)
        except ValueError:
            return
        FlowRate = (1.2071 * V ** 4 - 15.165 * V ** 3 + 46.713 * V ** 2 + 81.54 * V - 167.43) / 60000
        FR = ctk.CTkLabel(app, text=f"Flow Rate: {FlowRate:.6f} kg/s")
        FR.place(relx=0.85, rely=0.65, anchor='nw')
    elif selected_option == "Flow Rate":
        FR.destroy()
        try:
            FlowRate = float(input_value1) / 60000
        except ValueError:
            return
        FR = ctk.CTkLabel(app, text=f"Flow Rate: {FlowRate:.6f} kg/s")
        FR.place(relx=0.85, rely=0.65, anchor='nw')
    input_value2 = entry2.get()
    try:
        m = float(input_value2)   #can choose how many cycles to average heating and cooling power over
        n = 240 * m
    except ValueError:
        return
    

option_var = ctk.StringVar(value="option")
label = ctk.CTkLabel(app, text="Choose an option:")
label.place(relx=0.85, rely=0.4, anchor='nw')
radio1 = ctk.CTkRadioButton(app, text="Voltage / V", variable=option_var, value="Voltage")
radio1.place(relx=0.85, rely=0.45, anchor='nw')
radio2 = ctk.CTkRadioButton(app, text="Flow Rate / ml per min", variable=option_var, value="Flow Rate")
radio2.place(relx=0.85, rely=0.5, anchor='nw')
entry1_label = ctk.CTkLabel(app, text="Enter the value:")
entry1_label.place(relx=0.85, rely=0.55, anchor='nw')
entry1 = ctk.CTkEntry(app)
entry1.place(relx=0.85, rely=0.6, anchor='nw')
entry2_label = ctk.CTkLabel(app, text="Enter the number of cycles\nto average over:")
entry2_label.place(relx=0.85, rely=0.7, anchor='nw')
entry2 = ctk.CTkEntry(app)
entry2.place(relx=0.85, rely=0.75, anchor='nw')
submit_btn = ctk.CTkButton(app, text="Submit", command=submit)
submit_btn.place(relx=0.85, rely=0.8, anchor='nw')





#round to sig figs function for recording heating and cooling powers
def roundtosf(x, sf):
    if x == 0:
        return
    else:
        return round(x, sf - int(math.floor(math.log10(abs(x))))-1)



#Live Graphs

#file name and path
days = ['MON','TUES','WED','THUR','FRI','SAT','SUN']
months = ['','JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC']
now = datetime.now()
file1 = '/home/pi/TestRigCode/TESTDATA/TEMPS_{}_{}_{}.csv'.format(days[now.weekday()],now.day,months[now.month])
file2 = '/home/pi/TestRigCode/TESTDATA/PRESSURE_{}_{}_{}.csv'.format(days[now.weekday()],now.day,months[now.month])
powerfile = '/home/pi/TestRigCode/TESTDATA/POWER_{}_{}_{}.csv'.format(days[now.weekday()],now.day,months[now.month])


while not (os.path.exists(file1) and os.path.exists(file2)):
    time.sleep(0.5) #nothing happens until file exists




# Initialize global variables for data

xdata = np.array([])
TC0 = np.array([])
TC1 = np.array([])
TC2 = np.array([])
TC3 = np.array([])
TCs = []   #thermocouple names
xdata2 = np.array([])
PT1 = np.array([])
PT2 = np.array([])

#these track where the csv file has been read up to so far (initially 0)
last_pos_file1 = 0
last_pos_file2 = 0

#for logging heating and cooling powers
lastloggedindex = 0

#water heat capacity
Cp = 4184
#live graphs
def animate(i):   
    global InstHeatingPower, AvHeatingPower, InstCoolingPower, AvCoolingPower, xdata, xdata2, x_avg, TC0, TC1, TC2, TC3, PT1, PT2, TCs, index1, index2
    global last_pos_file1, last_pos_file2, lastloggedindex
    newxdata = []
    newTC0 = []
    newTC1 = []
    newTC2 = []
    newTC3 = []
    with open(file1, 'r') as f1:
        f1.seek(last_pos_file1)              #only new lines are read to improve efficiency
        reader1 = csv.reader((line.replace('\x00','') for line in f1))
        for row in reader1:
            try:
                newxdata.append(float(row[1]) if row[1] else None)
                newTC0.append(float(row[2]) if row[2] else None)
                newTC1.append(float(row[3]) if row[3] else None)
                newTC2.append(float(row[4]) if row[4] else None)
                newTC3.append(float(row[5]) if row[5] else None)
                TCs = row[6:10]
            except Exception as e:
                print(f"Skipping line due to error: {e}")
                continue
        last_pos_file1 = f1.tell()
    if newxdata:
        xdata = np.concatenate([xdata, np.array([float(x) if x is not None else np.nan for x in newxdata])])
        TC0 = np.concatenate([TC0, np.array([float(x) if x is not None else np.nan for x in newTC0])])
        TC1 = np.concatenate([TC1, np.array([float(x) if x is not None else np.nan for x in newTC1])])
        TC2 = np.concatenate([TC2, np.array([float(x) if x is not None else np.nan for x in newTC2])])
        TC3 = np.concatenate([TC3, np.array([float(x) if x is not None else np.nan for x in newTC3])])    
    
    newxdata2 = []
    newPT1 = []
    newPT2 = []
    with open(file2, 'r') as f2:
        f2.seek(last_pos_file2)
        reader2 = csv.reader((line.replace('\x00','') for line in f2))
        for row in reader2:
            try:
                newxdata2.append(float(row[1]) if row[1] else None)
                newPT1.append(float(row[2]) if row[2] else None)
                newPT2.append(float(row[3]) if row[3] else None)
            except Exception as e:
                print(f"Skipping line due to error: {e}")
                continue
        last_pos_file2 = f2.tell()
    if newxdata2:
        xdata2 = np.concatenate([xdata2, np.array([float(x) if x is not None else np.nan for x in newxdata2])])
        PT1 = np.concatenate([PT1, np.array([float(x) if x is not None else np.nan for x in newPT1])])
        PT2 = np.concatenate([PT2, np.array([float(x) if x is not None else np.nan for x in newPT2])])

    def clean_and_interpolate(arr):    #interpolating absent values
        if np.isnan(arr).any() and not np.isnan(arr).all():
            valid = np.flatnonzero(~np.isnan(arr))
            invalid = np.flatnonzero(np.isnan(arr))
            arr[invalid] = np.interp(invalid, valid, arr[valid])
        else:
            arr = np.nan_to_num(arr, nan=0.0)
        return arr


    xdata = clean_and_interpolate(xdata)
    TC0 = clean_and_interpolate(TC0)
    TC1 = clean_and_interpolate(TC1)
    TC2 = clean_and_interpolate(TC2)
    TC3 = clean_and_interpolate(TC3)
    xdata2 = clean_and_interpolate(xdata2)
    PT1 = clean_and_interpolate(PT1)
    PT2 = clean_and_interpolate(PT2)

    recentx = xdata[-1]   #to be used for graphs of recent data
    recentx2 = xdata2[-1]
    
    tempchangeheating = TC0 - TC1
    tempchangecooling = TC3 - TC2
    InstHeatingPower = tempchangeheating * Cp * FlowRate
    InstCoolingPower = tempchangecooling * Cp * FlowRate
    
    ax1.clear()
    ax1.plot(xdata, TC0, label=TCs[0], color='blue')
    ax1.plot(xdata, TC1, label=TCs[1], color='red')
    ax1.plot(xdata, TC2, label=TCs[2], color='green')
    ax1.plot(xdata, TC3, label=TCs[3], color='orange')
    ax1.set_title('Temperatures')
    ax1.set_xlabel('Time (s)')
    ax1.set_ylabel('Temperature (degrees C)')
    ax1.set_xlim(xdata[index1], recentx)
    ax1.legend()
    fig1.subplots_adjust(left=0.2,right=0.95,top=0.9,bottom=0.2)
    canvas1.draw()
        
    x_avg = []            #average heating and cooling powers
    AvHeatingPower = []
    AvCoolingPower = []
    for i in range(len(xdata)):
        x_min = xdata[i] - n
        mask = (xdata > x_min) & (xdata <= xdata[i])

        if np.any(mask):
            avg_yH = np.mean(InstHeatingPower[mask])
            avg_yC = np.mean(InstCoolingPower[mask])
            avg_x = np.mean(xdata[mask])
            AvHeatingPower.append(avg_yH)
            AvCoolingPower.append(avg_yC)
            x_avg.append(avg_x)
    ax3.clear()
    if len(xdata) == len(InstHeatingPower) and len(xdata) > 0 and len(x_avg) == len(AvHeatingPower) and len(x_avg) > 0:
        ax3.plot(xdata, InstHeatingPower, label='Instantaneous heating power', color='blue')
        ax3.plot(x_avg, AvHeatingPower, label='Average heating power', color='red')
        ax3.set_xlabel('Time (s)')
        ax3.set_title('Heating Power')
        ax3.set_ylabel('Heating Power (W)')
        ax3.set_xlim(xdata[index1], recentx)
        ax3.legend()
        fig3.subplots_adjust(left=0.2,right=0.95,top=0.9,bottom=0.2)
        canvas3.draw()
        
    ax4.clear()
    if len(xdata) == len(InstCoolingPower) and len(xdata) > 0 and len(x_avg) == len(AvCoolingPower) and len(x_avg) > 0:
        ax4.plot(xdata, InstCoolingPower, label='Instantaneous cooling power', color='purple')
        ax4.plot(x_avg, AvCoolingPower, label='Average cooling power', color='red')
        ax4.set_xlabel('Time (s)')
        ax4.set_title('Cooling Power')
        ax4.set_ylabel('Cooling Power (W)')
        ax4.set_xlim(xdata[index1], recentx)
        ax4.legend()
        fig4.subplots_adjust(left=0.2,right=0.95,top=0.9,bottom=0.2)
        canvas4.draw()
    ax2.clear()
    ax2.plot(xdata2, PT1, label='PT1', color='blue')
    ax2.plot(xdata2, PT2, label='PT2', color='red')
    ax2.set_title('Pressures')
    ax2.set_xlabel('Time (s)')
    ax2.set_ylabel('Pressure (bar)')
    ax2.set_xlim(xdata2[index2], recentx2)
    ax2.legend()
    fig2.subplots_adjust(left=0.2,right=0.95,top=0.9,bottom=0.2)
    canvas2.draw()
    
    ax5.clear()
    ax5.plot(xdata2, PT1, label='PT1', color='blue')
    ax5.plot(xdata2, PT2, label='PT2', color='red')
    ax5.set_title('Recent Pressures')
    ax5.set_xlabel('Time (s)')
    ax5.set_ylabel('Pressure (bar)')
    if recentx2 >= (xdata2[0] + 240*2):
        ax5.set_xlim(recentx2 - 240*2, recentx2)
    ax5.legend()
    fig5.subplots_adjust(left=0.2,right=0.95,top=0.9,bottom=0.2)
    canvas5.draw()
    
    if ax == 1:
        ax6.clear()
        ax6.plot(xdata, TC0, label=TCs[0], color='blue')
        ax6.plot(xdata, TC1, label=TCs[1], color='red')
        ax6.plot(xdata, TC2, label=TCs[2], color='green')
        ax6.plot(xdata, TC3, label=TCs[3], color='orange')
        ax6.set_title('Temperatures')
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Temperature (degrees C)')
        ax6.set_xlim(recentx - 240*cycles, recentx)
        ax6.legend()
        fig6.subplots_adjust(left=0.2,right=0.95,top=0.9,bottom=0.2)
        canvas6.draw()
    elif ax == 2:
        ax6.clear()
        ax6.plot(xdata2, PT1, label='PT1', color='blue')
        ax6.plot(xdata2, PT2, label='PT2', color='red')
        ax6.set_title('Pressures')
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Pressures (bar)')
        ax6.set_xlim(recentx2 - 240*cycles, recentx2)
        ax6.legend()
        fig6.subplots_adjust(left=0.2,right=0.95,top=0.9,bottom=0.2)
        canvas6.draw()
    elif ax == 3:
        ax6.clear()
        ax6.plot(xdata, InstHeatingPower, label='Instantaneous heating power', color='blue')
        ax6.plot(x_avg, AvHeatingPower, label='Average heating power', color='red')
        ax6.set_title('Heating Power')
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Heating Power (W)')
        ax6.set_xlim(recentx - 240*cycles, recentx)
        ax6.legend()
        fig6.subplots_adjust(left=0.2,right=0.95,top=0.9,bottom=0.2)
        canvas6.draw()
    elif ax == 4:
        ax6.clear()
        ax6.plot(xdata, InstCoolingPower, label='Instantaneous cooling power', color='purple')
        ax6.plot(x_avg, AvCoolingPower, label='Average cooling power', color='red')
        ax6.set_title('Cooling Power')
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Cooling Power (W)')
        ax6.set_xlim(recentx - 240 * cycles, recentx)
        ax6.legend()
        fig6.subplots_adjust(left=0.2,right=0.95,top=0.9,bottom=0.2)
        canvas6.draw()
    
    #logging cooling and heating powers
    if len(xdata) > lastloggedindex:   #only new values taken for each animate function
        if FlowRate != 0: #doesnt plot for FlowRate = 0 (not yet inputted)
            timestamp = datetime.now().time()
            with open(powerfile, mode='a', newline='') as f3:
                writer = csv.writer(f3)
                for i in range(lastloggedindex, len(xdata)):
                    writer.writerow([
                        str(timestamp),
                        xdata[i],
                        roundtosf(InstHeatingPower[i],5),
                        roundtosf(InstCoolingPower[i],5),
                        roundtosf(FlowRate,5),
                        'InstHeatingPower',
                        'InstCoolingPower',
                        'FlowRate',
                    ])
            lastloggedindex = len(xdata)        
        

#button to reset graphs from now
#when pressed a second time, it shows all data
index1 = 0
index2 = 0
alldataorsomedata = 0
def resetgraphs():
    global index1, index2, alldataorsomedata
    if alldataorsomedata == 0:
        index1 = len(xdata)
        index2 = len(xdata2)
        resetbutton.configure(text="Show all data")
        alldataorsomedata = 1
    elif alldataorsomedata == 1:
        index1 = 0
        index2 = 0
        resetbutton.configure(text="Reset graphs from now")
        alldataorsomedata = 0
resetbutton = ctk.CTkButton(app, text="Reset graphs from now", command=resetgraphs)
resetbutton.place(relx=0.85, rely=0.85, anchor='nw') 
        
        
        


#button to get the required voltage for a given flow rate (calibration)
RequiredVoltage = 0
input_value3 = None
entry3_label = ctk.CTkLabel(app, text = '')
entry3_label.place(relx=0.85, rely=0.35, anchor='nw')
F = 0


def submit2():
    global RequiredVoltage, input_value3, entry3_label, F
    input_value3 = entry3.get()
    F = float(input_value3)
    RequiredVoltage = 7*10**-10*F**4 + 4*10**-8*F**3 - 7*10**-5*F**2 + 0.0174*F + 1.0656
    entry3_label.destroy()
    entry3_label = ctk.CTkLabel(app, text=f"Voltage: {RequiredVoltage:.6f} V")
    entry3_label.place(relx=0.85, rely=0.35, anchor='nw')

label2 = ctk.CTkLabel(app, text="Enter the desired flow rate\n(ml/min):")
label2.place(relx=0.85, rely=0.2, anchor='nw')
entry3 = ctk.CTkEntry(app)
entry3.place(relx=0.85, rely=0.25, anchor='nw')
submit2_btn = ctk.CTkButton(app, text="Submit", command=submit2)
submit2_btn.place(relx=0.85, rely=0.3, anchor='nw')



#Can choose a graph and a number of cycles n, and a graph is created which shows only the
#most recent n cycles from that graph

cycles = 0
ax = 0      #1 = temp, 2 = pressure, 3 = heating power, 4 = cooling power

def recentgraph(axs):
    global canvas6, cycles, xdata, xdata2, InstHeatingPower, InstCoolingPower, x_avg, TC0, TC1, TC2, TC3, PT1, PT2, AvHeatingPower, AvCoolingPower, ax, ax1a, ax2a, ax3a, ax4a, recentx, recentx2
    xdata = np.array(xdata)
    xdata2 = np.array(xdata2)
    TC0 = np.array(TC0)
    TC1 = np.array(TC1)
    TC2 = np.array(TC2)
    TC3 = np.array(TC3)
    PT1 = np.array(PT1)
    PT2 = np.array(PT2)
    InstHeatingPower = np.array(InstHeatingPower)
    InstCoolingPower = np.array(InstCoolingPower)
    recentx = xdata[-1]
    recentx2 = xdata2[-1]
    if axs == 1:
        ax = 1
        ax6.plot(xdata, TC0, label=TCs[0], color='blue')
        ax6.plot(xdata, TC1, label=TCs[1], color='red')
        ax6.plot(xdata, TC2, label=TCs[2], color='green')
        ax6.plot(xdata, TC3, label=TCs[3], color='orange')
        ax6.set_title('Temperatures')
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Temperature (degrees C)')
        ax6.set_xlim(recentx - 240*cycles, recentx)
        ax6.legend()
    elif axs == 2:
        ax = 2
        ax6.plot(xdata2, PT1, label='PT1', color='blue')
        ax6.plot(xdata2, PT2, label='PT2', color='red')
        ax6.set_title('Pressures')
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Pressures (bar)')
        ax6.set_xlim(recentx2 - 240*cycles, recentx2)
        ax6.legend()        
    elif axs == 3:
        ax = 3
        ax6.plot(xdata, InstHeatingPower, label='Instantaneous heating power', color='blue')
        ax6.plot(x_avg, AvHeatingPower, label='Average heating power', color='red')
        ax6.set_title('Heating Power')
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Heating Power (W)')
        ax6.set_xlim(recentx - 240*cycles, recentx)
        ax6.legend()
    elif axs == 4:
        ax = 4
        ax6.plot(xdata, InstCoolingPower, label='Instantaneous cooling power', color='purple')
        ax6.plot(x_avg, AvCoolingPower, label='Average cooling power', color='red')
        ax6.set_title('Cooling Power')
        ax6.set_xlabel('Time (s)')
        ax6.set_ylabel('Cooling Power (W)')
        ax6.set_xlim(recentx - 240 * cycles, recentx)
        ax6.legend()
        canvas6 = FigureCanvasTkAgg(fig6, master=app)
        canvas6.get_tk_widget().place(relx = 0.5, rely = 0.5, relheight = 0.5, relwidth = 0.25, anchor = "nw")
        canvas6.draw()

#subwindow to pick the graph and the number of cycles required
def recentcyclewindow():
    global cycles
    def pickgraph():
        global cycles
        try:
            cycles = float(cycleschoice.get())
        except ValueError:
            print("Please enter a valid number for cycles.")
            return
        selected = c.get()
        if selected:
            if selected == "Temperatures":
                recentgraph(1)
            elif selected == "Pressures":
                recentgraph(2)
            elif selected == "Heating Power":
                recentgraph(3)
            elif selected == "Cooling Power":
                recentgraph(4)
            subwin1.destroy()
            app.deiconify()

    subwin1 = ctk.CTkToplevel(app)
    subwin1.title("Pick graph")
    subwin1.geometry("400x300")
    var = ctk.StringVar()
    choices = ["Temperatures", "Pressures",'Heating Power','Cooling Power']

    choice = ctk.CTkLabel(subwin1, text="Select number of cycles and graph:")
    choice.place(relx=0.5, rely=0.1, anchor=ctk.CENTER)
    cycleschoice = ctk.CTkEntry(subwin1)
    cycleschoice.place(relx=0.5, rely=0.3, anchor=ctk.CENTER)

    c = ctk.CTkComboBox(subwin1, values=choices)
    c.place(relx=0.5, rely=0.6, anchor=ctk.CENTER)
    c.set('Temperatures')
    btn = ctk.CTkButton(subwin1, text="Submit", command=pickgraph)
    btn.place(relx=0.5, rely=0.9, anchor=ctk.CENTER)
    app.withdraw()
    def subwin1close():
        app.deiconify()
        subwin1.destroy()
    subwin1.protocol('WM_DELETE_WINDOW', subwin1close)


recentgraphbutton = ctk.CTkButton(app, text="Last n Cycles", command=recentcyclewindow)
recentgraphbutton.place(relx=0.85, rely=0.9, anchor='nw')



#on/off button (when turning on, input number of cycles wanted)
cyclesnumber = 0
onoroff = 0        #0 = off, 1 = on
HexCycle = None
processversion = 0 #to stop endprocess being called from an old runtimer
def switchonoroff():
    global cyclesnumber, onoroff, onorofflabel, HexCycle, processversion
    
    if onoroff == 0:
        def startprocess():
            global cyclesnumber, onoroff, onorofflabel, HexCycle, processversion
            try:
                cyclesnumber = int(cycles2.get())
            except ValueError:
                print('Please enter a valid number for cycles.')
                return
            subwin2.destroy()
            app.deiconify()
            onoroff = 1
            onorofflabel.configure(text='System is on')
            HexCycle = subprocess.Popen(['python3', 'HEXCycleV3Updated.py', str(int(cyclesnumber))],cwd='/home/pi/Desktop/TestRigCodeNew/',start_new_session = True, preexec_fn=os.setsid) #find correct filepath
            currentversion = processversion
            threading.Thread(target=runtimer, args=(currentversion,), daemon=True).start()
            #when turned on, a runtimer starts in a separate thread that ends the process after n cycles
                                    
        subwin2 = ctk.CTkToplevel(app)  #subwindow to turn on and enter number of cycles n wanted
        subwin2.title('Number of cycles')
        subwin2.geometry('400x300')
        lbl = ctk.CTkLabel(subwin2, text = 'How many cycles do you want to carry out?')
        lbl.place(relx = 0.5, rely = 0.25, anchor = ctk.CENTER)
        cycles2 = ctk.CTkEntry(subwin2)
        cycles2.place(relx=0.5,rely=0.5,anchor = ctk.CENTER)
        submit=ctk.CTkButton(subwin2, text = 'submit', command= startprocess)
        submit.place(relx=0.5,rely=0.75,anchor = ctk.CENTER)
        app.withdraw()
        def subwin2close():
            app.deiconify()
            subwin2.destroy()
        subwin2.protocol('WM_DELETE_WINDOW', subwin2close)
    elif onoroff == 1:
        def stopprocess():                   
            global onoroff, onorofflabel           
            endprocess()
            subwin3.destroy()
            app.deiconify()
            
            
        subwin3 = ctk.CTkToplevel(app)   #subwindow to turn off
        subwin3.title('Number of cycles')
        subwin3.geometry('400x300')
        submit=ctk.CTkButton(subwin3, text = 'Are you sure you want to turn off the system?', command= stopprocess)
        submit.place(relx=0.5,rely=0.5,anchor = ctk.CENTER)
        app.withdraw()
        def subwin3close():
            app.deiconify()
            subwin3.destroy()
        subwin3.protocol('WM_DELETE_WINDOW', subwin3close)


    

def runtimer(myversion):   #runtimer to turn off after n cycles have run
    global cyclesnumber, processversion
    runtime = 240*cyclesnumber
    time.sleep(runtime)
    if processversion == myversion: #prevents an old runtimer turning off a new process
        endprocess()


onorofflabel = ctk.CTkLabel(app,text='System is off') #on/off button
onorofflabel.place(relx=0.85,rely=0.15,anchor = 'nw')

OnOff = ctk.CTkButton(app, text = 'On/Off', command = switchonoroff)
OnOff.place(relx = 0.85, rely = 0.1, anchor = 'nw')

process_lock = threading.Lock()   #prevents endprocess() being called twice
def endprocess():    #process to turn off system, this MUST RUN REGARDLESS OF HOW PROCESS IS TURNED OFF
    global onoroff, HexCycle, processversion
    with process_lock:
        if onoroff == 0:
            return 
        if HexCycle is not None:
            try:
                os.killpg(os.getpgid(HexCycle.pid), signal.SIGTERM)    #end hexcyclev3 subprocess
            except ProcessLookupError:
                pass
            HexCycle = None  
        try:
            HexCycle = subprocess.Popen(['python3', 'HEXCycleV3PressureRelease.py'],cwd='/home/pi/Desktop/TestRigCodeNew/',start_new_session = True, preexec_fn=os.setsid) #find correct filepath
            #Hexcyclev3 with prv1.release(6) and prv2.release(6)
            time.sleep(6)
            os.killpg(os.getpgid(HexCycle.pid), signal.SIGTERM)    #end hexcyclev3 subprocess
        except Exception as e:
            print(f"Error in cleanup: {e}")
        HexCycle = None
        onoroff = 0
        onorofflabel.configure(text='System is off')
        processversion = processversion + 1


#ensuring closing the GUI stops the recording and turns the system off
def appClose():   
    global onoroff
    stopRecording()
    if onoroff == 1:
        endprocess()
    sys.exit()
    
app.protocol('WM_DELETE_WINDOW', appClose)


#attempt to make system turn off when the process is turned off in any way (doesnt work)
def cleanup_on_exit(signum=None, frame=None):                  #doesnt work
    print("Exiting... Cleaning up subprocesses.")
    stopRecording()
    endprocess()
    sys.exit(0)

signal.signal(signal.SIGINT, cleanup_on_exit)   # Ctrl+C
signal.signal(signal.SIGTERM, cleanup_on_exit)  # Kill command
atexit.register(cleanup_on_exit)  



#calling the animation function to show live graphs
anim1 = ani.FuncAnimation(fig1, animate, interval = 10000, cache_frame_data=False)    #10000 means 10 second intervals in graph updating (milliseconds)
#creating the GUI
app.mainloop()



#Areas to work on:

#Still can be slow with lots of data points - see if efficiency of matplotlib can be improved
#Alternatively, look at more efficient packages for live graph plotting

#Multiple clicking of buttons can open multiple subwindows (potential errors)

#Need to run endprocess() if process is turned off from the IDE





#updated august 1st
