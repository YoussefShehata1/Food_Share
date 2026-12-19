from tkinter import *
from tkinter import ttk
import tkinter.messagebox
import backend

BG = '#F4F7F2'
GREEN = '#247A50'
DARK = '#183B2B'


def resize_and_center(root, width, height):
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
    else:
        tkinter.messagebox.showerror('FoodShare', message)


def openSignupForm(parent):
    root = Toplevel(parent)
    root.title('FoodShare | Create Account')
    root.configure(bg=BG)
    root.resizable(False, False)
    resize_and_center(root, 570, 570)
    frame = Frame(root, bg=BG, padx=55, pady=25)
    frame.pack(fill=BOTH, expand=True)
    Label(frame, text='Join FoodShare', bg=BG, fg=DARK, font=('Tahoma', 23, 'bold')).pack(anchor='w', pady=(8, 5))
    Label(frame, text='Create an account and become part of the community.', bg=BG, fg='#718078',
          font=('Tahoma', 10)).pack(anchor='w', pady=(0, 18))

    fields = []
    labels = ['Full name', 'Email address', 'password', 'Confirm password']
    for label in labels:
        Label(frame, text=label, bg=BG, fg=DARK, font=('Tahoma', 10, 'bold')).pack(anchor='w', pady=(7, 5))
        entry = ttk.Entry(frame, width=48, font=('Tahoma', 11), show='*' if 'password' in label else '')
        entry.pack(anchor='w', ipady=6)
        fields.append(entry)
    ent_name, ent_email, ent_password, ent_confirm = fields
    Label(frame, text='Account type', bg=BG, fg=DARK, font=('Tahoma', 10, 'bold')).pack(anchor='w', pady=(12, 5))
    role_box = ttk.Combobox(frame, values=('Provider', 'Beneficiary'), state='readonly', width=45)
    role_box.pack(anchor='w', ipady=5)
    role_box.set('Beneficiary')

    def signUpButton():
        result = backend.registerUser(ent_name.get(), ent_email.get(), ent_password.get(),
                                      ent_confirm.get(), role_box.get())
        showResult(result)
        if result[0]:
            root.destroy()

    Button(frame, text='Create Account', command=signUpButton, bg=GREEN, fg='white',
           activebackground=DARK, activeforeground='white', relief=FLAT, font=('Tahoma', 11, 'bold'),
           cursor='hand2', width=43, pady=10).pack(anchor='w', pady=20)
