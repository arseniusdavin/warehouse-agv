# Warehouse AGV

Path planning and control for a small automated guided vehicle (AGV) that stores and picks items in a warehouse. Made for my Master's thesis at Universitas Diponegoro (UNDIP).

The warehouse is a graph of 12 nodes, A to L. The car starts at L, drives to a node to store or pick an item, and replans when a route is blocked.

![Warehouse map](docs/map.png)

## What is here

| Folder | Contents |
|---|---|
| `simulation` | A*, D* and D* Lite run on random store and pick orders |
| `control` | Plans routes with D* Lite and sends them to the car through Firebase |
| `firmware` | ESP32 code: follows lines, reads RFID tags at the nodes and carries out the turns |

## Run a simulation

```
pip install -r requirements.txt
python simulation/d_star_lite.py
```

Use `d_star.py` or `a_star.py` for the others. Each one tries different mixes of store and pick orders and saves the results as a spreadsheet in the current folder.

- D* and D* Lite block a random edge on most trips and print the new route. The spreadsheet records the planned cost of each trip before the block.
- The D* version here is also based on D* Lite's two-value search, without its key adjustment.
- A* uses an earlier map with different travel times and no blocked routes, so do not compare its costs directly with the other two.

## Drive the car

1. Create a Firebase Realtime Database and download a service account key. Keep the key out of this folder.
2. Set `FIREBASE_CREDENTIALS` to the path of the key file and `FIREBASE_DATABASE_URL` to your database address.
3. In `firmware/agv_car`, copy `secrets.example.h` to `secrets.h` and fill it in. Change the RFID tag IDs at the top of the sketch to match your tags.
4. Install the **MFRC522** and **Firebase** (by Rupak Poddar) libraries and upload the sketch to an ESP32.
5. Run `python control/agv_control.py`.

The firmware reads the database without signing in, so the database must be in test mode. Use it only for testing and close the rules afterwards.

## Car pins

| Part | GPIO |
|---|---|
| Line sensors: left, middle, right | 15, 35, 22 |
| RFID: SDA, SCK, MOSI, MISO, RST | 5, 18, 23, 19, 4 |
| Left motor: enable, in 1, in 2 | 12, 25, 26 |
| Right motor: enable, in 1, in 2 | 14, 32, 33 |

## Status

I cleaned up the firmware for this repo. This version compiles, but it has not been tested on the real hardware since then.

## License

MIT. See [LICENSE](LICENSE).
