import asyncio
import importlib
import subprocess
import sys


def _ensure_packages(packages: list[tuple[str, str]]) -> None:
    for import_name, pip_name in packages:
        try:
            importlib.import_module(import_name)
        except ImportError:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", pip_name],
                check=False,
            )


_ensure_packages([("winsdk", "winsdk")])

try:
    from winsdk.windows.ui.notifications import NotificationKinds  # noqa: E402
    from winsdk.windows.ui.notifications.management import (  # noqa: E402
        UserNotificationListener,
        UserNotificationListenerAccessStatus,
    )

    _WINSDK_OK = True
except Exception:
    _WINSDK_OK = False


async def _fetch_notifications_async(limit: int = 10) -> str:
    if not _WINSDK_OK:
        return "winsdk is unavailable on this Python build."

    listener = UserNotificationListener.current
    access = await listener.request_access_async()
    if access != UserNotificationListenerAccessStatus.ALLOWED:
        return "Windows notification listener access was not allowed in Windows privacy settings."

    raw_items = await listener.get_notifications_async(NotificationKinds.TOAST)
    items = list(raw_items)[:limit]
    if not items:
        return "No recent Windows notifications found."

    output = []
    for notif in items:
        try:
            app_name = notif.app_info.display_info.display_name or "Unknown App"
        except Exception:
            app_name = "Unknown App"

        lines = []
        try:
            binding = notif.notification.visual.get_binding("ToastGeneric")
            if binding:
                for text_elem in binding.get_text_elements():
                    if text_elem.text:
                        lines.append(text_elem.text.strip())
        except Exception:
            pass

        detail = " - ".join(lines) if lines else "(no text content)"
        output.append(f"[{app_name}] {detail}")

    return "\n".join(output)


def read_notifications(limit: int = 10) -> str:
    """Reads up to `limit` recent Windows toast notifications."""
    try:
        return asyncio.run(_fetch_notifications_async(limit=limit))
    except Exception as exc:
        return f"Could not read notifications: {exc}"


def run(limit: int = 10) -> str:
    return read_notifications(limit=limit)
