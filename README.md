# Energy Saver App

A small Windows utility that toggles Energy Saver once and exits.

## Requirements

- Windows 11 with Energy Saver support
- Python 3 when running from source

## Run from source

```powershell
python main.py
```

## Use as an executable

Build `main.py` with your preferred Python-to-EXE tool. No AutoHotkey installation or script is required.

## How it works

The app reads the current Energy Saver state from Windows, requests the opposite state through a native Windows notification, and checks that the state changed. It displays an error if the request fails or cannot be confirmed.

The notification interface and registry state are undocumented Windows implementation details. They were tested on this PC but may change in a future Windows update or behave differently on other devices.

## License

This project is available under the [MIT License](LICENSE).
