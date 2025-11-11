import cv2
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import mysql.connector
import threading
from datetime import datetime
import csv
import os
import time
import numpy as np
import dlib
import urllib.request
import bz2

# Import database configuration
from database.db_config import get_db_config

class Face_Recognition:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1600x940+0+0")
        self.root.title("Face Recognition System")

        # Add stabilization variables
        self.last_detected_id = None
        self.last_confidence = 0
        self.stable_count = 0
        self.display_details = None
        self.last_update_time = 0
        self.update_interval = 0.5  # Update every 0.5 seconds
        self.attendance_marked = False

        # Add variables for persistent display
        self.current_student = None
        self.display_student_info = False

        # Variables for left side display
        self.left_display_frame = None
        self.student_id_label = None
        self.student_name_label = None
        self.student_roll_label = None
        self.student_dept_label = None

        # Initialize face recognition variables
        self.known_face_encodings = []
        self.known_face_ids = []

        print("Loading models...")
        # Initialize dlib's face detector and facial landmark predictor
        self.face_detector = dlib.get_frontal_face_detector()

        # Download model files in a separate thread
        threading.Thread(target=self.download_models, daemon=True).start()

        print("Creating GUI elements...")
        # Title
        title_lb1 = tk.Label(self.root, text="FACE RECOGNITION", font=("times new roman", 35, "bold"), bg="white", fg="BLACK")
        title_lb1.place(x=0, y=0, width=1600, height=55)

        # Left Frame for student information display
        self.left_display_frame = tk.Frame(self.root, bg="black")
        self.left_display_frame.place(x=0, y=55, width=350, height=885)

        # Add labels for student information
        self.create_info_display()

        # Left Image (reduced width to accommodate info display)
        self.img_top = Image.open(r"images/face_recog_left.jpg")
        self.img_top = self.img_top.resize((450, 885), Image.LANCZOS)
        self.photoimg_top = ImageTk.PhotoImage(self.img_top)
        self.f_lb1 = tk.Label(self.root, image=self.photoimg_top)
        self.f_lb1.place(x=350, y=55, width=450, height=885)

        # Right Image (adjusted position)
        self.img_bottom = Image.open(r"images/face_recog _right.jpg")
        self.img_bottom = self.img_bottom.resize((800, 885), Image.LANCZOS)
        self.photoimg_bottom = ImageTk.PhotoImage(self.img_bottom)
        self.f_lb2 = tk.Label(self.root, image=self.photoimg_bottom)
        self.f_lb2.place(x=800, y=55, width=800, height=885)

        # Face Recognition Button
        std_b1_1 = tk.Button(self.f_lb2, text="FACE RECOGNITION", cursor="hand2", command=self.face_recog, font=("times new roman", 25, "bold"), bg="red", fg="white")
        std_b1_1.place(x=200, y=700, width=400, height=50)

        # Reset Button
        reset_btn = tk.Button(self.f_lb2, text="RESET ATTENDANCE", cursor="hand2", command=self.reset_attendance, font=("times new roman", 18, "bold"), bg="blue", fg="white")
        reset_btn.place(x=225, y=780, width=350, height=40)

    def download_models(self):
        """Load model files from the models directory"""
        try:
            # Create a progress file to track loading status
            progress_file = "model_download_progress.txt"
            with open(progress_file, "w") as f:
                f.write("Starting model loading (0%)")

            # Define model paths in the models folder
            models_dir = "models"
            predictor_path = os.path.join(models_dir, "shape_predictor_68_face_landmarks.dat")
            model_path = os.path.join(models_dir, "dlib_face_recognition_resnet_model_v1.dat")

            # Check if models directory exists
            if not os.path.exists(models_dir):
                error_msg = f"Models directory '{models_dir}' not found!"
                print(f"Error: {error_msg}")
                with open(progress_file, "w") as f:
                    f.write(f"Error: {error_msg}")
                messagebox.showerror("Error", error_msg)
                return

            # Update progress
            with open(progress_file, "w") as f:
                f.write("Loading shape predictor (30%)")

            # Load shape predictor
            if os.path.exists(predictor_path):
                print(f"Loading shape predictor from {predictor_path}...")
                self.face_predictor = dlib.shape_predictor(predictor_path)
                print("Shape predictor loaded successfully!")
            else:
                error_msg = f"Shape predictor file not found at {predictor_path}"
                print(f"Error: {error_msg}")
                with open(progress_file, "w") as f:
                    f.write(f"Error: {error_msg}")
                messagebox.showerror("Error", error_msg)
                return

            # Update progress
            with open(progress_file, "w") as f:
                f.write("Loading face recognition model (60%)")

            # Load face recognition model
            if os.path.exists(model_path):
                print(f"Loading face recognition model from {model_path}...")
                self.face_rec = dlib.face_recognition_model_v1(model_path)
                print("Face recognition model loaded successfully!")
            else:
                error_msg = f"Face recognition model not found at {model_path}"
                print(f"Error: {error_msg}")
                with open(progress_file, "w") as f:
                    f.write(f"Error: {error_msg}")
                messagebox.showerror("Error", error_msg)
                return

            # Mark as complete
            with open(progress_file, "w") as f:
                f.write("Models loaded successfully (100%)")

            print("All models loaded successfully!")

        except Exception as e:
            error_msg = f"Error loading models: {e}"
            print(error_msg)
            with open(progress_file, "w") as f:
                f.write(f"Error: {error_msg}")
            messagebox.showerror("Error", f"Failed to load required models: {e}")

    def get_student_details(self, student_id):
        """Get student details from database"""
        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**get_db_config())
            cursor = conn.cursor()

            # Debug print
            print(f"Fetching details for student ID: {student_id}")

            # Get all student details
            cursor.execute("SELECT * FROM student WHERE Student_ID = %s", (student_id,))
            student = cursor.fetchone()

            if student:
                # Debug print
                print(f"Found student: {student}")

                # Get column names to ensure we're using the right indices
                cursor.execute("DESCRIBE student")
                columns = [col[0] for col in cursor.fetchall()]
                print(f"Database columns: {columns}")

                # Find the correct indices for each field
                student_id_idx = columns.index("Student_ID")
                name_idx = columns.index("Name")
                roll_idx = columns.index("Roll")
                dep_idx = columns.index("Dep")
                year_idx = columns.index("Year")

                # Map the columns correctly using the indices
                return {
                    'student_id': student[student_id_idx],
                    'name': student[name_idx],
                    'roll': student[roll_idx],
                    'department': student[dep_idx],
                    'year': student[year_idx]
                }
            else:
                print(f"No student found with ID: {student_id}")

                # Check if this ID might have been changed
                try:
                    # Look for face images with this ID
                    data_dir = "data"
                    if os.path.exists(data_dir):
                        image_pattern = f"user.{student_id}."
                        image_files = [f for f in os.listdir(data_dir) if image_pattern in f]

                        if image_files:
                            print(f"Warning: Found {len(image_files)} face images for ID {student_id}, but no matching database record")
                            print("This suggests the student ID may have been changed in the database but not in the face images")
                            print("Consider running the face recognition training again or updating the image filenames")

                            # Delete the face encodings cache to force regeneration
                            cache_file = "face_encodings_cache.npz"
                            if os.path.exists(cache_file):
                                try:
                                    os.remove(cache_file)
                                    print(f"Deleted face encodings cache to force regeneration")
                                except Exception as e:
                                    print(f"Error deleting cache file: {e}")
                except Exception as e:
                    print(f"Error checking for face images: {e}")

                return None

        except Exception as e:
            print(f"Error getting student details: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    def load_training_data(self):
        """Load training data and compute face encodings with optimizations"""
        print("Loading training images...")

        # Get list of training images first
        training_dir = "data"
        if not os.path.exists(training_dir):
            print(f"Error: Training directory {training_dir} not found")
            # Delete cache file if it exists since training directory doesn't exist
            cache_file = "face_encodings_cache.npz"
            if os.path.exists(cache_file):
                try:
                    os.remove(cache_file)
                    print("Deleted outdated cache file since training directory doesn't exist")
                except Exception as e:
                    print(f"Error deleting cache file: {e}")
            return

        # Check if training directory is empty
        image_files = [f for f in os.listdir(training_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]
        if len(image_files) == 0:
            print("No training images found in data directory")
            # Delete cache file if it exists since there are no training images
            cache_file = "face_encodings_cache.npz"
            if os.path.exists(cache_file):
                try:
                    os.remove(cache_file)
                    print("Deleted outdated cache file since there are no training images")
                except Exception as e:
                    print(f"Error deleting cache file: {e}")
            return

        # Check for cached encodings
        cache_file = "face_encodings_cache.npz"
        if os.path.exists(cache_file):
            # Check if cache is up-to-date
            cache_is_valid = self.is_cache_valid(cache_file, image_files)

            if cache_is_valid:
                try:
                    print("Loading face encodings from cache...")
                    data = np.load(cache_file, allow_pickle=True)
                    self.known_face_encodings = data['encodings']
                    self.known_face_ids = data['ids'].tolist()
                    print(f"Loaded {len(self.known_face_encodings)} face encodings from cache")
                    return
                except Exception as e:
                    print(f"Error loading cache: {e}, will process images and rebuild cache")
            else:
                print("Cache file is outdated, reprocessing images...")
                try:
                    os.remove(cache_file)
                    print("Deleted outdated cache file")
                except Exception as e:
                    print(f"Error deleting cache file: {e}")

        self.known_face_encodings = []  # Reset the list
        self.known_face_ids = []  # Reset the list

        # Get list of training images
        training_dir = "data"
        if not os.path.exists(training_dir):
            print(f"Error: Training directory {training_dir} not found")
            return

        image_files = [f for f in os.listdir(training_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]
        print(f"Found {len(image_files)} training images")

        # Process only a subset of images per student for faster loading
        # Group images by student ID
        student_images = {}
        for img_file in image_files:
            try:
                parts = img_file.split('.')
                if len(parts) < 2:
                    continue
                student_id = parts[1]
                if student_id not in student_images:
                    student_images[student_id] = []
                student_images[student_id].append(img_file)
            except:
                continue

        # Take only up to 5 images per student
        selected_images = []
        for student_id, images in student_images.items():
            selected_images.extend(images[:5])

        print(f"Selected {len(selected_images)} representative images for processing")

        temp_encodings = []  # Temporary list for encodings
        temp_ids = []

        # Process images with a progress counter
        for i, img_file in enumerate(selected_images):
            try:
                # Show progress every 5 images
                if i % 5 == 0:
                    print(f"Processing image {i+1}/{len(selected_images)}...")

                # Extract student ID from filename
                parts = img_file.split('.')
                student_id = parts[1]

                # Read and preprocess image
                img_path = os.path.join(training_dir, img_file)
                img = cv2.imread(img_path)
                if img is None:
                    continue

                # Resize image for faster processing
                img = cv2.resize(img, (320, 240))  # Smaller size for faster processing

                # Convert to RGB (dlib expects RGB images)
                rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

                # Detect face using dlib's face detector
                faces = self.face_detector(rgb_img, 1)
                if len(faces) == 0:
                    # If dlib detector fails, try Haar cascade from models folder
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    cascade_path = os.path.join("models", "haarcascade_frontalface_default.xml")
                    if os.path.exists(cascade_path):
                        face_cascade = cv2.CascadeClassifier(cascade_path)
                    else:
                        # Fallback to OpenCV's built-in cascades
                        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                    faces_cv = face_cascade.detectMultiScale(gray, 1.1, 4)

                    if len(faces_cv) > 0:
                        # Convert OpenCV detection to dlib rectangle
                        x, y, w, h = faces_cv[0]
                        faces = [dlib.rectangle(x, y, x+w, y+h)]

                if len(faces) == 0:
                    continue

                # Get face encoding
                shape = self.face_predictor(rgb_img, faces[0])
                face_encoding = np.array(self.face_rec.compute_face_descriptor(rgb_img, shape))

                # Add to temporary lists
                temp_encodings.append(face_encoding)
                temp_ids.append(student_id)

            except Exception as e:
                print(f"Error processing {img_file}: {str(e)}")
                continue

        # Convert lists to final format
        if temp_encodings:
            self.known_face_encodings = np.array(temp_encodings)
            self.known_face_ids = temp_ids
            print(f"Loaded {len(self.known_face_encodings)} face encodings")

            # Save to cache for faster loading next time
            try:
                np.savez(cache_file, encodings=self.known_face_encodings, ids=np.array(self.known_face_ids))
                print("Saved face encodings to cache for faster loading next time")
            except Exception as e:
                print(f"Error saving cache: {e}")
        else:
            print("Warning: No face encodings were loaded!")

    def mark_attendance(self, student_id, name, roll, dep, year):
        try:
            # First get student details from the student table
            conn = mysql.connector.connect(**get_db_config())
            cursor = conn.cursor()

            # Get student details
            cursor.execute("SELECT * FROM student WHERE Student_ID=%s", (student_id,))
            student = cursor.fetchone()

            if student is None:
                print(f"Student {student_id} not found in database")
                return False

            # Extract student details - using correct indices based on the student table schema
            # Debug print to see the actual student record
            print(f"Student record from database: {student}")

            # Get column names to ensure we're using the right indices
            cursor.execute("DESCRIBE student")
            columns = [col[0] for col in cursor.fetchall()]
            print(f"Database columns: {columns}")

            # Find the correct indices for each field
            student_id_idx = columns.index("Student_ID")
            name_idx = columns.index("Name")
            roll_idx = columns.index("Roll")
            dep_idx = columns.index("Dep")
            year_idx = columns.index("Year")

            # Extract the values using the correct indices
            student_id = student[student_id_idx]
            name = student[name_idx]
            roll = student[roll_idx]
            dep = student[dep_idx]
            year = student[year_idx]

            print(f"Extracted values - ID: {student_id}, Name: {name}, Roll: {roll}, Dep: {dep}, Year: {year}")

            # Get current date and time
            now = datetime.now()
            date = now.strftime('%Y-%m-%d')
            time_str = now.strftime('%H:%M:%S')

            # Check if attendance already marked for today
            cursor.execute("SELECT * FROM attendance WHERE Student_ID=%s AND Date=%s", (student_id, date))
            if cursor.fetchone() is None:
                # Insert attendance record
                cursor.execute("INSERT INTO attendance (Student_ID, Name, Roll, Department, Year, Date, Time) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                             (student_id, name, roll, dep, year, date, time_str))
                conn.commit()

                # Save to CSV file
                csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attendance.csv")

                # Check if file exists, if not create it with headers
                if not os.path.exists(csv_path):
                    with open(csv_path, "w", newline="\n") as f:
                        writer = csv.writer(f)
                        writer.writerow(["Roll No", "Name", "Department", "Year", "Date", "Time"])

                # Append the attendance record
                with open(csv_path, "a", newline="\n") as f:
                    writer = csv.writer(f)
                    writer.writerow([roll, name, dep, year, date, time_str])

                print(f"Attendance marked for {name} ({student_id})")
                return True
            return False
        except Exception as e:
            print(f"Error marking attendance: {str(e)}")
            return False
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def recognize(self, frame):
        try:
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Detect faces using cascade classifier from models folder
            cascade_path = os.path.join("models", "haarcascade_frontalface_default.xml")
            if os.path.exists(cascade_path):
                face_cascade = cv2.CascadeClassifier(cascade_path)
            else:
                # Fallback to OpenCV's built-in cascades
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

            # Add status text at the bottom of the frame
            status_text = "No face detected"
            status_color = (0, 0, 255)  # Red for no face

            # If no faces detected, display the status and return
            if len(faces) == 0:
                # Add status display at the bottom of the frame
                cv2.rectangle(frame, (10, frame.shape[0] - 40), (300, frame.shape[0] - 10), (0, 0, 0), -1)
                cv2.putText(frame, f"Status: {status_text}", (15, frame.shape[0] - 20),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)

                # Reset attendance marking when no face is detected
                self.attendance_marked = False

                # Keep displaying the current student info if available
                # This ensures the left side display persists even when face is temporarily not detected
                if not self.current_student:
                    self.status_label.config(text="Status: No Face Detected", fg="yellow")

                return frame

            # Process each detected face
            for (x, y, w, h) in faces:
                try:
                    # Extract face ROI
                    face_roi = frame[y:y+h, x:x+w]

                    # Convert to RGB for dlib
                    rgb_roi = cv2.cvtColor(face_roi, cv2.COLOR_BGR2RGB)

                    # Detect face using dlib
                    dlib_faces = self.face_detector(rgb_roi, 1)
                    if len(dlib_faces) == 0:
                        continue

                    # Get face encoding
                    shape = self.face_predictor(rgb_roi, dlib_faces[0])
                    face_encoding = np.array(self.face_rec.compute_face_descriptor(rgb_roi, shape))

                    # Always draw a rectangle around detected faces
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

                    if len(self.known_face_encodings) > 0:
                        # Calculate face distances
                        face_distances = np.linalg.norm(self.known_face_encodings - face_encoding, axis=1)
                        best_match_index = np.argmin(face_distances)
                        min_distance = face_distances[best_match_index]

                        # Calculate confidence
                        confidence = max(0, min(100, (1 - min_distance) * 100))

                        # Debug print
                        print(f"Face detected with confidence: {confidence:.2f}%")

                        # Use stabilization to prevent blinking
                        current_time = time.time()
                        if self.last_detected_id is not None and (current_time - self.last_update_time) < 1.0:
                            # If we recently detected a face, keep showing the same details
                            student_id = self.last_detected_id
                            student = self.get_student_details(student_id)
                            confidence = self.last_confidence
                        else:
                            # New detection or enough time has passed
                            if confidence > 60:
                                student_id = self.known_face_ids[best_match_index]
                                student = self.get_student_details(student_id)
                                # Update stabilization variables
                                self.last_detected_id = student_id
                                self.last_confidence = confidence
                                self.last_update_time = current_time
                            else:
                                # Low confidence - unknown face
                                student = None
                                self.last_detected_id = None
                                self.last_update_time = current_time

                        if student:
                            # Update status
                            status_text = f"Recognized: {student['name']}"
                            status_color = (0, 255, 0)  # Green for recognized

                            # Store current student for persistent display
                            self.current_student = student
                            self.display_student_info = True

                            # Update the left side display
                            self.update_info_display(student)

                            # Calculate text positions
                            text_x = x
                            text_y = max(0, y - 120)
                            line_height = 30

                            # Draw text with background - make it more opaque for better visibility
                            overlay = frame.copy()
                            cv2.rectangle(overlay,
                                        (text_x, text_y),
                                        (text_x + 300, text_y + 120),
                                        (255, 255, 255),
                                        -1)
                            frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)

                            # Display info
                            cv2.putText(frame, f"ID: {student_id}",
                                      (text_x + 10, text_y + line_height),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 100, 0), 2)

                            cv2.putText(frame, f"Name: {student['name']}",
                                      (text_x + 10, text_y + 2*line_height),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 100, 0), 2)

                            cv2.putText(frame, f"Roll: {student['roll']}",
                                      (text_x + 10, text_y + 3*line_height),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 100, 0), 2)

                            # Mark attendance
                            if not self.attendance_marked and (current_time - self.last_update_time) > self.update_interval:
                                if self.mark_attendance(student_id, student['name'],
                                                     student['roll'], student['department'],
                                                     student['year']):
                                    cv2.putText(frame, "Attendance Marked!",
                                              (text_x + 10, text_y + 4*line_height),
                                              cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                                    self.attendance_marked = True
                        else:
                            # Unknown face
                            status_text = "Unknown Person"
                            status_color = (0, 0, 255)  # Red for unknown

                            # Draw text with background for unknown person
                            text_x = x
                            text_y = max(0, y - 40)

                            overlay = frame.copy()
                            cv2.rectangle(overlay,
                                        (text_x, text_y),
                                        (text_x + 200, text_y + 40),
                                        (255, 255, 255),
                                        -1)
                            frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)

                            cv2.putText(frame, f"Unknown ({confidence:.0f}%)",
                                      (text_x + 10, text_y + 30),
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                    else:
                        # No known faces in the system
                        status_text = "No registered faces"
                        status_color = (0, 0, 255)  # Red

                        # Draw text with background
                        text_x = x
                        text_y = max(0, y - 40)

                        overlay = frame.copy()
                        cv2.rectangle(overlay,
                                    (text_x, text_y),
                                    (text_x + 200, text_y + 40),
                                    (255, 255, 255),
                                    -1)
                        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)

                        cv2.putText(frame, "No registered faces",
                                  (text_x + 10, text_y + 30),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                except Exception as e:
                    print(f"Error processing face: {e}")
                    continue

            # Add status display at the bottom of the frame
            cv2.rectangle(frame, (10, frame.shape[0] - 40), (300, frame.shape[0] - 10), (0, 0, 0), -1)
            cv2.putText(frame, f"Status: {status_text}", (15, frame.shape[0] - 20),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)

            return frame

        except Exception as e:
            print(f"Error in recognize: {e}")
            return frame

    def face_recog(self):
        cap = None
        try:
            # Show loading message with progress bar
            loading_window = tk.Toplevel(self.root)
            loading_window.title("Loading")
            loading_window.geometry("400x150")
            loading_window.resizable(False, False)
            loading_window.configure(bg="white")
            loading_window.transient(self.root)  # Set as transient to main window
            loading_window.grab_set()  # Make it modal

            # Center the loading window
            loading_window.update_idletasks()
            width = loading_window.winfo_width()
            height = loading_window.winfo_height()
            x = (loading_window.winfo_screenwidth() // 2) - (width // 2)
            y = (loading_window.winfo_screenheight() // 2) - (height // 2)
            loading_window.geometry('{}x{}+{}+{}'.format(width, height, x, y))

            # Add a header
            header_label = tk.Label(loading_window, text="Face Recognition System", font=("times new roman", 14, "bold"), bg="white")
            header_label.pack(pady=(10, 5))

            # Add loading label
            loading_label = tk.Label(loading_window, text="Initializing camera...\nPlease wait...", font=("times new roman", 12), bg="white")
            loading_label.pack(pady=5)

            # Add progress bar
            progress = ttk.Progressbar(loading_window, orient="horizontal", length=350, mode="determinate")
            progress.pack(pady=10, padx=20)
            progress["value"] = 10
            loading_window.update()

            # Check if models are loaded
            if not hasattr(self, 'face_predictor') or self.face_predictor is None or not hasattr(self, 'face_rec') or self.face_rec is None:
                print("Models not loaded yet!")

                # Check if we have a progress file
                progress_file = "model_download_progress.txt"
                if os.path.exists(progress_file):
                    try:
                        with open(progress_file, "r") as f:
                            progress_text = f.read().strip()
                        loading_label.config(text=f"Models are still loading...\n{progress_text}")
                        progress["value"] = 30
                        loading_window.update()
                    except:
                        pass

                # Wait for a moment to show the progress
                time.sleep(1.5)
                loading_window.destroy()
                messagebox.showwarning("Please Wait",
                                     "Face recognition models are not loaded.\n"
                                     "Please check that the models folder contains the required model files.")
                return

            # Update progress
            progress["value"] = 30
            loading_label.config(text="Loading face encodings...\nPlease wait...")
            loading_window.update()

            # Load training data with progress update
            start_time = time.time()
            self.load_training_data()
            load_time = time.time() - start_time
            print(f"Training data loaded in {load_time:.2f} seconds")

            # Update progress
            progress["value"] = 60
            loading_window.update()

            print(f"Loaded {len(self.known_face_encodings)} face encodings")
            if len(self.known_face_encodings) == 0:
                print("No face encodings found!")
                loading_window.destroy()
                messagebox.showerror("Error",
                                   "No trained faces found!\n\n"
                                   "Please train face data before starting recognition.\n\n"
                                   "1. Go to 'Train Data' section\n"
                                   "2. Make sure there are images in the 'data' folder\n"
                                   "3. Train the system with your face images")
                return

            # Initialize camera with optimized settings
            progress["value"] = 70
            loading_label.config(text="Starting camera...\nPlease wait...")
            loading_window.update()

            # Try multiple camera backends if available
            camera_backends = [
                (0, cv2.CAP_DSHOW),  # DirectShow (Windows)
                (0, cv2.CAP_ANY),    # Any available
                (0, cv2.CAP_MSMF),   # Microsoft Media Foundation
                (0, 0)               # Default
            ]

            cap = None
            for camera_id, api in camera_backends:
                try:
                    if api == 0:
                        cap = cv2.VideoCapture(camera_id)
                    else:
                        cap = cv2.VideoCapture(camera_id, api)

                    if cap is not None and cap.isOpened():
                        print(f"Camera opened successfully with backend {api}")
                        break
                except Exception as e:
                    print(f"Failed to open camera with backend {api}: {e}")

            if cap is None or not cap.isOpened():
                print("Could not open camera!")
                loading_window.destroy()
                messagebox.showerror("Error", "Could not access the camera!\nPlease check your camera connection and try again.")
                return

            # Optimize camera settings
            progress["value"] = 80
            loading_window.update()

            # Try to set camera properties, but don't fail if they're not supported
            try:
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                cap.set(cv2.CAP_PROP_FPS, 30)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize buffer size
            except:
                print("Warning: Could not set all camera properties")

            # Final progress update
            progress["value"] = 100
            loading_label.config(text="Ready!\nStarting face recognition...")
            loading_window.update()

            # Wait a moment to show completion
            time.sleep(0.5)

            # Close loading window
            loading_window.destroy()

            window_name = "Face Recognition (Press ESC to exit)"
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

            # Add frame rate control variables
            last_process_time = time.time()
            process_every_n_frames = 2  # Process every 2nd frame to reduce CPU usage
            frame_count = 0

            # Initialize status display
            self.status_text = "Ready"
            self.status_color = (0, 255, 0)  # Green

            # Initialize the left side display
            self.update_info_display(None)

            while True:
                ret, frame = cap.read()
                if not ret or frame is None:
                    print("Error: Could not read frame")
                    break

                # Control processing rate to reduce CPU usage
                frame_count += 1
                current_time = time.time()
                should_process = frame_count % process_every_n_frames == 0 or (current_time - last_process_time) > 0.5

                try:
                    # Resize frame for consistent processing
                    frame = cv2.resize(frame, (640, 480))

                    # Only process frames at the controlled rate
                    if should_process:
                        # Update the last process time
                        last_process_time = current_time

                        # Update status
                        self.status_text = "Scanning..."
                        self.status_color = (0, 255, 0)  # Green

                        # Process the frame with face recognition
                        frame = self.recognize(frame)

                    # Always display student information if available (even when not processing frames)
                    if self.display_student_info and self.current_student:
                        # Calculate text positions - place info at top of frame for better visibility
                        text_x = 10
                        text_y = 20  # Increased starting position for better visibility
                        line_height = 35  # Increased line height for better readability

                        # Draw solid background for better visibility
                        overlay = frame.copy()
                        cv2.rectangle(overlay,
                                    (0, 0),
                                    (400, 180),  # Increased size to ensure all text is covered
                                    (0, 0, 0),   # Black background
                                    -1)
                        # Use a more transparent overlay to ensure visibility
                        frame = cv2.addWeighted(overlay, 0.5, frame, 0.5, 0)

                        # Display student information with white text for better contrast
                        # Ensure text is visible by using a brighter color and thicker font
                        cv2.putText(frame, f"ID: {self.current_student['student_id']}",
                                  (text_x, text_y + line_height),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

                        # Make text more visible with thicker font
                        cv2.putText(frame, f"Name: {self.current_student['name']}",
                                  (text_x, text_y + 2*line_height),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

                        cv2.putText(frame, f"Roll: {self.current_student['roll']}",
                                  (text_x, text_y + 3*line_height),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

                        cv2.putText(frame, f"Dept: {self.current_student['department']}",
                                  (text_x, text_y + 4*line_height),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

                    # Display frame
                    cv2.imshow(window_name, frame)

                except Exception as e:
                    print(f"Error processing frame: {e}")
                    continue

                # Check for ESC key
                key = cv2.waitKey(1) & 0xFF
                if key == 27:
                    break

        except Exception as e:
            print(f"Error in face recognition: {e}")
            messagebox.showerror("Error",
                               f"Face recognition error: {str(e)}\n"
                               "Please check the camera and try again.")
        finally:
            if cap is not None and cap.isOpened():
                cap.release()
            cv2.destroyAllWindows()

    def is_cache_valid(self, cache_file, image_files):
        """Check if the cache file is up-to-date by comparing with training images"""
        try:
            # Check cache file modification time
            cache_mtime = os.path.getmtime(cache_file)

            # Get training directory
            training_dir = "data"

            # Check if any image is newer than the cache
            for img_file in image_files:
                img_path = os.path.join(training_dir, img_file)
                if os.path.getmtime(img_path) > cache_mtime:
                    print(f"Found newer image: {img_file}")
                    return False

            # Check if the number of images matches the number of encodings in cache
            # Get unique student IDs from image files
            student_ids = set()
            for img_file in image_files:
                try:
                    parts = img_file.split('.')
                    if len(parts) >= 2:
                        student_ids.add(parts[1])  # Add student ID to set
                except:
                    continue

            # Load cache file to check number of encodings
            data = np.load(cache_file, allow_pickle=True)
            cache_ids = set(data['ids'].tolist())

            # If the sets of student IDs don't match, cache is invalid
            if student_ids != cache_ids:
                print("Student IDs in cache don't match training images")
                return False

            # Cache is valid
            return True

        except Exception as e:
            print(f"Error checking cache validity: {e}")
            return False  # If there's an error, assume cache is invalid

    def create_info_display(self):
        """Create labels for student information display"""
        # Title for the info section
        info_title = tk.Label(self.left_display_frame, text="STUDENT INFORMATION",
                            font=("times new roman", 18, "bold"), bg="black", fg="white")
        info_title.pack(pady=(20, 15))

        # Create labels with appropriate font size for the new dimensions
        label_font = ("times new roman", 20, "bold")
        label_bg = "black"
        label_fg = "white"
        label_pady = 12

        # Student ID
        self.student_id_label = tk.Label(self.left_display_frame, text="ID: ",
                                      font=label_font, bg=label_bg, fg=label_fg)
        self.student_id_label.pack(pady=label_pady, anchor="w", padx=20)

        # Student Name
        self.student_name_label = tk.Label(self.left_display_frame, text="Name: ",
                                        font=label_font, bg=label_bg, fg=label_fg)
        self.student_name_label.pack(pady=label_pady, anchor="w", padx=20)

        # Student Roll
        self.student_roll_label = tk.Label(self.left_display_frame, text="Roll: ",
                                        font=label_font, bg=label_bg, fg=label_fg)
        self.student_roll_label.pack(pady=label_pady, anchor="w", padx=20)

        # Student Department
        self.student_dept_label = tk.Label(self.left_display_frame, text="Dept: ",
                                        font=label_font, bg=label_bg, fg=label_fg)
        self.student_dept_label.pack(pady=label_pady, anchor="w", padx=20)

        # Status label
        self.status_label = tk.Label(self.left_display_frame, text="Status: Waiting",
                                   font=label_font, bg=label_bg, fg="yellow")
        self.status_label.pack(pady=(50, 20), anchor="w", padx=20)

    def update_info_display(self, student=None):
        """Update the student information display"""
        if student:
            # Update with student information
            self.student_id_label.config(text=f"ID: {student['student_id']}")
            self.student_name_label.config(text=f"Name: {student['name']}")
            self.student_roll_label.config(text=f"Roll: {student['roll']}")
            self.student_dept_label.config(text=f"Dept: {student['department']}")
            self.status_label.config(text="Status: Recognized", fg="lime")
        else:
            # Reset to default state
            self.student_id_label.config(text="ID: ")
            self.student_name_label.config(text="Name: ")
            self.student_roll_label.config(text="Roll: ")
            self.student_dept_label.config(text="Dept: ")
            self.status_label.config(text="Status: Waiting", fg="yellow")

    def reset_attendance(self):
        """Reset attendance status to allow marking attendance again"""
        try:
            self.attendance_marked = False
            self.last_detected_id = None
            self.stable_count = 0
            self.current_student = None
            self.display_student_info = False

            # Reset the left side display
            self.update_info_display(None)

            messagebox.showinfo("Reset", "Attendance status has been reset.\nYou can now mark attendance again.")
        except Exception as e:
            print(f"Error resetting attendance: {e}")
            messagebox.showerror("Error", f"Failed to reset attendance: {e}")

if __name__ == "__main__":
    # Check if user is logged in
    from utils.session_checker import require_login

    if require_login("Face Recognition"):
        root = tk.Tk()
        obj = Face_Recognition(root)
        root.mainloop()
    else:
        print("Login required to access Face Recognition.")