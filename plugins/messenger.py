import os
import time
import subprocess
import webbrowser
import pyautogui

CONTACTS = {
    # "friend name": "facebook.username",
}

PLUGIN = {
    "name": "facebook_messenger",
    "description": (
        "Send text messages, send images/files, or reply to a friend's chat on Facebook Messenger."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "description": "Use 'send' to message a friend, 'reply' to reply to the open chat, or 'send_file' to send an image/file."
            },
            "contact": {
                "type": "string",
                "description": "Friend's name or Facebook username."
            },
            "message": {
                "type": "string",
                "description": "Text message or caption to send."
            },
            "file_path": {
                "type": "string",
                "description": "Full local path to an image or file (only for 'send_file')."
            }
        },
        "required": ["action"]
    }
}

def _open_chat(contact: str):
    saved_handle = CONTACTS.get(contact.lower().strip())
    if saved_handle:
        webbrowser.open(f"https://www.messenger.com/t/{saved_handle}")
        time.sleep(5)
    else:
        webbrowser.open("https://www.messenger.com")
        time.sleep(5)
        pyautogui.hotkey("ctrl", "k")
        time.sleep(1)
        pyautogui.write(contact, interval=0.05)
        time.sleep(1.5)
        pyautogui.press("down")
        pyautogui.press("enter")
        time.sleep(1.5)

def execute(action: str, contact: str = "", message: str = "", file_path: str = "") -> str:
    action = action.lower().strip()

    try:
        if action == "reply":
            webbrowser.open("https://www.messenger.com")
            time.sleep(4)
            pyautogui.press("esc")
            time.sleep(0.5)
            pyautogui.write(message, interval=0.03)
            pyautogui.press("enter")
            return f"Replied on Messenger: '{message}'"

        if not contact.strip():
            return "Please specify which friend to message."

        _open_chat(contact)

        if action == "send_file" and file_path and os.path.exists(file_path):
            # Copies image to Windows clipboard so Ctrl+V attaches it in Messenger
            ps_cmd = (
                f"Add-Type -AssemblyName System.Windows.Forms; "
                f"[System.Windows.Forms.Clipboard]::SetImage([System.Drawing.Image]::FromFile('{file_path}'))"
            )
            subprocess.run(["powershell", "-command", ps_cmd], check=True)
            time.sleep(0.5)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(1.5)
            if message:
                pyautogui.write(message, interval=0.03)
            pyautogui.press("enter")
            return f"Sent file '{os.path.basename(file_path)}' to {contact} on Messenger."

        pyautogui.write(message, interval=0.03)
        pyautogui.press("enter")
        return f"Sent message to {contact} on Messenger: '{message}'"

    except Exception as e:
        return f"Messenger plugin error: {e}"
