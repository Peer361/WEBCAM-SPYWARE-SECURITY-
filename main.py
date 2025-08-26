#
# **WEBCAM SPYWARE SECURITY PROJECT - FINAL VERSION**
#
# This script is the complete application with all requested features.
# It includes functionalities for:
# - Password-protected camera enabling/disabling
# - Checking camera status
# - Logging all actions to a file
# - Opening a "Project Info" PDF file
# - Changing the password
#
# Prerequisites:
# 1. Install Python and the Pillow library (`pip install Pillow`).
# 2. Create `disable_cam.bat` and `enable_cam.bat` in the same directory.
# 3. Create a PDF file named `project_info.pdf` for the "Project Info" button to open.
# 4. Ensure you run this script as an administrator.
#

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import subprocess
import os
import datetime


SECRET_PASSWORD = "your_secret_password"  
LOG_FILE = "webcam_security.log"
PROJECT_INFO_FILE = "project_info.pdf"


def log_action(action):
    """
    Writes a timestamped action to the log file.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] Camera {action}\n")


def check_camera_status():
    """
    Checks the Windows Registry to determine the camera's current status.
    """
    try:
        
        result = subprocess.run(
            [
                "reg", "query",
                "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\CapabilityAccessManager\\ConsentStore\\webcam",
                "/v", "Value"
            ],
            capture_output=True,
            text=True,
            shell=True,
            check=False
        )
        
       
        if "0x0" in result.stdout:
            messagebox.showinfo("Camera Status", "Camera is currently **DISABLED**.")
        else:
           
            messagebox.showinfo("Camera Status", "Camera is currently **ENABLED**.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to check camera status.\nError: {e}")


def open_project_info():
    """
    Opens the 'project_info.pdf' file using the default application.
    """
    if os.path.exists(PROJECT_INFO_FILE):
        try:
            os.startfile(PROJECT_INFO_FILE)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file.\nError: {e}")
    else:
        messagebox.showerror("File Not Found", f"The file '{PROJECT_INFO_FILE}' was not found.\nPlease make sure it exists in the same directory.")


def change_password():
    """
    Creates a new window to change the application's password.
    """
    global SECRET_PASSWORD
    password_window = tk.Toplevel(root)
    password_window.title("Change Password")
    password_window.geometry("350x250")
    password_window.configure(bg="black")
    password_window.transient(root)
    password_window.grab_set()

    tk.Label(password_window, text="Enter Old Password:", bg="black", fg="white").pack(pady=(10,0))
    old_password_entry = tk.Entry(password_window, show="*", width=30)
    old_password_entry.pack(pady=5)

    tk.Label(password_window, text="Enter New Password:", bg="black", fg="white").pack()
    new_password_entry = tk.Entry(password_window, show="*", width=30)
    new_password_entry.pack(pady=5)
    
    tk.Label(password_window, text="Confirm New Password:", bg="black", fg="white").pack()
    confirm_password_entry = tk.Entry(password_window, show="*", width=30)
    confirm_password_entry.pack(pady=5)
    
    status_label = tk.Label(password_window, text="", bg="black", fg="red")
    status_label.pack(pady=5)

    def on_change():
        global SECRET_PASSWORD
        
        old_pw = old_password_entry.get()
        new_pw = new_password_entry.get()
        confirm_pw = confirm_password_entry.get()

        if old_pw != SECRET_PASSWORD:
            status_label.config(text="Incorrect old password.")
        elif new_pw != confirm_pw:
            status_label.config(text="New passwords do not match.")
        elif not new_pw:
            status_label.config(text="New password cannot be empty.")
        else:
            SECRET_PASSWORD = new_pw
            messagebox.showinfo("Success", "Password changed successfully!")
            password_window.destroy()

    tk.Button(password_window, text="Update Password", command=on_change,
              bg="#e0302b", fg="white", font=("Arial", 12, "bold")).pack(pady=10)

#  Main Application_window
def create_main_window():
    """
    Creates the main GUI window for the application.
    """
    global root
    root = tk.Tk()
    root.title("Web Cam Security")
    root.geometry("500x700")
    root.configure(bg="black")
    
    main_frame = tk.Frame(root, bg="black", padx=20, pady=20)
    main_frame.pack(expand=True, fill="both")

 
    project_info_button = tk.Button(main_frame, text="Project Info", 
                                    command=open_project_info,
                                    bg="#e0302b", fg="white", font=("Arial", 12, "bold"),
                                    relief="ridge", bd=2, padx=10, pady=5)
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
        """Opens the log file, creating it if it doesn't exist."""
        if not os.path.exists(LOG_FILE):
            with open(LOG_FILE, 'w') as f:
                f.write(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Log file created.\n")
        os.startfile(LOG_FILE)

    view_logs_button = tk.Button(action_buttons_frame, text="View Logs", 
                                 command=open_log_file,
                                 bg="#e0302b", fg="white", font=("Arial", 12, "bold"),
                                 relief="ridge", bd=2, padx=10, pady=5)
    view_logs_button.pack(side="left", padx=5)

    check_status_button = tk.Button(action_buttons_frame, text="Check Status", 
                                    command=check_camera_status,
                                    bg="#e0302b", fg="white", font=("Arial", 12, "bold"),
                                    relief="ridge", bd=2, padx=10, pady=5)
    check_status_button.pack(side="left", padx=5)

    # Connect the button to the new function
    change_password_button = tk.Button(main_frame, text="Change Password", 
                                       command=change_password,
                                       bg="#e0302b", fg="white", font=("Arial", 12, "bold"),
                                       relief="ridge", bd=2, padx=10, pady=5)
    change_password_button.pack(pady=20)
    
    disable_button = tk.Button(main_frame, text="Disable Camera",
                               command=lambda: password_prompt("disable"),
                               bg="#e0302b", fg="white", font=("Arial", 14, "bold"),
                               relief="ridge", bd=2, width=15, pady=8)
    disable_button.pack(pady=5)

    enable_button = tk.Button(main_frame, text="Enable Camera",
                              command=lambda: password_prompt("enable"),
                              bg="#e0302b", fg="white", font=("Arial", 14, "bold"),
                              relief="ridge", bd=2, width=15, pady=8)
    enable_button.pack(pady=5)

    root.mainloop()

# --- Password Prompt and Logic ---
def password_prompt(action):
    """
    Creates a new window to prompt for the password and executes the action.
    """
    password_window = tk.Toplevel(root)
    password_window.title("Enter Password")
    password_window.geometry("300x150")
    password_window.configure(bg="black")
    password_window.transient(root)
    password_window.grab_set()

    password_label = tk.Label(password_window, text=f"Enter Password to {action} camera:", 
                              bg="black", fg="white", font=("Arial", 10))
    password_label.pack(pady=(15, 5))

    password_entry = tk.Entry(password_window, show="*", width=30)
    password_entry.pack(pady=5)
    password_entry.focus_set()

    status_label = tk.Label(password_window, text="", font=("Arial", 10), bg="black", fg="red")
    status_label.pack(pady=5)
    
    def on_ok():
        entered_password = password_entry.get()
        if entered_password == SECRET_PASSWORD:
            try:
                if action == "disable":
                    subprocess.run(["disable_cam.bat"], check=True, text=True, shell=True)
                    log_action("Disabled")  # Log the action
                    messagebox.showinfo("Success", "Camera Disabled Successfully!")
                elif action == "enable":
                    subprocess.run(["enable_cam.bat"], check=True, text=True, shell=True)
                    log_action("Enabled")  # Log the action
                    messagebox.showinfo("Success", "Camera Enabled Successfully!")
                
                password_window.destroy()
            except subprocess.CalledProcessError as e:
                messagebox.showerror("Error", f"An error occurred.\nError: {e}")
            except FileNotFoundError:
                messagebox.showerror("Error", "Batch file not found.")
        else:
            status_label.config(text="Incorrect password. Please try again.")
            password_entry.delete(0, tk.END)

    ok_button = tk.Button(password_window, text="OK", command=on_ok, 
                          bg="#e0302b", fg="white", font=("Arial", 12, "bold"))
    ok_button.pack(pady=10)


if __name__ == "__main__":
    create_main_window()
