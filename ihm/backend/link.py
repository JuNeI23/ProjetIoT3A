"""Liaison avec la passerelle ESP8266 (USB série, un JSON par ligne) ou simulateur."""
import json
import logging
import random
import time

log = logging.getLogger("link")


class SerialLink:
    def __init__(self, port, baud=115200):
        self.port, self.baud, self.serial = port, baud, None

    def send(self, cmd):
        try:
            if self.serial:
                self.serial.write((json.dumps(cmd) + "\n").encode())
        except OSError as e:
            log.warning("envoi impossible : %s", e)

    def run(self, store):
        import serial  # pyserial

        while True:
            try:
                with serial.Serial(self.port, self.baud, timeout=1) as s:
                    self.serial = s
                    while True:
                        line = s.readline()
                        if not line:
                            continue
                        try:
                            msg = json.loads(line)
                            if msg["type"] == "state":
                                store.state(msg)
                        except (ValueError, KeyError, TypeError):
                            log.warning("message ignoré : %r", line)
            except OSError as e:
                log.warning("port série : %s, nouvel essai dans 2 s", e)
                self.serial = None
                time.sleep(2)


class Simulator:
    """Trois faux frigos pour développer sans matériel."""

    def __init__(self):
        self.slots = {1: ["A1", "B2", None], 2: ["C3", None, None], 3: [None, None, "D4"]}

    def send(self, cmd):
        log.info("commande : %s", cmd)

    def run(self, store):
        while True:
            for f, uids in self.slots.items():
                store.state({
                    "type": "state", "fridge": f, "battery": 90 if f != 3 else 15,
                    "temp": round(random.uniform(4.5, 5.5), 1),
                    "slots": [{"slot": i + 1, "present": u is not None, "uid": u} for i, u in enumerate(uids)],
                })
            time.sleep(3)
