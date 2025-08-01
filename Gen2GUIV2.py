import customtkinter as ctk
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.animation as ani
import sys




#Creating the window
ctk.set_appearance_mode("system")  # Modes: system (default), light, dark
ctk.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green


app = ctk.CTk()
app.title('Gen 2 GUI')
app.geometry('1200x750')

#header
header = ctk.CTkLabel(master=app, text="Gen-2 Data", font=("Arial", 20))
header.place(relx=0.85, rely=0.05, anchor='nw')




#graphs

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





#initial zero values wrt instantaneous heating power
selected_option = None
input_value1 = None
input_value2 = None
FlowRate = 0
V = 0




#displaying flow rate in the GUI
FR = ctk.CTkLabel(app, text=f"Flow Rate = {FlowRate:.2f} kg/s")
FR.place(relx=0.85, rely=0.65, anchor='nw')

#average heating power
m = 0 #number of cycles
n = 0

#switch between voltage and flow rate
def submit():
    global selected_option, input_value1, input_value2, FR, FlowRate, V, m, n
    selected_option = option_var.get()
    input_value1 = entry1.get()
    if selected_option == "Voltage":
        FR.destroy()
        V = float(input_value1)
        FlowRate = (1.2071 * V ** 4 - 15.165 * V ** 3 + 46.713 * V ** 2 + 81.54 * V - 167.43) / 60000
        FR = ctk.CTkLabel(app, text=f"Flow Rate: {FlowRate:.6f} kg/s")
        FR.place(relx=0.85, rely=0.65, anchor='nw')
    elif selected_option == "Flow Rate":
        FR.destroy()
        FlowRate = float(input_value1) / 60000
        FR = ctk.CTkLabel(app, text=f"Flow Rate: {FlowRate:.6f} kg/s")
        FR.place(relx=0.85, rely=0.65, anchor='nw')
    input_value2 = entry2.get()
    m = float(input_value2)
    n = 240*m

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















#Live Graphs

Cp = 4184

