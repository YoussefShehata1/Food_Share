from tkinter import *
from tkinter import ttk
import tkinter.messagebox
import backend
import SignUpform

BG = '#F4F7F2'
GREEN = '#247A50'
DARK = '#183B2B'
WHITE = '#FFFFFF'
MUTED = '#718078'


def resize_and_center(root, width, height):
    screenwidth = root.winfo_screenwidth()
    screenheight = root.winfo_screenheight()
    x = int((screenwidth - width) / 2)
    y = int((screenheight - height) / 2)
    root.geometry(f'{width}x{height}+{x}+{y}')


def loginButton():
    fieldsOk, fieldsMessage = backend.checkLoginFields(ent_email.get(), ent_password.get())
    if not fieldsOk:
        tkinter.messagebox.showwarning('FoodShare', fieldsMessage)
        return
    ok, message, user = backend.loginUser(ent_email.get(), ent_password.get())
    if not ok:
        tkinter.messagebox.showerror('FoodShare', message)
        return
    root.destroy()
    if user[2] == 'Admin':
        import adminform
        adminform.openAdminForm(user)
    else:
        import mainform
        mainform.openMainForm(user)


def signupButton():
    SignUpform.openSignupForm(root)


root = Tk()
root.title('FoodShare | Welcome')
root.configure(bg=BG)
root.resizable(False, False)
resize_and_center(root, 900, 560)
root.option_add('*Font', 'Tahoma 11')

left = Frame(root, bg=DARK, width=360, height=560)
left.pack(side=LEFT, fill=Y)
left.pack_propagate(False)
Label(left, text='FoodShare', bg=DARK, fg=WHITE, font=('Tahoma', 30, 'bold')).pack(anchor='w', padx=38, pady=(105, 12))
Label(left, text='Good food. Better\ncommunities.', bg=DARK, fg='#D9E9DE',
      font=('Tahoma', 19), justify=LEFT).pack(anchor='w', padx=40)
Label(left, text='Share what you can.\nHelp someone today.', bg=DARK, fg='#A9C7B5',
      font=('Tahoma', 12), justify=LEFT).pack(anchor='w', padx=40, pady=25)
Label(left, text='FOOD DONATION PLATFORM', bg=DARK, fg='#8FB69E',
      font=('Tahoma', 9, 'bold')).pack(side=BOTTOM, anchor='w', padx=40, pady=35)

right = Frame(root, bg=BG, padx=55, pady=45)
right.pack(side=LEFT, fill=BOTH, expand=True)
Label(right, text='Welcome back', bg=BG, fg=DARK, font=('Tahoma', 25, 'bold')).pack(anchor='w', pady=(38, 5))
Label(right, text='Sign in to continue to your FoodShare account.', bg=BG, fg=MUTED,
      font=('Tahoma', 10)).pack(anchor='w', pady=(0, 28))
Label(right, text='Email address', bg=BG, fg=DARK, font=('Tahoma', 10, 'bold')).pack(anchor='w', pady=(5, 7))
ent_email = ttk.Entry(right, width=39, font=('Tahoma', 12))
ent_email.pack(anchor='w', ipady=8, pady=(0, 17))
Label(right, text='Password', bg=BG, fg=DARK, font=('Tahoma', 10, 'bold')).pack(anchor='w', pady=(0, 7))
ent_password = ttk.Entry(right, width=39, font=('Tahoma', 12), show='●')
ent_password.pack(anchor='w', ipady=8, pady=(0, 22))
Button(right, text='Sign In', command=loginButton, bg=GREEN, fg=WHITE, activebackground=DARK,
       activeforeground=WHITE, relief=FLAT, font=('Tahoma', 11, 'bold'), cursor='hand2',
       width=34, pady=11).pack(anchor='w')
Button(right, text='Create a new account', command=signupButton, bg=BG, fg=GREEN,
       activebackground=BG, relief=FLAT, font=('Tahoma', 10, 'bold'), cursor='hand2').pack(anchor='w', pady=14)
Label(right, text='Admin access is available through the default admin account.',
      bg=BG, fg=MUTED, font=('Tahoma', 9)).pack(anchor='w', pady=(28, 0))
ent_email.focus()
root.mainloop()
