# Hardware Connection Evidence

Current hardware: **Master PCB V3 + Sensor PCB V2.2**, using the ESP32-S3 controller.

[pcb_v3/connections.json](pcb_v3/connections.json) records the supplied schematic and PCB file hashes, GPIO assignments, connector pin connections and LED-chain mapping. It is exported connection evidence, not a complete KiCad PCB project.

The GPIO and LED mapping checks in `pi5/tests/pcb_mapping_tests.py` compare the current firmware against this record. Keep it with the project to retain those checks.

See [PCB_Connection_Map.md](../docs/PCB_Connection_Map.md) for the firmware GPIO and ribbon-cable mapping. Earlier PDF references, the connector-only KiCad project and V2 connection evidence have been removed from the working tree; their tracked versions remain in Git history.
