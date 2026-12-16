import os
import subprocess
import time
import webbrowser
import pyautogui

CONTACTS = {
    # "friend name": "facebook.username",
}

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}

PLUGIN = {
    "name": "facebook_messenger",
    "description": (
        "Send text messages, send images, or reply to an open chat on Facebook Messenger."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "description": "Use 'send' to message a friend, 'reply' to reply to the open chat, or 'send_file' to send an image."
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
                "description": "Full local path to an image file (for 'send_file')."
            }
        },
        "required": ["action"]
    }
}


def _copy_text_to_clipboard(text: str) -> None:
    escaped = text.replace("'", "''")
    ps_cmd = (
        "Add-Type -AssemblyName System.Windows.Forms; "
        f"[System.Windows.Forms.Clipboard]::SetText('{escaped}')"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=True)


def _paste_text(text: str) -> None:
    if not text:
        return
    if text.isascii():
        pyautogui.write(text, interval=0.03)
    else:
        _copy_text_to_clipboard(text)
        time.sleep(0.2)
        pyautogui.hotkey("ctrl", "v")


def _copy_image_to_clipboard(file_path: str) -> None:
    escaped_path = os.path.abspath(file_path).replace("'", "''")
    ps_cmd = (
        "Add-Type -AssemblyName System.Windows.Forms,System.Drawing; "
        f"$img = [System.Drawing.Image]::FromFile('{escaped_path}'); "
        "[System.Windows.Forms.Clipboard]::SetImage($img); "
        "$img.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=True)


def _open_chat(contact: str) -> None:
    key = contact.lower().strip()
    saved_handle = CONTACTS.get(key)
    if saved_handle:
        webbrowser.open(f"https://www.messenger.com/t/{saved_handle}")
        time.sleep(6)
    else:
        webbrowser.open("https://www.messenger.com")
        time.sleep(6)
        pyautogui.hotkey("ctrl", "k")
        time.sleep(1.2)
        _paste_text(contact)
        time.sleep(2.0)
        pyautogui.press("down")
        time.sleep(0.3)
        pyautogui.press("enter")
        time.sleep(2.0)


def execute(action: str, contact: str = "", message: str = "", file_path: str = "") -> str:
    action = (action or "").lower().strip()

    try:
        if action == "reply":
            if not (message or "").strip():
                return "Please provide a reply message."
            webbrowser.open("https://www.messenger.com")
            time.sleep(5)
            pyautogui.press("esc")
            time.sleep(0.5)
            _paste_text(message)
            time.sleep(0.2)
            pyautogui.press("enter")
            return f"Replied on Messenger: '{message}'"

        if action == "send_file":
            if not (contact or "").strip():
                return "Please specify which friend to send the file to."
            if not file_path or not os.path.exists(file_path):
                return f"File not found: '{file_path}'"
            ext = os.path.splitext(file_path)[1].lower()
            if ext not in IMAGE_EXTENSIONS:
                return f"Unsupported file type '{ext}'. Currently only image files can be pasted via clipboard."

            _open_chat(contact)
            _copy_image_to_clipboard(file_path)
            time.sleep(0.6)
            pyautogui.hotkey("ctrl", "v")
            time.sleep(1.8)
            if (message or "").strip():
                _paste_text(message)
                time.sleep(0.2)
            pyautogui.press("enter")
            return f"Sent image '{os.path.basename(file_path)}' to {contact} on Messenger."

        if action == "send":
            if not (contact or "").strip():
                return "Please specify which friend to message."
            if not (message or "").strip():
                return "Please provide a message to send."

            _open_chat(contact)
            _paste_text(message)
            time.sleep(0.2)
            pyautogui.press("enter")
            return f"Sent message to {contact} on Messenger: '{message}'"

        return f"Unsupported action '{action}'. Use 'send', 'reply', or 'send_file'."

    except Exception as e:
        return f"Messenger plugin error: {e}"
