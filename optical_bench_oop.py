class LabInstrument:
    """Base interface for benchtop lab instruments."""

    def __init__(self, name, interface):
        self.name = name
        self.interface = interface
        self.is_connected = False

    def connect(self):
        self.is_connected = True
        print(f"[{self.name}] Connected via {self.interface}")

    def disconnect(self):
        self.is_connected = False
        print(f"[{self.name}] Disconnected safely")


class LabPowerSupply(LabInstrument):
    """Programmable benchtop current source with hardware compliance limits."""

    def __init__(self, name, interface, max_current_ma=500.0):
        super().__init__(name, interface)
        self.max_current_ma = max_current_ma
        self.current_ma = 0.0
        self.output_enabled = False

    def set_current(self, current_ma):
        if not self.is_connected:
            raise RuntimeError(f"[{self.name}] Instrument not connected")
        if current_ma > self.max_current_ma:
            raise ValueError(f"[{self.name}] Safety limit exceeded: {current_ma}mA > {self.max_current_ma}mA")
        self.current_ma = current_ma
        print(f"[{self.name}] Current set to {self.current_ma} mA")

    def enable_output(self, state: bool):
        self.output_enabled = state
        status = "ON" if state else "OFF"
        print(f"[{self.name}] Output is now {status}")


class LaserDiodeController:
    """Laser diode driver controller with thermal interlock protection."""

    def __init__(self, psu: LabPowerSupply, max_temp_c=35.0):
        self.psu = psu
        self.max_temp_c = max_temp_c
        self.threshold_current_ma = 40.0
        self.slope_efficiency_mw_per_ma = 0.85

    def fire_laser(self, target_current_ma, ambient_temp_c):
        print(f"\n--- Laser Firing Sequence (Temp: {ambient_temp_c}°C, Target: {target_current_ma}mA) ---")
        if ambient_temp_c > self.max_temp_c:
            self.psu.enable_output(False)
            print(f"[ALARM] Thermal interlock triggered: {ambient_temp_c}°C > {self.max_temp_c}°C. Output disabled.")
            return 0.0

        self.psu.set_current(target_current_ma)
        self.psu.enable_output(True)

        # Below threshold current, output is limited to spontaneous emission
        if target_current_ma <= self.threshold_current_ma:
            optical_power_mw = 0.1
        else:
            optical_power_mw = (target_current_ma - self.threshold_current_ma) * self.slope_efficiency_mw_per_ma

        print(f"[OPTICAL METER] Measured Output Power: {optical_power_mw:.2f} mW")
        return optical_power_mw


if __name__ == "__main__":
    psu = LabPowerSupply("Keithley-2400", "GPIB0::24", max_current_ma=300.0)
    psu.connect()

    laser = LaserDiodeController(psu=psu, max_temp_c=30.0)
    laser.fire_laser(target_current_ma=120.0, ambient_temp_c=24.0)
    laser.fire_laser(target_current_ma=120.0, ambient_temp_c=33.0)

    psu.disconnect()
