import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import subprocess
import os
import datetime
import smtplib, ssl, random, cv2
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage

SENDER_EMAIL = "ni email id"
SENDER_PASSWORD = "nii 16 digit pswd"

LOG_FILE = "webcam_security.log"
PROJECT_INFO_FILE = "project_info.pdf"

def log_action(action):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] Camera {action}\n")

def check_camera_status():
    try:
        command = [
            "reg", "query",
            "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\CapabilityAccessManager\\ConsentStore\\webcam",
            "/v", "Value"
        ]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if "0x0" in result.stdout:
            messagebox.showinfo("Camera Status", "Camera is currently **DISABLED**.")
        else:
            messagebox.showinfo("Camera Status", "Camera is currently **ENABLED**.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to check camera status.\nError: {e}")

def open_project_info():
    if os.path.exists(PROJECT_INFO_FILE):
        try:
            os.startfile(PROJECT_INFO_FILE)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file.\nError: {e}")
    else:
        messagebox.showerror("File Not Found", f"The file '{PROJECT_INFO_FILE}' was not found.")

def send_email_with_otp(receiver_email, otp=None, image_path=None):
    msg = MIMEMultipart()
    if image_path and os.path.exists(image_path):
        msg['Subject'] = "⚠️ Wrong OTP Attempt Detected!"
        body = f"Someone entered wrong OTP!\nCaptured at: {datetime.datetime.now()}"
        msg.attach(MIMEText(body, "plain"))
        with open(image_path, "rb") as f:
            img = MIMEImage(f.read())
            msg.attach(img)
    else:
        msg['Subject'] = "Your OTP Code"
        body = f"Your OTP is: {otp}"
        msg.attach(MIMEText(body, "plain"))

    msg['From'] = SENDER_EMAIL
    msg['To'] = receiver_email

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, receiver_email, msg.as_string())

def find_camera_index():
    """
    Attempts to find the index of an available camera.
    Returns the index or -1 if no camera is found.
    """
    for index in range(10):  # Test indices from 0 to 9
        cam = cv2.VideoCapture(index)
        if cam.isOpened():
            cam.release()
            return index
    return -1

def capture_image(filename="intruder.jpg"):
    """
    Captures a picture using the webcam and saves it to a file.
    """
    camera_index = find_camera_index()
    if camera_index == -1:
        messagebox.showerror("Camera Error", "No working camera found.")
        return None
    
    cam = cv2.VideoCapture(camera_index)
    ret, frame = cam.read()
    
    if ret:
        cv2.imwrite(filename, frame)
        cam.release()
        return filename
    
    cam.release()
    return None 

