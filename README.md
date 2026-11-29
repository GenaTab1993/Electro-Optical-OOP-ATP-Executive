# Electro-Optical OOP & Hierarchical ATP Test Executive

Object-Oriented hardware control and Acceptance Test Procedure (ATP) framework running on Embedded Linux (Raspberry Pi 3B+) with live `I2C` environmental sensor integration.

## System Architecture

* **`sensor_oop_lab.py` (`EnvironmentalSensor`):** Register-level `I2C` hardware abstraction class verifying silicon chip signature (`0x60`) and polling internal measurement status registers (`0xF3`).
* **`optical_bench_oop.py` (`LabInstrument`, `LabPowerSupply`, `LaserDiodeController`):** Inheritance-based instrument drivers enforcing current compliance limits and automated thermal interlock protection.
* **`atp_system_tree.py` (`SystemNode`):** Recursive hierarchical diagnostic tree modeling multi-channel optical subsystems. Automatically aborts downstream sub-tests when a critical parent node (such as power regulation) fails.
* **`lab_test_executive.py` (`AutomatedLabExecutive`):** Integrated station executive combining live hardware polling, thermally interlocked laser testing, tree diagnostics, and automated report generation (`latest_atp_report.txt`).

## Quick Start

```bash
python3 lab_test_executive.py
```
