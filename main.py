import tkinter
from tkinter import*
from tkinter import ttk
from PIL import Image,ImageTk
from student import Student
from face_recognition import Face_Recognition
from attendance import Attendance
from developer import Developer
from help import Help
from train import Train
import os
# from helpsupport import Helpsupport
from datetime import datetime
from tkinter import messagebox
from time import strftime
from utils.fix_face_images import fix_mismatched_ids

# Import database configuration
from database.db_config import get_db_config

class Face_Recognition_System:
    def __init__(self, root, user_id=None):
        self.root = root
        self.root.geometry("1600x920+0+0")
        self.root.title("Face Recognition System")

        # Store user information
        self.user_id = user_id
        self.is_logged_in = (user_id is not None)

        # Load session if available
        self.session_data = self.load_session()

        print(f"Initialized main window for user {user_id}")

# This part is image labels setting start
        # first header image
        img=Image.open(r"images/Backgroundimage.jpg")
        img=img.resize((650,200),Image.LANCZOS)
        self.photoimg=ImageTk.PhotoImage(img)

        # set image as lable
        f_lb1 = Label(self.root,image=self.photoimg)
        f_lb1.place(x=0,y=0,width=650,height=140)

        #Second heade image
        img1=Image.open(r"images/Faceimage.jpg")
        img1=img1.resize((650,200),Image.LANCZOS)
        self.photoimg1=ImageTk.PhotoImage(img1)

        f_lb1 = Label(self.root,image=self.photoimg1)
        f_lb1.place(x=650,y=0,width=650,height=140)

        #Third header image
        img2=Image.open(r"images/Worldimage.jpg")
        img2=img2.resize((650,200),Image.LANCZOS)
        self.photoimg2=ImageTk.PhotoImage(img2)

        # set image as lable
        f_lb1 = Label(self.root,image=self.photoimg2)
        f_lb1.place(x=1300,y=0,width=600,height=140)

        #backgorund image
        bg1=Image.open(r"images/0899623a-1944-45cf-882e-2cf4a3c99cf6.jpg")
        bg1=bg1.resize((1920,1080),Image.LANCZOS)
        self.photobg1=ImageTk.PhotoImage(bg1)

        # set image as lable
        bg_img = Label(self.root,image=self.photobg1)
        bg_img.place(x=0,y=130,width=1920,height=1080)


        #title section
        title_lb1 = Label(bg_img,text="ADVANCED FACE RECOGNITION ATTENDANCE SYSTEM SOFTWARE",font=("times new roman",35,"bold"),bg="white",fg="BLACK")
        title_lb1.place(x=0,y=0,width=1920,height=40)

        # ========================== time and user info section ==========================
        def time_current():
            string = strftime("%H:%M:%S")
            time_lb1.config(text=string)
            time_lb1.after(1000,time_current)

        time_lb1 = Label(bg_img,font=("times new roman",20,"bold"),bg="white",fg="navyblue")
        time_lb1.place(x=0,y=40,width=600,height=40)
        time_current()

        # User info section
        user_name = "Guest (Not Logged In)"
        login_button_text = "Login"
        login_button_command = self.open_login

        if self.is_logged_in and self.session_data:
            user_name = self.session_data.get("user_name", "User")
            login_button_text = "Logout"
            login_button_command = self.logout

        user_info = f"Status: {user_name}"

        user_lb1 = Label(bg_img, text=user_info, font=("times new roman",16,"bold"),bg="white",fg="red")
        user_lb1.place(x=600,y=40,width=700,height=40)

        # Login/Logout button
        login_btn = Button(bg_img, text=login_button_text, command=login_button_command,
                          font=("times new roman",16,"bold"),bg="red",fg="white")
        login_btn.place(x=1300,y=40,width=200,height=40)

#         # Create buttons below the section
#         # -------------------------------------------------------------------------------------------------------------------
        # student button 1
        std_img_btn=Image.open(r"images/Backla.jpg")
        std_img_btn=std_img_btn.resize((220,220),Image.LANCZOS)
        self.std_img1=ImageTk.PhotoImage(std_img_btn)

        std_b1 = Button(bg_img,image=self.std_img1,command=self.student_details,cursor="hand2")
        std_b1.place(x=100,y=100,width=220,height=220)

        std_b1_1 = Button(bg_img,text="Student Details",command=self.student_details,cursor="hand2",font=("times new roman",15,"bold"),bg="WHITE",fg="navyblue")
        std_b1_1.place(x=100,y=300,width=220,height=40)

