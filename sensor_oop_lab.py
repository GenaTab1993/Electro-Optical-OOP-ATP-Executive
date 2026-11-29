import smbus2


class EnvironmentalSensor:
    """Hardware driver interface for the benchtop BME280 environmental sensor."""

    def __init__(self, bus_number=1, device_address=0x77):
        self.bus_number = bus_number
        self.address = device_address
        self.expected_chip_id = 0x60
        self.bus = None

    def connect(self):
        """Open the I2C bus and verify the silicon chip ID register."""
        self.bus = smbus2.SMBus(self.bus_number)
        chip_id = self.bus.read_byte_data(self.address, 0xD0)

        if chip_id != self.expected_chip_id:
            raise RuntimeError(f"Chip ID mismatch: expected {hex(self.expected_chip_id)}, got {hex(chip_id)}")

        print(f"Connected successfully to sensor at {hex(self.address)} (Chip ID: {hex(chip_id)})")

    def read_raw_status(self):
        """Read the internal measurement status register (0xF3)."""
        return self.bus.read_byte_data(self.address, 0xF3)

    def disconnect(self):
        """Release the I2C bus cleanly."""
        if self.bus:
            self.bus.close()
            print("Sensor bus closed safely.")


if __name__ == "__main__":
    lab_sensor = EnvironmentalSensor(bus_number=1, device_address=0x77)
    lab_sensor.connect()
    print("Raw status register:", hex(lab_sensor.read_raw_status()))
    lab_sensor.disconnect()
