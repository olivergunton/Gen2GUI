#install customtkinter, matplotlib, numpy, pandas, openpyxl


import customtkinter as ctk
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd

#getting the data from excel
file = pd.read_excel(r'/home/ollie/Desktop/TEMPS_WED_19_MAR_(Test_Data).xlsx')
xdata = file.iloc[13600:,2]
hhexin = file.iloc[13600:,3]
hhexout = file.iloc[13600:,4]
chexin = file.iloc[13600:,5]
chexout = file.iloc[13600:,6]
file2 = pd.read_excel(r'/home/ollie/Desktop/TEMPS_WED_19_MAR_(Test_Data).xlsx', sheet_name = 1)
xdata2 = file2.iloc[:,2]
PT1 = file2.iloc[:,3]
PT2 = file2.iloc[:,4]


#Creating the window
ctk.set_appearance_mode("system")  # Modes: system (default), light, dark
ctk.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green


app = ctk.CTk()
app.title('Gen 2 GUI')
app.geometry('1200x750')


#header
header = ctk.CTkLabel(master=app, text="Gen-2 Data", font=("Arial", 20))
header.place(relx=0.85, rely=0.05, anchor='nw')






#graph 1
fig1, ax1 = plt.subplots()
ax1.plot(xdata, hhexin, label='hhex in', color='blue')
ax1.plot(xdata, hhexout, label='hhex out', color='red')
ax1.plot(xdata, chexin, label='chex in', color='green')
ax1.plot(xdata, chexout, label='chex out', color='orange')
ax1.set_title('Temperatures')
ax1.set_xlabel('Time (s)')
ax1.set_ylabel('Temperature (degrees C)')
ax1.legend()

