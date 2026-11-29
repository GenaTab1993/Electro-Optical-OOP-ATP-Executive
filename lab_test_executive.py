from datetime import datetime
from sensor_oop_lab import EnvironmentalSensor
from optical_bench_oop import LabPowerSupply, LaserDiodeController
from atp_system_tree import SystemNode


class AutomatedLabExecutive:
    """Integrated ATP test executive combining live hardware telemetry, laser control, and diagnostic trees."""

    def __init__(self, max_allowed_temp=35.0):
        self.max_allowed_temp = max_allowed_temp
        self.sensor = EnvironmentalSensor(bus_number=1, device_address=0x77)
        self.psu = LabPowerSupply("Keithley-2400", "GPIB0::24", max_current_ma=300.0)
        self.laser = LaserDiodeController(psu=self.psu, max_temp_c=max_allowed_temp)
        self.report_lines = []

    def log(self, message):
        print(message)
        self.report_lines.append(message)

    def run_full_station_atp(self):
        self.log(f"=== Automated Electro-Optical ATP Station Report ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) ===")

        # Verify hardware sensor communication
        self.sensor.connect()
        status_reg = self.sensor.read_raw_status()
        self.sensor.disconnect()

        # Build optical subsystem hierarchy
        root = SystemNode("400G-Optical-Transceiver")
        env_node = root.add_child(SystemNode("BME280-Hardware-Sensor", is_critical=True))
        root.add_child(SystemNode("Power-Regulation-Board", is_critical=True))
        optics_node = root.add_child(SystemNode("Laser-Diode-1550nm", is_critical=True))

        if status_reg & 0x08:
            env_node.inject_fault("Sensor conversion busy flag stuck high")

        # Execute thermally interlocked laser power test
        self.psu.connect()
        power_mw = self.laser.fire_laser(target_current_ma=120.0, ambient_temp_c=24.5)
        self.psu.disconnect()

        if power_mw < 50.0:
            optics_node.inject_fault(f"Low optical output: {power_mw:.2f} mW < 50.0 mW")

        # Run diagnostic tree and export summary report
        self.log("\n--- Hierarchical ATP Tree Results ---")
        passed = root.run_atp_scan()
        final_verdict = "PASS" if passed else "FAIL"
        self.log(f"\nFINAL STATION VERDICT: {final_verdict}")

        with open("latest_atp_report.txt", "w", encoding="utf-8") as report_file:
            report_file.write("\n".join(self.report_lines) + "\n")
        print("\nSaved official report to: latest_atp_report.txt")


if __name__ == "__main__":
    station = AutomatedLabExecutive(max_allowed_temp=35.0)
    station.run_full_station_atp()
