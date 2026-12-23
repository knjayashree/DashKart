# DashKart
Smart checkout cart: items are scanned, the bill updates, the shopper pays (demo payment).

Stack: Python, Flask, SQLite, HTML/CSS.

## Run
    pip install -r requirements.txt
    python app.py
Open http://127.0.0.1:5000

## Status
Scanning is simulated with buttons. `hardware/esp32_rfid.ino` is an untested starter for an ESP32 + MFRC522 reader.
To use it, run Flask with host="0.0.0.0" and replace the demo tags with your real card IDs.

## Screenshots
![Cart](screenshots/cart.png)
![Payment](screenshots/paid.png)
