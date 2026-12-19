from tkinter import *
from tkinter import ttk
import tkinter.messagebox
import tkinter.filedialog
import csv
import backend

BG = '#F4F7F2'
GREEN = '#247A50'
DARK = '#183B2B'
WHITE = '#FFFFFF'
MUTED = '#718078'


def centerWindow(root, width, height):
    screenwidth = root.winfo_screenwidth()
    screenheight = root.winfo_screenheight()
    x = int((screenwidth - width) / 2)
    y = int((screenheight - height) / 2)
    root.geometry(f'{width}x{height}+{x}+{y}')


def showResult(result):
    # The backend sends back (ok, message, level). The screen only shows it.
    ok, message, level = result
    if level == 'info':
        tkinter.messagebox.showinfo('FoodShare', message)
    elif level == 'warning':
        tkinter.messagebox.showwarning('FoodShare', message)
    elif level == 'error':
        tkinter.messagebox.showerror('FoodShare', message)


def openMainForm(user):
    userID, userName, userRole = user
    root = Tk()
    root.title('FoodShare | Community Food Donations')
    root.configure(bg=BG)
    centerWindow(root, 1180, 720)
    root.minsize(1050, 650)

    sidebar = Frame(root, bg=DARK, width=220)
    sidebar.pack(side=LEFT, fill=Y)
    sidebar.pack_propagate(False)
    Label(sidebar, text='FoodShare', bg=DARK, fg=WHITE, font=('Tahoma', 22, 'bold')).pack(anchor='w', padx=24, pady=(30, 5))
    Label(sidebar, text='COMMUNITY FOOD NETWORK', bg=DARK, fg='#A9C7B5', font=('Tahoma', 8, 'bold')).pack(anchor='w', padx=25, pady=(0, 35))
    Label(sidebar, text='WORKSPACE', bg=DARK, fg='#8FB69E', font=('Tahoma', 8, 'bold')).pack(anchor='w', padx=25, pady=(0, 10))

    content = Frame(root, bg=BG, padx=28, pady=22)
    content.pack(side=LEFT, fill=BOTH, expand=True)
    top = Frame(content, bg=BG)
    top.pack(fill=X)
    Label(top, text='Hello, ' + userName, bg=BG, fg=DARK, font=('Tahoma', 22, 'bold')).pack(side=LEFT)
    Label(top, text=userRole.upper(), bg='#E1EFE5', fg=GREEN, font=('Tahoma', 9, 'bold'), padx=12, pady=7).pack(side=RIGHT)
    Label(content, text='Manage food donations and help reduce food waste.', bg=BG, fg=MUTED,
          font=('Tahoma', 10)).pack(anchor='w', pady=(5, 18))

    stats = Frame(content, bg=BG)
    stats.pack(fill=X, pady=(0, 18))
    def updateStats():
        for widget in stats.winfo_children():
            widget.destroy()
        if userRole == 'Provider':
            rows = backend.getProviderDonations(userID)
            values = [('MY DONATIONS', len(rows)), ('APPROVED', sum(1 for row in rows if row[4] == 'Approved')),
                      ('PENDING REVIEW', sum(1 for row in rows if row[4] == 'Pending'))]
        else:
            values = [('AVAILABLE FOOD', len(backend.getAvailableFood())),
                      ('MY RESERVATIONS', len(backend.getMyReservations(userID)))]
        for title, value in values:
            card = Frame(stats, bg=WHITE, padx=18, pady=13, highlightbackground='#E2EAE3', highlightthickness=1)
            card.pack(side=LEFT, fill=X, expand=True, padx=(0, 12))
            Label(card, text=title, bg=WHITE, fg=MUTED, font=('Tahoma', 8, 'bold')).pack(anchor='w')
            Label(card, text=str(value), bg=WHITE, fg=GREEN, font=('Tahoma', 22, 'bold')).pack(anchor='w', pady=(4, 0))

    form = Frame(content, bg=WHITE, padx=20, pady=17, highlightbackground='#E2EAE3', highlightthickness=1)
    form.pack(fill=X, pady=(0, 16))
    Label(form, text='Donation details' if userRole == 'Provider' else 'Reserve food',
          bg=WHITE, fg=DARK, font=('Tahoma', 14, 'bold')).grid(row=0, column=0, columnspan=6, sticky='w', pady=(0, 12))
    labels = ['Food name', 'Quantity', 'Expiry date (YYYY-MM-DD)']
    entries = []
    for column, label in enumerate(labels):
        Label(form, text=label, bg=WHITE, fg=MUTED, font=('Tahoma', 9, 'bold')).grid(row=1, column=column, sticky='w', padx=(0, 14))
        entry = ttk.Entry(form, width=25)
        entry.grid(row=2, column=column, sticky='ew', padx=(0, 14), ipady=6)
        entries.append(entry)
    foodNameEntry, quantityEntry, expiryEntry = entries
    Label(form, text='For beneficiaries, enter the quantity to reserve in the Quantity field.',
          bg=WHITE, fg=MUTED, font=('Tahoma', 8)).grid(row=3, column=0, columnspan=4, sticky='w', pady=(10, 0))

    table_box = Frame(content, bg=WHITE, padx=15, pady=14, highlightbackground='#E2EAE3', highlightthickness=1)
    table_box.pack(fill=BOTH, expand=True)
    table_title = Frame(table_box, bg=WHITE)
    table_title.pack(fill=X, pady=(0, 10))
    Label(table_title, text='Donation list', bg=WHITE, fg=DARK, font=('Tahoma', 14, 'bold')).pack(side=LEFT)
    Label(table_title, text='Select a row to manage it', bg=WHITE, fg=MUTED, font=('Tahoma', 9)).pack(side=RIGHT)

    if userRole == 'Provider':
        columns = ('foodID', 'foodName', 'quantity', 'expiryDate', 'status')
        headings = ('ID', 'Food name', 'Quantity', 'Expiry date', 'Review status')
        widths = (55, 220, 100, 150, 130)
    else:
        columns = ('foodID', 'foodName', 'quantity', 'expiryDate', 'provider')
        headings = ('ID', 'Food name', 'Available', 'Expiry date', 'Provider')
        widths = (55, 220, 100, 150, 180)
    table_frame = Frame(table_box, bg=WHITE)
    table_frame.pack(fill=BOTH, expand=True)
    scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)
    foodList = ttk.Treeview(table_frame, columns=columns, show='headings', yscrollcommand=scroll_y.set, height=10)
    scroll_y.config(command=foodList.yview)
    scroll_y.pack(side=RIGHT, fill=Y)
    for column, heading, width in zip(columns, headings, widths):
        foodList.heading(column, text=heading)
        foodList.column(column, width=width, anchor='center')
    foodList.pack(fill=BOTH, expand=True)

    def displayButton():
        foodList.delete(*foodList.get_children())
        if userRole == 'Provider':
            result = backend.getProviderDonations(userID)
        else:
            result = backend.getAvailableFood()
        for row in result:
            foodList.insert('', END, values=row)
        updateStats()

    def resetButton():
        for entry in entries:
            entry.delete(0, END)

    def selectedID():
        selected = foodList.selection()
        if len(selected) == 0:
            tkinter.messagebox.showinfo('FoodShare', 'Please select a food item first')
            return None
        return foodList.item(selected[0])['values'][0]

    def addButton():
        result = backend.addDonation(userID, foodNameEntry.get(), quantityEntry.get(), expiryEntry.get())
        if result[0]:
            displayButton()
            resetButton()
        showResult(result)

    def updateButton():
        foodID = selectedID()
        if foodID is None:
            return
        result = backend.updateDonation(userID, foodID, foodNameEntry.get(),
                                        quantityEntry.get(), expiryEntry.get())
        if result[0]:
            displayButton()
        showResult(result)

    def deleteButton():
        foodID = selectedID()
        if foodID is None:
            return
        if tkinter.messagebox.askyesno('FoodShare', 'Delete this donation?'):
            result = backend.deleteDonation(userID, foodID)
            if result[0]:
                displayButton()
                resetButton()
            showResult(result)

    def reserveButton():
        foodID = selectedID()
        if foodID is None:
            return
        result = backend.reserveFood(userID, foodID, quantityEntry.get())
        if result[0]:
            displayButton()
            resetButton()
        showResult(result)

    def reservationsButton():
        tkinter.messagebox.showinfo('My Reservations', backend.getReservationsText(userID))

    def reportButton():
        path = tkinter.filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files', '*.csv')], initialfile='foodshare_donations.csv')
        if path == '':
            return
        result = backend.getProviderDonations(userID)
        with open(path, 'w', newline='', encoding='utf-8-sig') as file:
            writer = csv.writer(file)
            writer.writerow(['Food ID', 'Food Name', 'Quantity', 'Expiry Date', 'Status'])
            writer.writerows(result)
        tkinter.messagebox.showinfo('FoodShare', 'CSV report saved successfully')

    buttons = Frame(sidebar, bg=DARK)
    buttons.pack(fill=X, padx=14)
    if userRole == 'Provider':
        options = [('My donations', displayButton), ('Add donation', addButton), ('Update selected', updateButton),
                   ('Delete selected', deleteButton), ('Export CSV', reportButton)]
    else:
        options = [('Available food', displayButton), ('Reserve selected', reserveButton), ('My reservations', reservationsButton)]
    for title, command in options:
        Button(buttons, text=title, command=command, anchor='w', bg='#28543D', fg=WHITE,
               activebackground=GREEN, activeforeground=WHITE, relief=FLAT, padx=14, pady=11,
               font=('Tahoma', 9, 'bold'), cursor='hand2').pack(fill=X, pady=4)
    Button(sidebar, text='Sign out', command=root.destroy, bg=DARK, fg='#D9E9DE',
           activebackground=DARK, relief=FLAT, anchor='w', padx=26, pady=12,
           font=('Tahoma', 10, 'bold'), cursor='hand2').pack(side=BOTTOM, fill=X, pady=20)
    Button(form, text='Reset fields', command=resetButton, bg='#E8F1EA', fg=GREEN, relief=FLAT,
           font=('Tahoma', 9, 'bold'), cursor='hand2', padx=12, pady=8).grid(row=2, column=3, sticky='w')
    displayButton()
    root.mainloop()