def animate(i):
    global InstHeatingPower, AvHeatingPower, InstCoolingPower, AvCoolingPower, xdata, xdata2, x_avg, hhexin, hhexout, chexin, chexout, PT1, PT2
    file1 = pd.read_excel(r'/home/ollie/Desktop/TEMPS_WED_19_MAR_(Test_Data).xlsx')
    file2 = pd.read_excel(r'/home/ollie/Desktop/TEMPS_WED_19_MAR_(Test_Data).xlsx', sheet_name = 1)
    xdata = file1.iloc[13600:,2]
    hhexin = file1.iloc[13600:,3]
    hhexout = file1.iloc[13600:,4]
    chexin = file1.iloc[13600:,5]
    chexout = file1.iloc[13600:,6]
    xdata = np.array(xdata)
    tempchangeheating = hhexin - hhexout
    tempchangecooling = chexout - chexin
    InstHeatingPower = tempchangeheating * Cp * FlowRate
    InstCoolingPower = tempchangecooling * Cp * FlowRate
    InstHeatingPower = np.array(InstHeatingPower)
    InstCoolingPower = np.array(InstCoolingPower)
    xdata2 = file2.iloc[:,2]
    xdata2 = np.array(xdata2)
    recentx2 = xdata2[-1]
    PT1 = file2.iloc[:,3]
    PT2 = file2.iloc[:,4]
    
    ax1.clear()
    ax1.plot(xdata, hhexin, label='hhex in', color='blue')
    ax1.plot(xdata, hhexout, label='hhex out', color='red')
    ax1.plot(xdata, chexin, label='chex in', color='green')
    ax1.plot(xdata, chexout, label='chex out', color='orange')
    ax1.set_title('Temperatures')
    ax1.set_xlabel('Time (s)')
    ax1.set_ylabel('Temperature (degrees C)')
    ax1.legend()
    canvas1.draw()
        
    x_avg = []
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
    ax3.plot(xdata, InstHeatingPower, label='Instantaneous heating power', color='blue')
    ax3.plot(x_avg, AvHeatingPower, label='Average heating power', color='red')
    ax3.set_xlabel('Time (s)')
    ax3.set_title('Heating Power')
    ax3.set_ylabel('Heating Power (W)')
    ax3.legend()
    canvas3.draw()
        
    ax4.clear()
    ax4.plot(xdata, InstCoolingPower, label='Instantaneous cooling power', color='purple')
    ax4.plot(x_avg, AvCoolingPower, label='Average cooling power', color='red')
    ax4.set_xlabel('Time (s)')
    ax4.set_title('Cooling Power')
    ax4.set_ylabel('Cooling Power (W)')
    ax4.legend()
    canvas4.draw()
    ax2.clear()
    ax2.plot(xdata2, PT1, label='PT1', color='blue')
    ax2.plot(xdata2, PT2, label='PT2', color='red')
    ax2.set_title('Pressures')
    ax2.set_xlabel('Time (s)')
    ax2.set_ylabel('Pressure (bar)')
    ax2.legend()
    canvas2.draw()
    
    ax5.clear()
    ax5.plot(xdata2, PT1, label='PT1', color='blue')
    ax5.plot(xdata2, PT2, label='PT2', color='red')
    ax5.set_title('Recent Pressures')
    ax5.set_xlabel('Time (s)')
    ax5.set_ylabel('Pressure (bar)')
    ax5.set_xlim(recentx2 - 240*2, recentx2)
    ax5.legend()
    canvas5.draw()
    
    if ax == 1:
        ax1a.clear()
        ax1a.plot(xdata, hhexin, label='hhex in', color='blue')
        ax1a.plot(xdata, hhexout, label='hhex out', color='red')
        ax1a.plot(xdata, chexin, label='chex in', color='green')
        ax1a.plot(xdata, chexout, label='chex out', color='orange')
        ax1a.set_title('Temperatures')
        ax1a.set_xlabel('Time (s)')
        ax1a.set_ylabel('Temperature (degrees C)')
        ax1a.set_xlim(recentx - 240*cycles, recentx)
        ax1a.legend()
        canvasrecent.draw()
    elif ax == 2:
        ax2a.clear()
        ax2a.plot(xdata2, PT1, label='PT1', color='blue')
        ax2a.plot(xdata2, PT2, label='PT2', color='red')
        ax2a.set_title('Pressures')
        ax2a.set_xlabel('Time (s)')
        ax2a.set_ylabel('Pressures (bar)')
        ax2a.set_xlim(recentx2 - 240*cycles, recentx2)
        ax2a.legend()
        canvasrecent.draw()
    elif ax == 3:
        ax3a.clear()
        ax3a.plot(xdata, InstHeatingPower, label='Instantaneous heating power', color='blue')
        ax3a.plot(x_avg, AvHeatingPower, label='Average heating power', color='red')
        ax3a.set_title('Heating Power')
        ax3a.set_xlabel('Time (s)')
        ax3a.set_ylabel('Heating Power (W)')
        ax3a.set_xlim(recentx - 240*cycles, recentx)
        ax3a.legend()
        canvasrecent.draw()
    elif ax == 4:
        ax4a.clear()
        ax4a.plot(xdata, InstCoolingPower, label='Instantaneous cooling power', color='purple')
        ax4a.plot(x_avg, AvCoolingPower, label='Average cooling power', color='red')
        ax4a.set_title('Cooling Power')
        ax4a.set_xlabel('Time (s)')
        ax4a.set_ylabel('Cooling Power (W)')
        ax4a.set_xlim(recentx - 240 * cycles, recentx)
        ax4a.legend()
        canvasrecent.draw()
        
        


# voltage from flow rate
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


cycles = 0
canvasrecent = None
ax = 0      #1 = temp, 2 = pressure, 3 = heating power, 4 = cooling power



