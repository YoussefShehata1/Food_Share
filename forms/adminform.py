from tkinter import *
from tkinter import ttk
import tkinter.messagebox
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


def openAdminForm(user):
    adminID, adminName, adminRole = user
    root = Tk()
    root.title('FoodShare | Admin Dashboard')
    root.configure(bg=BG)
    centerWindow(root, 1200, 730)
    root.minsize(1050, 650)

    sidebar = Frame(root, bg=DARK, width=225)
    sidebar.pack(side=LEFT, fill=Y)
    sidebar.pack_propagate(False)
    Label(sidebar, text='FoodShare', bg=DARK, fg=WHITE, font=('Tahoma', 22, 'bold')).pack(anchor='w', padx=24, pady=(30, 4))
    Label(sidebar, text='ADMINISTRATION', bg=DARK, fg='#A9C7B5', font=('Tahoma', 8, 'bold')).pack(anchor='w', padx=25, pady=(0, 35))
    Label(sidebar, text='MANAGE', bg=DARK, fg='#8FB69E', font=('Tahoma', 8, 'bold')).pack(anchor='w', padx=25, pady=(0, 10))

    content = Frame(root, bg=BG, padx=28, pady=22)
    content.pack(side=LEFT, fill=BOTH, expand=True)
    header = Frame(content, bg=BG)
    header.pack(fill=X)
    Label(header, text='Admin dashboard', bg=BG, fg=DARK, font=('Tahoma', 23, 'bold')).pack(side=LEFT)
    Label(header, text='ADMIN', bg='#E1EFE5', fg=GREEN, font=('Tahoma', 9, 'bold'), padx=12, pady=7).pack(side=RIGHT)
    Label(content, text='Welcome, ' + adminName + '. Review activity and manage the platform.',
          bg=BG, fg=MUTED, font=('Tahoma', 10)).pack(anchor='w', pady=(5, 17))

    stats_frame = Frame(content, bg=BG)
    stats_frame.pack(fill=X, pady=(0, 18))
    def showStatistics():
        for widget in stats_frame.winfo_children():
            widget.destroy()
        names = ['TOTAL USERS', 'PROVIDERS', 'BENEFICIARIES', 'DONATIONS', 'PENDING REVIEW']
        values = backend.getStatistics()
        for name, value in zip(names, values):
            card = Frame(stats_frame, bg=WHITE, padx=13, pady=13, highlightbackground='#E2EAE3', highlightthickness=1)
            card.pack(side=LEFT, fill=X, expand=True, padx=(0, 8))
            Label(card, text=name, bg=WHITE, fg=MUTED, font=('Tahoma', 8, 'bold')).pack(anchor='w')
            Label(card, text=str(value), bg=WHITE, fg=GREEN, font=('Tahoma', 21, 'bold')).pack(anchor='w', pady=(5, 0))

    table_box = Frame(content, bg=WHITE, padx=16, pady=15, highlightbackground='#E2EAE3', highlightthickness=1)
    table_box.pack(fill=BOTH, expand=True)
    title_bar = Frame(table_box, bg=WHITE)
    title_bar.pack(fill=X, pady=(0, 12))
    pageTitle = Label(title_bar, text='All donations', bg=WHITE, fg=DARK, font=('Tahoma', 15, 'bold'))
    pageTitle.pack(side=LEFT)
    infoLabel = Label(title_bar, text='Review and manage platform records', bg=WHITE, fg=MUTED, font=('Tahoma', 9))
    infoLabel.pack(side=RIGHT)

    table_frame = Frame(table_box, bg=WHITE)
    table_frame.pack(fill=BOTH, expand=True)
    scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)
    dataList = ttk.Treeview(table_frame, show='headings', yscrollcommand=scroll_y.set, height=13)
    scroll_y.config(command=dataList.yview)
    scroll_y.pack(side=RIGHT, fill=Y)
    dataList.pack(fill=BOTH, expand=True)

    currentPage = 'Donations'

    def setTable(columns, headings, widths):
        dataList.delete(*dataList.get_children())
        dataList['columns'] = columns
        for column, heading, width in zip(columns, headings, widths):
            dataList.heading(column, text=heading)
            dataList.column(column, width=width, anchor='center')

    def showDonations():
        nonlocal currentPage
        currentPage = 'Donations'
        pageTitle.config(text='All donations')
        setTable(('ID', 'Food', 'Quantity', 'Expiry date', 'Provider', 'Status'),
                 ('ID', 'Food name', 'Quantity', 'Expiry date', 'Provider', 'Status'),
                 (55, 190, 90, 130, 180, 110))
        for row in backend.getAllDonations():
            dataList.insert('', END, values=row)
        showStatistics()

    def showUsers(role='All'):
        nonlocal currentPage
        currentPage = 'Users'
        pageTitle.config(text='All users' if role == 'All' else role + ' accounts')
        setTable(('ID', 'Name', 'Email', 'Role'), ('User ID', 'Full name', 'Email address', 'Account type'),
                 (80, 200, 330, 140))
        for row in backend.getUsers(role):
            dataList.insert('', END, values=row)
        showStatistics()

    def showReservationsPage():
        nonlocal currentPage
        currentPage = 'Reservations'
        pageTitle.config(text='Reservations')
        setTable(('ID', 'Food', 'Beneficiary', 'Quantity', 'Date'),
                 ('Reservation ID', 'Food name', 'Beneficiary', 'Quantity', 'Date'),
                 (110, 220, 220, 100, 150))
        for row in backend.getAllReservations():
            dataList.insert('', END, values=row)
        showStatistics()

    def selectedValues():
        selected = dataList.selection()
        if len(selected) == 0:
            tkinter.messagebox.showwarning('FoodShare', 'Please select a row first')
            return None
        return dataList.item(selected[0])['values']

    def approveDonation():
        if currentPage != 'Donations':
            tkinter.messagebox.showinfo('FoodShare', 'Open All donations to approve or reject items')
            return
        values = selectedValues()
        if values is None:
            return
        result = backend.approveDonation(values[0])
        if result[0]:
            showDonations()
        showResult(result)

    def rejectDonation():
        if currentPage != 'Donations':
            tkinter.messagebox.showinfo('FoodShare', 'Open All donations to approve or reject items')
            return
        values = selectedValues()
        if values is None:
            return
        result = backend.rejectDonation(values[0])
        if result[0]:
            showDonations()
        showResult(result)

    def deleteSelectedDonation():
        if currentPage != 'Donations':
            tkinter.messagebox.showinfo('FoodShare', 'Open All donations to delete a donation')
            return
        values = selectedValues()
        if values is None:
            return
        if tkinter.messagebox.askyesno('FoodShare', 'Permanently delete this donation?'):
            result = backend.deleteDonationAsAdmin(values[0])
            if result[0]:
                showDonations()
            showResult(result)

    def deleteSelectedUser():
        if currentPage != 'Users':
            tkinter.messagebox.showinfo('FoodShare', 'Open a users page and select an account')
            return
        values = selectedValues()
        if values is None:
            return
        if tkinter.messagebox.askyesno('FoodShare', 'Delete this user and their donations and reservations?'):
            result = backend.deleteUserAccount(values[0])
            if result[0]:
                showUsers()
            showResult(result)

    nav = Frame(sidebar, bg=DARK)
    nav.pack(fill=X, padx=14)
    options = [('All donations', showDonations), ('All users', showUsers),
               ('Providers', lambda: showUsers('Provider')), ('Beneficiaries', lambda: showUsers('Beneficiary')),
               ('Reservations', showReservationsPage)]
    for title, command in options:
        Button(nav, text=title, command=command, anchor='w', bg='#28543D', fg=WHITE,
               activebackground=GREEN, activeforeground=WHITE, relief=FLAT, padx=14, pady=11,
               font=('Tahoma', 9, 'bold'), cursor='hand2').pack(fill=X, pady=4)

    actions = Frame(content, bg=BG)
    actions.pack(fill=X, pady=(14, 0))
    Button(actions, text='Approve donation', command=approveDonation, bg=GREEN, fg=WHITE,
           activebackground=DARK, activeforeground=WHITE, relief=FLAT, padx=15, pady=9,
           font=('Tahoma', 9, 'bold'), cursor='hand2').pack(side=LEFT, padx=(0, 8))
    Button(actions, text='Reject donation', command=rejectDonation, bg='#F1E8D8', fg='#8B5B20',
           relief=FLAT, padx=15, pady=9, font=('Tahoma', 9, 'bold'), cursor='hand2').pack(side=LEFT, padx=8)
    Button(actions, text='Delete selected', command=lambda: deleteSelectedDonation() if currentPage == 'Donations' else deleteSelectedUser(),
           bg='#F8E8E5', fg='#A43E32', relief=FLAT, padx=15, pady=9,
           font=('Tahoma', 9, 'bold'), cursor='hand2').pack(side=LEFT, padx=8)
    Button(sidebar, text='Sign out', command=root.destroy, bg=DARK, fg='#D9E9DE',
           activebackground=DARK, relief=FLAT, anchor='w', padx=26, pady=12,
           font=('Tahoma', 10, 'bold'), cursor='hand2').pack(side=BOTTOM, fill=X, pady=20)
    showDonations()
    root.mainloop()