canvas1 = FigureCanvasTkAgg(fig1, master=app)
canvas1.get_tk_widget().place(relx = 0, rely = 0, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas1.draw()


#graph 2
fig2, ax2 = plt.subplots(figsize=(6, 5))
ax2.plot(xdata2, PT1, label='PT1', color='blue')
ax2.plot(xdata2, PT2, label='PT2', color='red')
ax2.set_title('Pressures')
ax2.set_xlabel('Time (s)')
ax2.set_ylabel('Pressure (bar)')
ax2.legend()

canvas2 = FigureCanvasTkAgg(fig2, master=app)
canvas2.get_tk_widget().place(relx = 0.25, rely = 0, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas2.draw()




xdata2 = np.array(xdata2)
recentx2 = xdata2[-1]
fig5, ax5 = plt.subplots(figsize=(6, 5))
ax5.plot(xdata2, PT1, label='PT1', color='blue')
ax5.plot(xdata2, PT2, label='PT2', color='red')
ax5.set_title('Recent Pressures')
ax5.set_xlabel('Time (s)')
ax5.set_ylabel('Pressure (bar)')
ax5.set_xlim(recentx2 - 240*2, recentx2)
ax5.legend()
canvas5 = FigureCanvasTkAgg(fig5, master=app)
canvas5.get_tk_widget().place(relx = 0.5, rely = 0.5, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas5.draw()












#defining heating power
tempchangeheating = hhexin - hhexout #Kelvin
Cp = 4184 #J per kg per kelvin

#initial zero values wrt instantaneous heating power
selected_option = None
input_value1 = None
input_value2 = None
FlowRate = 0
V = 0
InstHeatingPower = 0*tempchangeheating



#graph 3
fig3, ax3 = plt.subplots(figsize=(6, 5))
ax3.plot(xdata, InstHeatingPower, label='Instantaneous heating power', color='blue')
ax3.set_xlabel('Time (s)')
ax3.legend()

canvas3 = FigureCanvasTkAgg(fig3, master=app)
canvas3.get_tk_widget().place(relx = 0, rely = 0.5, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas3.draw()

#displaying flow rate in the GUI
FR = ctk.CTkLabel(app, text=f"Flow Rate = {FlowRate:.2f} kg/s")
FR.place(relx=0.85, rely=0.65, anchor='nw')

#average heating power
m = 0 #number of cycles
n = 0

#initial zero values wrt average heating power
AvHeatingPower = []
x_avg = []

#updating the graph when the flow rate is changed
def update_graph3():
    global InstHeatingPower, AvHeatingPower, x_avg, xdata
    xdata = np.array(xdata)
    InstHeatingPower = np.array(InstHeatingPower)
    ax3.clear()
    AvHeatingPower = []
    x_avg = []
    ax3.plot(xdata, InstHeatingPower, label='Instantaneous heating power', color='blue')

    for i in range(len(xdata)):
        x_min = xdata[i] - n
        mask = (xdata > x_min) & (xdata <= xdata[i])

        if np.any(mask):
            avg_y = np.mean(InstHeatingPower[mask])
            avg_x = np.mean(xdata[mask])
            AvHeatingPower.append(avg_y)
            x_avg.append(avg_x)

    ax3.plot(x_avg, AvHeatingPower, label='Average heating power', color='red')
    ax3.set_xlabel('Time (s)')
    ax3.set_title('Heating Power')
    ax3.set_ylabel('Heating Power (W)')
    ax3.legend()
    canvas3.draw()







#switch between voltage and flow rate
def submit():
    global selected_option, input_value1, input_value2, FR, InstHeatingPower, FlowRate, V, InstCoolingPower, m, n
    selected_option = option_var.get()
    input_value1 = entry1.get()
    if selected_option == "Voltage":
        FR.destroy()
        V = float(input_value1)
        FlowRate = (1.2071 * V ** 4 - 15.165 * V ** 3 + 46.713 * V ** 2 + 81.54 * V - 167.43) / 60000
        FR = ctk.CTkLabel(app, text=f"Flow Rate: {FlowRate:.6f} kg/s")
        FR.place(relx=0.85, rely=0.65, anchor='nw')
        InstHeatingPower = tempchangeheating * Cp * FlowRate
        InstCoolingPower = tempchangecooling * Cp * FlowRate
    elif selected_option == "Flow Rate":
        FR.destroy()
        FlowRate = float(input_value1) / 60000
        FR = ctk.CTkLabel(app, text=f"Flow Rate: {FlowRate:.6f} kg/s")
        FR.place(relx=0.85, rely=0.65, anchor='nw')
        InstHeatingPower = tempchangeheating * Cp * FlowRate
        InstCoolingPower = tempchangecooling * Cp * FlowRate
    input_value2 = entry2.get()
    m = float(input_value2)
    n = 240*m
    update_graph3()
    update_graph4()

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





#defining cooling power
tempchangecooling = chexout - chexin #Kelvin
InstCoolingPower = 0*tempchangecooling

#graph 4
fig4, ax4 = plt.subplots(figsize=(6, 5))
ax4.plot(xdata, InstCoolingPower, label='Instantaneous cooling power', color='purple')
ax4.set_xlabel('Time (s)')
ax4.legend()

canvas4 = FigureCanvasTkAgg(fig4, master=app)
canvas4.get_tk_widget().place(relx = 0.25, rely = 0.5, relheight = 0.5, relwidth = 0.25, anchor = "nw")
canvas4.draw()


AvCoolingPower = []


def update_graph4():
    global InstCoolingPower, AvCoolingPower, x_avg, xdata
    xdata = np.array(xdata)
    InstCoolingPower = np.array(InstCoolingPower)

    ax4.clear()
    AvCoolingPower = []
    x_avg = []
    ax4.plot(xdata, InstCoolingPower, label='Instantaneous cooling power', color='purple')
    for i in range(len(xdata)):
        x_min = xdata[i] - n
        mask = (xdata > x_min) & (xdata <= xdata[i])

        if np.any(mask):
            avg_y = np.mean(InstCoolingPower[mask])
            avg_x = np.mean(xdata[mask])
            AvCoolingPower.append(avg_y)
            x_avg.append(avg_x)

    ax4.plot(x_avg, AvCoolingPower, label='Average cooling power', color='red')
    ax4.set_xlabel('Time (s)')
    ax4.set_title('Cooling Power')
    ax4.set_ylabel('Cooling Power (W)')
    ax4.legend()
    canvas4.draw()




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

label2 = ctk.CTkLabel(app, text="Enter the desired flow rate:")
label2.place(relx=0.85, rely=0.2, anchor='nw')
entry3 = ctk.CTkEntry(app)
entry3.place(relx=0.85, rely=0.25, anchor='nw')
submit2_btn = ctk.CTkButton(app, text="Submit", command=submit2)
submit2_btn.place(relx=0.85, rely=0.3, anchor='nw')





#####################


#last 5 cycles
cycles = 0
xdatarecent = []
canvasrecent = None

def recentgraph1():
    global cycles, xdatarecent, xdata, hhexin, hhexout, chexin, chexout, canvasrecent
    xdata = np.array(xdata)
    hhexin = np.array(hhexin)
    hhexout = np.array(hhexout)
    chexin = np.array(chexin)
    chexout = np.array(chexout)
    recentx = xdata[-1]
    minx = recentx - 240*cycles
    mask = (xdata > minx) & (xdata <= recentx)
    xdatarecent = xdata[mask]
    fig1a, ax1a = plt.subplots()
    ax1a.plot(xdatarecent, hhexin[mask], label='hhex in', color='blue')
    ax1a.plot(xdatarecent, hhexout[mask], label='hhex out', color='red')
    ax1a.plot(xdatarecent, chexin[mask], label='chex in', color='green')
    ax1a.plot(xdatarecent, chexout[mask], label='chex out', color='orange')
    ax1a.set_title('Temperatures')
    ax1a.set_xlabel('Time (s)')
    ax1a.set_ylabel('Temperature (degrees C)')
    ax1a.legend()
    if canvasrecent is not None:
        canvasrecent.get_tk_widget().destroy()
    canvasrecent = FigureCanvasTkAgg(fig1a, master=app)
    canvasrecent.get_tk_widget().place(relx = 0.5, rely = 0, relheight = 0.5, relwidth = 0.25, anchor = "nw")
    canvasrecent.draw()

def recentgraph2():
    global cycles, xdatarecent, xdata2, PT1, PT2, canvasrecent
    xdata2 = np.array(xdata2)
    PT1 = np.array(PT1)
    PT2 = np.array(PT2)
    recentx = xdata2[-1]
    minx = recentx - 240*cycles
    mask = (xdata2 > minx) & (xdata2 <= recentx)
    xdatarecent = xdata2[mask]
    fig2a, ax2a = plt.subplots()
    ax2a.plot(xdatarecent, PT1[mask], label='PT1', color='blue')
    ax2a.plot(xdatarecent, PT2[mask], label='PT2', color='red')
    ax2a.set_title('Pressures')
    ax2a.set_xlabel('Time (s)')
    ax2a.set_ylabel('Pressures (bar)')
    ax2a.legend()
    if canvasrecent is not None:
        canvasrecent.get_tk_widget().destroy()
    canvasrecent = FigureCanvasTkAgg(fig2a, master=app)
    canvasrecent.get_tk_widget().place(relx = 0.5, rely = 0, relheight = 0.5, relwidth = 0.25, anchor = "nw")
    canvasrecent.draw()

def recentgraph3():
    global cycles, xdatarecent, xdata, InstHeatingPower, canvasrecent, x_avg
    xdata = np.array(xdata)
    InstHeatingPower = np.array(InstHeatingPower)
    recentx = xdata[-1]
    fig3a, ax3a = plt.subplots()
    ax3a.plot(xdata, InstHeatingPower, label='Instantaneous heating power', color='blue')
    ax3a.plot(x_avg, AvHeatingPower, label='Average heating power', color='red')
    ax3a.set_title('Heating Power')
    ax3a.set_xlabel('Time (s)')
    ax3a.set_ylabel('Heating Power (W)')
    ax3a.set_xlim(recentx - 240*cycles, recentx)
    ax3a.legend()
    if canvasrecent is not None:
        canvasrecent.get_tk_widget().destroy()
    canvasrecent = FigureCanvasTkAgg(fig3a, master=app)
    canvasrecent.get_tk_widget().place(relx = 0.5, rely = 0, relheight = 0.5, relwidth = 0.25, anchor = "nw")
    canvasrecent.draw()

def recentgraph4():
    global cycles, xdatarecent, xdata, InstCoolingPower, canvasrecent, x_avg
    xdata = np.array(xdata)
    InstCoolingPower = np.array(InstCoolingPower)
    recentx = xdata[-1]
    fig4a, ax4a = plt.subplots()
    ax4a.plot(xdata, InstCoolingPower, label='Instantaneous cooling power', color='purple')
    ax4a.plot(x_avg, AvCoolingPower, label='Average cooling power', color='red')
    ax4a.set_title('Cooling Power')
    ax4a.set_xlabel('Time (s)')
    ax4a.set_ylabel('Cooling Power (W)')
    ax4a.set_xlim(recentx - 240 * cycles, recentx)
    ax4a.legend()
    if canvasrecent is not None:
        canvasrecent.get_tk_widget().destroy()
    canvasrecent = FigureCanvasTkAgg(fig4a, master=app)
    canvasrecent.get_tk_widget().place(relx = 0.5, rely = 0, relheight = 0.5, relwidth = 0.25, anchor = "nw")
    canvasrecent.draw()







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
                recentgraph1()
            elif selected == "Pressures":
                recentgraph2()
            elif selected == "Heating Power":
                recentgraph3()
            elif selected == "Cooling Power":
                recentgraph4()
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




#on button
cyclesnumber = 0
def switchon():
    global cyclesnumber
    def startprocess():
        global cyclesnumber
        try:
            cyclesnumber = float(cycles2.get())
        except ValueError:
            print('Please enter a valid number for cycles.')
            return
        print(cyclesnumber) #replace with the actual defined turning on procedure
        subwin2.destroy()
        app.deiconify()
    subwin2 = ctk.CTkToplevel(app)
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



OnOff = ctk.CTkButton(app, text = 'On/Off', command = switchon)
OnOff.place(relx = 0.85, rely = 0.1, anchor = 'nw')














app.mainloop()