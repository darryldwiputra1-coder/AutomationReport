"""Start Galaxy IMMA Horizon so a phone on the same Wi-Fi can use it.

Run:  python launch_mobile.py          (Windows)
      python3 launch_mobile.py         (macOS / Linux)

Then scan the QR code with the phone camera, or type the printed address
into the phone browser. Press Ctrl+C to stop.
"""
import argparse
import os
import socket
import subprocess
import sys
from pathlib import Path

APP = Path(__file__).with_name("app.py")


def lan_address():
    """Return this computer's address on the local network."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # No packet is sent: connecting a UDP socket only picks the outgoing interface.
        probe.connect(("192.0.2.1", 80))
        return probe.getsockname()[0]
    except OSError:
        return None
    finally:
        probe.close()


def print_qr(url):
    try:
        import segno
    except ImportError:
        print("  (Install the 'segno' package to show a QR code here.)")
        return
    segno.make(url, error="m").terminal(compact=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=8501)
    args = parser.parse_args()

    address = lan_address()
    print("\nGalaxy IMMA Horizon — mobile access\n")
    if address and not address.startswith("127."):
        url = f"http://{address}:{args.port}"
        print(f"  Open on your phone:  {url}\n")
        print_qr(url)
        print("\n  The phone must be on the same Wi-Fi as this computer.")
        print("  If it does not load, allow Python through this computer's firewall.")
    else:
        print("  No Wi-Fi/LAN connection found. Connect this computer to Wi-Fi and retry.")
    print(f"  On this computer:    http://localhost:{args.port}\n")

    command = [
        sys.executable, "-m", "streamlit", "run", str(APP),
        "--server.address", "0.0.0.0",
        "--server.port", str(args.port),
        "--server.headless", "true",
    ]
    try:
        subprocess.run(command, cwd=APP.parent, env=os.environ.copy(), check=False)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
