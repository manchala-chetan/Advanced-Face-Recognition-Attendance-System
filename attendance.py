from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk
import mysql.connector
import csv
from tkinter import messagebox
from datetime import datetime
import os
from tkinter import filedialog


class Attendance:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1600x940+0+0")
        self.root.title("Attendance Management System")

        # Global variable for storing CSV data
        self.mydata = []

        # ==================== Variables ====================
        self.var_atten_id = StringVar()
        self.var_roll = StringVar()
        self.var_name = StringVar()
        self.var_dep = StringVar()
        self.var_time = StringVar()
        self.var_date = StringVar()
        self.var_attendance = StringVar()

        # Background image
        img = Image.open(r"images/0899623a-1944-45cf-882e-2cf4a3c99cf6.jpg")
        img = img.resize((1600, 940), Image.LANCZOS)
        self.photoimg = ImageTk.PhotoImage(img)

        bg_img = Label(self.root, image=self.photoimg)
        bg_img.place(x=0, y=0, width=1600, height=940)

        # Title
        title_lbl = Label(self.root, text="ATTENDANCE MANAGEMENT SYSTEM", font=("times new roman", 35, "bold"), bg="white", fg="darkgreen")
        title_lbl.place(x=0, y=0, width=1600, height=45)

        # Main Frame
        main_frame = Frame(self.root, bd=2, bg="white")
        main_frame.place(x=20, y=50, width=1560, height=870)

        # Left Frame
        Left_frame = LabelFrame(main_frame, bd=2, bg="white", relief=RIDGE, text="Student Attendance Details", font=("times new roman", 12, "bold"))
        Left_frame.place(x=10, y=10, width=770, height=850)

        # Left Frame Image
        img_left = Image.open(r"images/face_recog_left.jpg")
        img_left = img_left.resize((760, 130), Image.LANCZOS)
        self.photoimg_left = ImageTk.PhotoImage(img_left)
        f_lbl = Label(Left_frame, image=self.photoimg_left)
        f_lbl.place(x=5, y=0, width=755, height=130)

        # Left Frame Entry Fields
        left_inside_frame = Frame(Left_frame, bd=2, relief=RIDGE, bg="white")
        left_inside_frame.place(x=5, y=135, width=755, height=680)

        # Labels and Entry fields
        # Attendance ID
        attendanceId_label = Label(left_inside_frame, text="AttendanceID:", font=("times new roman", 13, "bold"), bg="white")
        attendanceId_label.grid(row=0, column=0, padx=10, pady=5, sticky=W)
        attendanceId_entry = ttk.Entry(left_inside_frame, textvariable=self.var_atten_id, width=22, font=("times new roman", 13, "bold"))
        attendanceId_entry.grid(row=0, column=1, padx=10, pady=5, sticky=W)

        # Roll
        roll_label = Label(left_inside_frame, text="Roll:", font=("times new roman", 13, "bold"), bg="white")
        roll_label.grid(row=0, column=2, padx=10, pady=5, sticky=W)
        roll_entry = ttk.Entry(left_inside_frame, textvariable=self.var_roll, width=22, font=("times new roman", 13, "bold"))
        roll_entry.grid(row=0, column=3, padx=10, pady=5, sticky=W)

        # Name
        name_label = Label(left_inside_frame, text="Name:", font=("times new roman", 13, "bold"), bg="white")
        name_label.grid(row=1, column=0, padx=10, pady=5, sticky=W)
        name_entry = ttk.Entry(left_inside_frame, textvariable=self.var_name, width=22, font=("times new roman", 13, "bold"))
        name_entry.grid(row=1, column=1, padx=10, pady=5, sticky=W)

        # Department
        dep_label = Label(left_inside_frame, text="Department:", font=("times new roman", 13, "bold"), bg="white")
        dep_label.grid(row=1, column=2, padx=10, pady=5, sticky=W)
        dep_entry = ttk.Entry(left_inside_frame, textvariable=self.var_dep, width=22, font=("times new roman", 13, "bold"))
        dep_entry.grid(row=1, column=3, padx=10, pady=5, sticky=W)

        # Time
        time_label = Label(left_inside_frame, text="Time:", font=("times new roman", 13, "bold"), bg="white")
        time_label.grid(row=2, column=0, padx=10, pady=5, sticky=W)
        time_entry = ttk.Entry(left_inside_frame, textvariable=self.var_time, width=22, font=("times new roman", 13, "bold"))
        time_entry.grid(row=2, column=1, padx=10, pady=5, sticky=W)

        # Date
        date_label = Label(left_inside_frame, text="Date:", font=("times new roman", 13, "bold"), bg="white")
        date_label.grid(row=2, column=2, padx=10, pady=5, sticky=W)
        date_entry = ttk.Entry(left_inside_frame, textvariable=self.var_date, width=22, font=("times new roman", 13, "bold"))
        date_entry.grid(row=2, column=3, padx=10, pady=5, sticky=W)

        # Attendance Status
        attendance_label = Label(left_inside_frame, text="Attendance Status:", font=("times new roman", 13, "bold"), bg="white")
        attendance_label.grid(row=3, column=0, padx=10, pady=5, sticky=W)

        self.attendance_combo = ttk.Combobox(left_inside_frame, textvariable=self.var_attendance, font=("times new roman", 13, "bold"), state="readonly", width=20)
        self.attendance_combo["values"] = ("Status", "Present", "Absent")
        self.attendance_combo.current(0)
        self.attendance_combo.grid(row=3, column=1, padx=10, pady=5, sticky=W)

        # Buttons Frame
        btn_frame = Frame(left_inside_frame, bd=2, relief=RIDGE, bg="white")
        btn_frame.place(x=0, y=300, width=750, height=35)

        # Import Button
        import_btn = Button(btn_frame, text="Import CSV", command=self.import_csv, width=17, font=("times new roman", 13, "bold"), bg="blue", fg="white")
        import_btn.grid(row=0, column=0, padx=2)

        # Export Button
        export_btn = Button(btn_frame, text="Export CSV", command=self.export_csv, width=17, font=("times new roman", 13, "bold"), bg="blue", fg="white")
        export_btn.grid(row=0, column=1, padx=2)

        # Update Button
        update_btn = Button(btn_frame, text="Update", command=self.update_data, width=17, font=("times new roman", 13, "bold"), bg="blue", fg="white")
        update_btn.grid(row=0, column=2, padx=2)

        # Reset Button
        reset_btn = Button(btn_frame, text="Reset", command=self.reset_data, width=17, font=("times new roman", 13, "bold"), bg="blue", fg="white")
        reset_btn.grid(row=0, column=3, padx=2)

        # Right Frame
        Right_frame = LabelFrame(main_frame, bd=2, bg="white", relief=RIDGE, text="Attendance Details", font=("times new roman", 12, "bold"))
        Right_frame.place(x=790, y=10, width=760, height=850)

        # Table Frame
        table_frame = Frame(Right_frame, bd=2, relief=RIDGE, bg="white")
        table_frame.place(x=5, y=5, width=745, height=810)

        # Configure the Treeview with fixed font and row height for better readability
        style = ttk.Style()
        style.configure("Treeview", font=("times new roman", 12),
                       rowheight=30)  # Increased row height for better visibility
        style.configure("Treeview.Heading", font=("times new roman", 13, "bold"))

        # Create a frame inside table_frame to hold the treeview and scrollbars
        tree_frame = Frame(table_frame, bg="white")
        tree_frame.pack(fill=BOTH, expand=1, padx=5, pady=5)

        # Create scrollbars
        scroll_y = ttk.Scrollbar(tree_frame, orient=VERTICAL)
        scroll_x = ttk.Scrollbar(tree_frame, orient=HORIZONTAL)

        # Create Treeview with improved configuration
        self.AttendanceReportTable = ttk.Treeview(tree_frame,
            columns=("attendance_id", "roll", "name", "department", "year", "time", "date"),
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set,
            selectmode="browse",
            height=25)  # Set explicit height

        # Place scrollbars
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.pack(side=BOTTOM, fill=X)

        # Configure scrollbars to control the treeview
        scroll_x.config(command=self.AttendanceReportTable.xview)
        scroll_y.config(command=self.AttendanceReportTable.yview)

        # Configure Treeview Columns
        self.AttendanceReportTable.heading("attendance_id", text="Attendance ID")
        self.AttendanceReportTable.heading("roll", text="Roll No")
        self.AttendanceReportTable.heading("name", text="Name")
        self.AttendanceReportTable.heading("department", text="Department")
        self.AttendanceReportTable.heading("year", text="Year")
        self.AttendanceReportTable.heading("time", text="Time")
        self.AttendanceReportTable.heading("date", text="Date")

        self.AttendanceReportTable["show"] = "headings"

        # Set Column Widths
        self.AttendanceReportTable.column("attendance_id", width=100)
        self.AttendanceReportTable.column("roll", width=100)
        self.AttendanceReportTable.column("name", width=150)
        self.AttendanceReportTable.column("department", width=150)
        self.AttendanceReportTable.column("year", width=100)
        self.AttendanceReportTable.column("time", width=100)
        self.AttendanceReportTable.column("date", width=100)

        self.AttendanceReportTable.pack(fill=BOTH, expand=1, side=TOP)
        self.AttendanceReportTable.bind("<ButtonRelease>", self.get_cursor)

    def fetch_data(self):
        try:
            # Clear existing data
            for item in self.AttendanceReportTable.get_children():
                self.AttendanceReportTable.delete(item)

            # Populate with current data
            for i in self.mydata:
                self.AttendanceReportTable.insert("", END, values=i)

        except Exception as es:
            print(f"Error fetching data: {str(es)}")  # Debug print
            messagebox.showerror("Error", f"Error displaying data: {str(es)}", parent=self.root)

    def get_cursor(self, event=""):
        try:
            cursor_row = self.AttendanceReportTable.focus()
            content = self.AttendanceReportTable.item(cursor_row)
            row = content['values']

            if row:  # Check if row is selected
                print(f"Debug - Selected row data: {row}")  # Debug print

                # Clear previous values
                self.var_atten_id.set("")
                self.var_roll.set("")
                self.var_name.set("")
                self.var_dep.set("")
                self.var_time.set("")
                self.var_date.set("")
                self.var_attendance.set("Status")

                # Map values correctly based on the table structure
                # row format: [attendance_id, roll, name, department, year, time, date]
                if len(row) >= 7:
                    print(f"Debug - Mapping fields:")  # Debug print
                    print(f"attendance_id: {row[0]}")
                    print(f"roll: {row[1]}")
                    print(f"name: {row[2]}")
                    print(f"department: {row[3]}")
                    print(f"year: {row[4]}")
                    print(f"time: {row[5]}")
                    print(f"date: {row[6]}")

                    self.var_atten_id.set(str(row[0]))  # Attendance ID
                    self.var_roll.set(str(row[1]))      # Roll number
                    self.var_name.set(str(row[2]))      # Name
                    self.var_dep.set(str(row[3]))       # Department
                    self.var_time.set(str(row[5]))      # Time
                    self.var_date.set(str(row[6]))      # Date

        except Exception as es:
            print(f"Debug - Error in get_cursor: {str(es)}")  # Debug print
            print(f"Debug - Row content: {row if 'row' in locals() else 'No row data'}")
            messagebox.showerror("Error", f"Error in get_cursor: {str(es)}", parent=self.root)

    def import_csv(self):
        try:
            fln = filedialog.askopenfilename(initialdir=os.getcwd(), title="Open CSV",
                filetypes=(("CSV File", "*.csv"), ("All File", "*.*")), parent=self.root)

            if fln:  # Check if a file was selected
                with open(fln) as myfile:
                    csvread = csv.reader(myfile, delimiter=",")
                    # Skip header
                    headers = next(csvread)
                    print(f"Debug - CSV Headers: {headers}")  # Debug print

                    self.mydata = []
                    for i, row in enumerate(csvread, 1):
                        print(f"Debug - Processing CSV row {i}: {row}")  # Debug print
                        if len(row) >= 5:  # Check if row has minimum required fields
                            # Create a new row with the correct structure
                            # [attendance_id, roll, name, department, year, time, date]
                            new_row = [
                                row[0],             # Use roll as attendance_id
                                row[0],             # Roll
                                row[1],             # Name
                                row[2],             # Department
                                row[3],             # Year
                                row[5] if len(row) > 5 else "",  # Time
                                row[4] if len(row) > 4 else ""   # Date
                            ]
                            print(f"Debug - Created new row: {new_row}")  # Debug print
                            self.mydata.append(new_row)

                    if len(self.mydata) > 0:
                        self.fetch_data()  # Update the display
                        messagebox.showinfo("Success", f"Successfully imported {len(self.mydata)} records!", parent=self.root)
                    else:
                        messagebox.showwarning("Warning", "No valid data found in the CSV file", parent=self.root)

        except Exception as es:
            print(f"Debug - Error importing CSV: {str(es)}")  # Debug print
            messagebox.showerror("Error", f"Error importing CSV file: {str(es)}", parent=self.root)

    def export_csv(self):
        try:
            if len(self.mydata) < 1:
                messagebox.showerror("Error", "No data found to export", parent=self.root)
                return

            fln = filedialog.asksaveasfilename(initialdir=os.getcwd(), title="Save CSV",
                filetypes=(("CSV file", "*.csv"), ("All File", "*.*")), parent=self.root)

            if fln:  # Check if a filename was selected
                if not fln.endswith('.csv'):
                    fln = fln + '.csv'

                with open(fln, mode="w", newline="") as myfile:
                    exp_write = csv.writer(myfile, delimiter=",")
                    # Write header
                    exp_write.writerow(["Roll No", "Name", "Department", "Year", "Date", "Time"])
                    # Write data in the correct format
                    for row in self.mydata:
                        # Convert from internal format to CSV format
                        export_row = [
                            row[1],  # Roll No
                            row[2],  # Name
                            row[3],  # Department
                            row[4],  # Year
                            row[6],  # Date
                            row[5]   # Time
                        ]
                        exp_write.writerow(export_row)
                    messagebox.showinfo("Success", "Data exported successfully!", parent=self.root)
        except Exception as es:
            print(f"Error exporting CSV: {str(es)}")  # Debug print
            messagebox.showerror("Error", f"Error exporting data: {str(es)}", parent=self.root)

    def update_data(self):
        selected_item = self.AttendanceReportTable.selection()
        if not selected_item:
            messagebox.showerror("Error", "Please select a record to update", parent=self.root)
            return

        try:
            idx = self.AttendanceReportTable.index(selected_item[0])

            # Create updated row with correct field mapping
            updated_row = [
                self.var_atten_id.get(),    # Attendance ID
                self.var_roll.get(),        # Roll number
                self.var_name.get(),        # Name
                self.var_dep.get(),         # Department
                "4th year",                 # Year
                self.var_time.get(),        # Time
                self.var_date.get()         # Date
            ]

            # Update data
            self.mydata[idx] = updated_row

            # Refresh display
            self.fetch_data()
            messagebox.showinfo("Success", "Record Updated Successfully", parent=self.root)

        except Exception as es:
            print(f"Debug - Update error: {str(es)}")  # Debug print
            messagebox.showerror("Error", f"Error updating record: {str(es)}", parent=self.root)

    def reset_data(self):
        self.var_atten_id.set("")
        self.var_roll.set("")
        self.var_name.set("")
        self.var_dep.set("")
        self.var_time.set("")
        self.var_date.set("")
        self.var_attendance.set("Status")

if __name__ == "__main__":
    root = Tk()
    obj = Attendance(root)
    root.mainloop()



