import urllib.parse
import webbrowser


def open_google_earth(location: str = "") -> str:
  """Open Google Earth in the default browser, optionally searching a location."""
  if not location or not location.strip():
    url = "https://earth.google.com/web/"
    webbrowser.open(url)
    return "Opening Google Earth."

  query = urllib.parse.quote(location.strip())
  url = f"https://earth.google.com/web/search/{query}"
  webbrowser.open(url)
  return f"Opening {location.strip()} on Google Earth."


def open_google_maps(location: str) -> str:
  """Open a location on Google Maps (great backup if Earth takes long to load)."""
  query = urllib.parse.quote(location.strip())
  url = f"https://www.google.com/maps/search/?api=1&query={query}"
  webbrowser.open(url)
  return f"Opening {location.strip()} on Google Maps."


def handle_earth_command(command: str) -> str:
  """Simple router you can call from your Mark 56 main.py voice loop."""
  cmd = command.lower().strip()

  for prefix in ("show me ", "fly to ", "go to ", "find ", "search "):
    if prefix in cmd:
      location = (
          cmd.split(prefix, 1)[1]
          .replace("on google earth", "")
          .replace("in google earth", "")
          .replace("on earth", "")
          .strip()
      )
      return open_google_earth(location)

  return open_google_earth("")


if __name__ == "__main__":
  print(open_google_earth("Pokhara, Nepal"))