def recentgraph(axs):
    global canvasrecent, cycles, xdata, xdata2, InstHeatingPower, InstCoolingPower, canvasrecent, x_avg, hhexin, hhexout, chexin, chexout, PT1, PT2, AvHeatingPower, AvCoolingPower, ax, ax1a, ax2a, ax3a, ax4a, recentx, recentx2
    xdata = np.array(xdata)
    xdata2 = np.array(xdata2)
    hhexin = np.array(hhexin)
    hhexout = np.array(hhexout)
    chexin = np.array(chexin)
    chexout = np.array(chexout)
    PT1 = np.array(PT1)
    PT2 = np.array(PT2)
    InstHeatingPower = np.array(InstHeatingPower)
    InstCoolingPower = np.array(InstCoolingPower)
    recentx = xdata[-1]
    recentx2 = xdata2[-1]
    if axs == 1:
        ax = 1
        fig, ax1a = plt.subplots()
        ax1a.plot(xdata, hhexin, label='hhex in', color='blue')
        ax1a.plot(xdata, hhexout, label='hhex out', color='red')
        ax1a.plot(xdata, chexin, label='chex in', color='green')
        ax1a.plot(xdata, chexout, label='chex out', color='orange')
        ax1a.set_title('Temperatures')
        ax1a.set_xlabel('Time (s)')
        ax1a.set_ylabel('Temperature (degrees C)')
        ax1a.set_xlim(recentx - 240*cycles, recentx)
        ax1a.legend()
    elif axs == 2:
        ax = 2
        fig, ax2a = plt.subplots()
        ax2a.plot(xdata2, PT1, label='PT1', color='blue')
        ax2a.plot(xdata2, PT2, label='PT2', color='red')
        ax2a.set_title('Pressures')
        ax2a.set_xlabel('Time (s)')
        ax2a.set_ylabel('Pressures (bar)')
        ax2a.set_xlim(recentx2 - 240*cycles, recentx2)
        ax2a.legend()        
    elif axs == 3:
        ax = 3
        fig, ax3a = plt.subplots()
        ax3a.plot(xdata, InstHeatingPower, label='Instantaneous heating power', color='blue')
        ax3a.plot(x_avg, AvHeatingPower, label='Average heating power', color='red')
        ax3a.set_title('Heating Power')
        ax3a.set_xlabel('Time (s)')
        ax3a.set_ylabel('Heating Power (W)')
        ax3a.set_xlim(recentx - 240*cycles, recentx)
        ax3a.legend()
    elif axs == 4:
        ax = 4
        fig, ax4a = plt.subplots()
        ax4a.plot(xdata, InstCoolingPower, label='Instantaneous cooling power', color='purple')
        ax4a.plot(x_avg, AvCoolingPower, label='Average cooling power', color='red')
        ax4a.set_title('Cooling Power')
        ax4a.set_xlabel('Time (s)')
        ax4a.set_ylabel('Cooling Power (W)')
        ax4a.set_xlim(recentx - 240 * cycles, recentx)
        ax4a.legend()
    if canvasrecent is not None:
        canvasrecent.get_tk_widget().destroy()
        canvasrecent = FigureCanvasTkAgg(fig, master=app)
        canvasrecent.get_tk_widget().place(relx = 0.5, rely = 0.5, relheight = 0.5, relwidth = 0.25, anchor = "nw")
        canvasrecent.draw()
    else:
        canvasrecent = FigureCanvasTkAgg(fig, master=app)
        canvasrecent.get_tk_widget().place(relx = 0.5, rely = 0.5, relheight = 0.5, relwidth = 0.25, anchor = "nw")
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




def appClose():
    sys.exit()
app.protocol('WM_DELETE_WINDOW', appClose)

anim1 = ani.FuncAnimation(fig1, animate, interval = 20000, cache_frame_data=False)
app.mainloop()