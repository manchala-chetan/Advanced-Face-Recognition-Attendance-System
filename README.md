# Face Recognition Attendance System

An advanced attendance management system using facial recognition technology, built with Python, dlib, OpenCV, and tkinter. This system provides a modern, efficient way to track student attendance using facial recognition.

![System Demo](images/demo.png)

## 🚀 Features

- **Face Detection & Recognition**
  - Hybrid approach using both Haarcascade and dlib for robust face detection
  - Primary detection with dlib's HOG-based face detector
  - Fallback to Haarcascade for challenging lighting conditions
  - Advanced face recognition using dlib's ResNet model
  - High accuracy with confidence threshold optimization
  - Optimized for performance with face encoding caching

![System Demo](images/Demo1.png)

- **Attendance Management**
  - Automatic attendance marking
  - Dual storage: MySQL database & CSV export
  - Time and date stamping
  - Duplicate entry prevention

![System Demo](images/Demo2.png)

- **User-Friendly Interface**
  - Modern GUI built with tkinter
  - Optimized for 1600x940 resolution
  - Comprehensive student management system
  - Intuitive attendance record viewer
  - Easy navigation with consistent UI design


- **Security**
  - Login system with authentication
  - Encrypted database connections
  - Secure attendance records

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/bhanuteja-tech/Advanced-facerecognition-software.git
   cd face-recognition-attendance-system
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Linux/macOS
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   Note: This project requires dlib which may need additional setup:
   - Windows: You might need Visual Studio C++ build tools
   - Linux: Install required development packages (cmake, libx11-dev, etc.)
   - For detailed instructions, see [dlib installation guide](https://github.com/davisking/dlib)

4. **Database Setup**
   ```bash
   # Create MySQL database
   mysql -u root -p
   CREATE DATABASE facialrecognition;

   # Run database setup script
   python create_attendance_table.py
   ```

5. **Configure environment**
   ```bash
   # Create .env file with your database credentials
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=facialrecognition
   ```

## 🏃‍♂️ Running the Application

1. **Start the application**
   ```bash
   python main.py
   ```

2. **First-time setup**
   - Login with default credentials
   - Add student details
   - Capture face data
   - Train the recognition model

## 📚 Usage Guide

1. **Student Registration**
   - Navigate to Student Management
   - Enter student details
   - Capture facial data
   - Save to database

2. **Training the System**
   - Go to Train Data section
   - Click "Train Data"
   - Wait for training completion

3. **Taking Attendance**
   - Select Face Recognition
   - System automatically detects faces
   - Marks attendance in real-time
   - Exports to CSV and database

4. **Viewing Records**
   - Access Attendance Records
   - Filter by date/student
   - Export reports as needed

## 🔧 System Requirements

- Python 3.8+
- MySQL Server
- Webcam/Camera device
- Minimum 8GB RAM recommended (for dlib face recognition)
- 64-bit Operating System
- Display resolution of 1600x940 or higher

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📝 Project Structure

```
face-recognition-attendance/
├── images/                  # Image assets
├── data/                   # Training data and face images
├── models/                 # Face recognition model files
├── attendance.csv          # Attendance records
├── main.py                # Main application
├── face_recognition.py    # Recognition module
├── student.py            # Student management
├── attendance.py         # Attendance handling
├── train.py             # Face training module
├── login.py            # Login system
├── register.py        # User registration
├── db_config.py      # Database configuration
└── requirements.txt    # Dependencies
```


## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenCV community
- dlib library and its developers
- tkinter documentation
- MySQL team

## 📞 Support

For support, please open an issue in the repository.

---
Made with ❤️ by Bhanu Teja