#       # --------------- Detect Face  button 2 ----------------

        det_img_btn=Image.open(r"images/Face_button.jpg")
        det_img_btn=det_img_btn.resize((220,220),Image.LANCZOS)
        self.det_img1=ImageTk.PhotoImage(det_img_btn)

        det_b1 = Button(bg_img,image=self.det_img1,cursor="hand2",command=self.face_data)
        det_b1.place(x=400,y=100,width=220,height=220)

        det_b1_1 = Button(bg_img,text="Face Detector",cursor="hand2",font=("times new roman",15,"bold"),bg="white",fg="navyblue",command=self.face_data)
        det_b1_1.place(x=400,y=300,width=220,height=40)

#       # ---------- Attendance System  button 3 ----------
        att_img_btn=Image.open(r"images/Attendance'.jpg")
        att_img_btn=att_img_btn.resize((220,220),Image.LANCZOS)
        self.att_img1=ImageTk.PhotoImage(att_img_btn)

        att_b1 = Button(bg_img,image=self.att_img1,cursor="hand2",command=self.attendance_data)
        att_b1.place(x=700,y=100,width=220,height=220)

        att_b1_1 = Button(bg_img,text="Attendance",cursor="hand2",font=("times new roman",15,"bold"),bg="white",fg="navyblue",command=self.attendance_data)
        att_b1_1.place(x=700,y=300,width=220,height=40)

        #----------- Help  Support  button 4 -------------
        hlp_img_btn=Image.open(r"images/help.jpg")
        hlp_img_btn=hlp_img_btn.resize((220,220),Image.LANCZOS)
        self.hlp_img1=ImageTk.PhotoImage(hlp_img_btn)

        hlp_b1 = Button(bg_img, image=self.hlp_img1, cursor="hand2", command=self.help_desk)
        hlp_b1.place(x=1000,y=100,width=220,height=220)

        hlp_b1_1 = Button(bg_img, text="Help Desk", cursor="hand2", command=self.help_desk,
                          font=("times new roman", 15, "bold"), bg="white", fg="navyblue")
        hlp_b1_1.place(x=1000,y=300,width=220,height=40)

#         # Top 4 buttons end.......
#         # ---------------------------------------------------------------------------------------------------------------------------
#         # Start below buttons.........
#       # Train   button 5
        tra_img_btn=Image.open(r"images/Train.jpg")
        tra_img_btn=tra_img_btn.resize((220,220),Image.LANCZOS)
        self.tra_img1=ImageTk.PhotoImage(tra_img_btn)

        tra_b1 = Button(bg_img,image=self.tra_img1,cursor="hand2",command=self.train_data)
        tra_b1.place(x=100,y=400,width=220,height=220)

        tra_b1_1 = Button(bg_img,text="Train Data",cursor="hand2",command=self.train_data,font=("times new roman",15,"bold"),bg="white",fg="navyblue")
        tra_b1_1.place(x=100,y=600,width=220,height=40)

        # Fix Face IDs button (below Train Data)
        fix_b1 = Button(bg_img,text="Fix Face IDs",cursor="hand2",command=self.fix_face_ids,font=("times new roman",12,"bold"),bg="red",fg="white")
        fix_b1.place(x=100,y=650,width=220,height=30)

#        # Photo   button 6
        pho_img_btn=Image.open(r"images/Images.jpg")
        pho_img_btn=pho_img_btn.resize((220,220),Image.LANCZOS)
        self.pho_img1=ImageTk.PhotoImage(pho_img_btn)

        pho_b1 = Button(bg_img,image=self.pho_img1,cursor="hand2",command=self.open_img)
        pho_b1.place(x=400,y=400,width=220,height=220)

        pho_b1_1 = Button(bg_img,text="Images",cursor="hand2",command=self.open_img,font=("times new roman",15,"bold"),bg="white",fg="navyblue")
        pho_b1_1.place(x=400,y=600,width=220,height=40)

#         # Developers   button 7
        dev_img_btn=Image.open(r"images/Devloper.jpg")
        dev_img_btn=dev_img_btn.resize((220,220),Image.LANCZOS)
        self.dev_img1=ImageTk.PhotoImage(dev_img_btn)

        dev_b1 = Button(bg_img,image=self.dev_img1,cursor="hand2",command=self.developer_data)
        dev_b1.place(x=700,y=400,width=220,height=220)

        dev_b1_1 = Button(bg_img,text="Developers",cursor="hand2",command=self.developer_data,
                          font=("times new roman",15,"bold"),bg="white",fg="navyblue")
        dev_b1_1.place(x=700,y=600,width=220,height=40)

#         # exit   button 8
        exi_img_btn=Image.open(r"images/Exit_button.jpg")
        exi_img_btn=exi_img_btn.resize((220,220),Image.LANCZOS)
        self.exi_img1=ImageTk.PhotoImage(exi_img_btn)

        exi_b1 = Button(bg_img,image=self.exi_img1,cursor="hand2",command=self.isexit)
        exi_b1.place(x=1000,y=400,width=220,height=220)

        exi_b1_1 = Button(bg_img,text="Exit",cursor="hand2",command=self.isexit,font=("times new roman",15,"bold"),bg="white",fg="navyblue")
        exi_b1_1.place(x=1000,y=600,width=220,height=40)