def password_prompt(action):
    email_window = tk.Toplevel(root)
    email_window.title("Enter Email")
    email_window.geometry("300x150")
    email_window.configure(bg="black")
    email_window.transient(root)
    email_window.grab_set()

    tk.Label(email_window, text="Enter your Email:", bg="black", fg="white").pack(pady=10)
    email_entry = tk.Entry(email_window, width=30)
    email_entry.pack(pady=5)
    email_entry.focus_set()

    def send_otp_and_verify():
        receiver_email = email_entry.get()
        if not receiver_email:
            messagebox.showerror("Error", "Email cannot be empty")
            return

        try:
            otp = str(random.randint(100000, 999999))
            send_email_with_otp(receiver_email, otp)
            email_window.destroy()

            otp_window = tk.Toplevel(root)
            otp_window.title("Enter OTP")
            otp_window.geometry("300x150")
            otp_window.configure(bg="black")
            otp_window.transient(root)
            otp_window.grab_set()

            tk.Label(otp_window, text=f"Enter OTP sent to {receiver_email}:", bg="black", fg="white").pack(pady=10)
            otp_entry = tk.Entry(otp_window, width=20)
            otp_entry.pack(pady=5)
            otp_entry.focus_set()

            status_label = tk.Label(otp_window, text="", bg="black", fg="red")
            status_label.pack(pady=5)

            def verify_otp():
                entered_otp = otp_entry.get()
                if entered_otp == otp:
                    try:
                        if action == "disable":
                            subprocess.run(["disable_cam.bat"], check=True, text=True, shell=True)
                            log_action("Disabled")
                            messagebox.showinfo("Success", "Camera Disabled Successfully!")
                        elif action == "enable":
                            subprocess.run(["enable_cam.bat"], check=True, text=True, shell=True)
                            log_action("Enabled")
                            messagebox.showinfo("Success", "Camera Enabled Successfully!")
                        otp_window.destroy()
                    except subprocess.CalledProcessError as e:
                        messagebox.showerror("Error", f"Action failed.\nError: {e}")
                    except FileNotFoundError:
                        messagebox.showerror("Error", "Batch file not found. Ensure 'enable_cam.bat' and 'disable_cam.bat' exist.")
                else:
                    status_label.config(text="❌ Wrong OTP! Intruder alert.")
                    img_path = capture_image()
                    if img_path:
                        send_email_with_otp(receiver_email, None, image_path=img_path)
                    else:
                        messagebox.showerror("Error", "Failed to capture image. Check the camera status.")

            tk.Button(otp_window, text="Verify", command=verify_otp,
                      bg="#e0302b", fg="white", font=("Arial", 12, "bold")).pack(pady=10)

        except Exception as e:
            messagebox.showerror("Email Error", f"Failed to send email.\nError: {e}")

    tk.Button(email_window, text="Send OTP", command=send_otp_and_verify,
              bg="#e0302b", fg="white", font=("Arial", 12, "bold")).pack(pady=10)

def create_main_window():
    global root
    root = tk.Tk()
    root.title("Web Cam Security")
    root.geometry("500x700")
    root.configure(bg="black")

    main_frame = tk.Frame(root, bg="black", padx=20, pady=20)
    main_frame.pack(expand=True, fill="both")

    project_info_button = tk.Button(main_frame, text="Project Info", 
                                    command=open_project_info,
                                    bg="#e0302b", fg="white", font=("Arial", 12, "bold"))
    project_info_button.pack(pady=(0, 20))

    title_label = tk.Label(main_frame, text="WebCam Spyware Security", 
                            bg="black", fg="white", font=("Arial", 20, "bold"))
    title_label.pack(pady=(20, 20))

    try:
        original_image = Image.open("web_Cam.webp")
        resized_image = original_image.resize((250, 250), Image.LANCZOS)
        photo = ImageTk.PhotoImage(resized_image)
        image_label = tk.Label(main_frame, image=photo, bg="black")
        image_label.image = photo
        image_label.pack(pady=(0, 30))
    except FileNotFoundError:
        image_label = tk.Label(main_frame, text="Image not found", bg="black", fg="red")
        image_label.pack(pady=(0, 30))

    action_buttons_frame = tk.Frame(main_frame, bg="black")
    action_buttons_frame.pack(pady=10)

    def open_log_file():
        if not os.path.exists(LOG_FILE):
            with open(LOG_FILE, 'w') as f:
                f.write(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Log file created.\n")
        os.startfile(LOG_FILE)

    tk.Button(action_buttons_frame, text="View Logs", command=open_log_file,
              bg="#e0302b", fg="white", font=("Arial", 12, "bold")).pack(side="left", padx=5)

    tk.Button(action_buttons_frame, text="Check Status", command=check_camera_status,
              bg="#e0302b", fg="white", font=("Arial", 12, "bold")).pack(side="left", padx=5)

    tk.Button(main_frame, text="Disable Camera", command=lambda: password_prompt("disable"),
              bg="#e0302b", fg="white", font=("Arial", 14, "bold"), width=15, pady=8).pack(pady=5)

    tk.Button(main_frame, text="Enable Camera", command=lambda: password_prompt("enable"),
              bg="#e0302b", fg="white", font=("Arial", 14, "bold"), width=15, pady=8).pack(pady=5)

    root.mainloop()

if __name__ == "__main__":
    create_main_window()