# # ==================Function for Open Images Folder==================
    def open_img(self):
        if self.check_permission("open_img"):
            os.startfile("data")


    def isexit(self):
        self.isexit = tkinter.messagebox.askyesno("Face Recognition System", "Are you sure you want to exit?", parent=self.root)
        if self.isexit >0:
            self.root.destroy()
        else:
            return

    def logout(self):
        """Log out the current user and return to login screen"""
        try:
            # Ask for confirmation
            confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?", parent=self.root)
            if not confirm:
                return

            # Remove session file
            if self.user_id:
                import os
                session_file = os.path.join("sessions", f"session_{self.user_id}.json")
                if os.path.exists(session_file):
                    os.remove(session_file)

            # Close main window
            self.root.destroy()

            # Open login window
            from login import Login
            root = Tk()
            Login(root)
            root.mainloop()

        except Exception as e:
            print(f"Error during logout: {e}")
            messagebox.showerror("Error", f"Error during logout: {e}")





    def student_details(self):
        if self.check_permission("student_details"):
            self.new_window = Toplevel(self.root)
            self.app = Student(self.new_window)

    def train_data(self):
        if self.check_permission("train_data"):
            self.new_window = Toplevel(self.root)
            self.app = Train(self.new_window)


    def face_data(self):
        if self.check_permission("face_data"):
            self.new_window = Toplevel(self.root)
            self.app = Face_Recognition(self.new_window)

    def attendance_data(self):
        if self.check_permission("attendance_data"):
            self.new_window = Toplevel(self.root)
            self.app = Attendance(self.new_window)

    def developer_data(self):
        if self.check_permission("developer_data"):
            self.new_window = Toplevel(self.root)
            self.app = Developer(self.new_window)

    def help_desk(self):
        if self.check_permission("help_desk"):
            self.new_window = Toplevel(self.root)
            self.app = Help(self.new_window)

    def fix_face_ids(self):
        """Run the utility to fix mismatched face image IDs"""
        if self.check_permission("fix_face_ids"):
            try:
                # Run the fix utility with the root window as parent
                fix_mismatched_ids(self.root)
            except Exception as e:
                print(f"Error fixing face IDs: {e}")
                messagebox.showerror("Error", f"Error fixing face IDs: {e}", parent=self.root)



#         os.startfile("dataset")
# # ==================Functions Buttons=====================
#     def student_pannels(self):
#         self.new_window=Toplevel(self.root)
#         self.app=Student(self.new_window)

#     def train_pannels(self):
#         self.new_window=Toplevel(self.root)
#         self.app=Train(self.new_window)

#     def face_rec(self):
#         self.new_window=Toplevel(self.root)
#         self.app=Face_Recognition(self.new_window)

#     def attendance_pannel(self):
#         self.new_window=Toplevel(self.root)
#         self.app=Attendance(self.new_window)

#     def developr(self):
#         self.new_window=Toplevel(self.root)
#         self.app=Developer(self.new_window)

#     def helpSupport(self):
#         self.new_window=Toplevel(self.root)
#         self.app=Helpsupport(self.new_window)

#     def Close(self):
#         root.destroy()







    def load_session(self):
        """Load session data if available"""
        try:
            import json
            import os

            if self.user_id is None:
                return None

            session_file = os.path.join("sessions", f"session_{self.user_id}.json")
            if os.path.exists(session_file):
                with open(session_file, "r") as f:
                    session_data = json.load(f)
                print(f"Loaded session for user {self.user_id}")
                return session_data
            return None
        except Exception as e:
            print(f"Error loading session: {e}")
            return None

    def check_permission(self, feature):
        """Check if user has permission to access a feature"""
        # Check if user is logged in for restricted features
        if feature in ["face_data", "train_data", "open_img", "fix_face_ids"]:
            if not self.is_logged_in:
                messagebox.showerror("Login Required",
                                   "You need to login to access this feature.\n\n"
                                   "Please click the Login button at the top of the screen.")
                return False

        # All other features are accessible to everyone
        return True

    def open_login(self):
        """Open the login window"""
        try:
            # Close main window
            self.root.destroy()

            # Open login window
            from login import Login
            root = Tk()
            Login(root)
            root.mainloop()

        except Exception as e:
            print(f"Error opening login: {e}")
            messagebox.showerror("Error", f"Error opening login: {e}")

if __name__ == "__main__":
    # When running directly, start without login
    root = Tk()
    obj = Face_Recognition_System(root)
    root.mainloop()
