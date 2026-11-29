class SystemNode:
    """Hierarchical node representing an electro-optical system, subsystem, or component."""

    def __init__(self, name, is_critical=True):
        self.name = name
        self.is_critical = is_critical
        self.children = []
        self.passed = True
        self.failure_reason = ""

    def add_child(self, child_node):
        self.children.append(child_node)
        return child_node

    def inject_fault(self, reason):
        self.passed = False
        self.failure_reason = reason

    def run_atp_scan(self, depth=0):
        """Recursively evaluate system nodes; abort downstream checks if a critical parent fails."""
        indent = "  " * depth
        if not self.passed:
            print(f"{indent}[FAIL] {self.name} -> {self.failure_reason}")
            if self.is_critical and self.children:
                print(f"{indent}  [ABORT] Critical failure! Skipping {len(self.children)} child sub-tests to protect hardware.")
            return False

        print(f"{indent}[PASS] {self.name}")
        all_children_ok = True
        for child in self.children:
            if not child.run_atp_scan(depth + 1):
                all_children_ok = False
        return all_children_ok


if __name__ == "__main__":
    root = SystemNode("400G-Optical-Transceiver")

    power_branch = root.add_child(SystemNode("Power-Regulation-Board", is_critical=True))
    power_branch.add_child(SystemNode("3.3V-Digital-Rail"))
    power_branch.add_child(SystemNode("TEC-Driver-Supply"))

    optics_branch = root.add_child(SystemNode("Silicon-Photonics-Engine", is_critical=True))
    optics_branch.add_child(SystemNode("Laser-Channel-1 (1550nm)"))
    ch2 = optics_branch.add_child(SystemNode("Laser-Channel-2 (1552nm)", is_critical=False))

    ch2.inject_fault("Output power 1.2 mW < 4.0 mW spec limit")

    print("=== Running Hierarchical ATP Tree Diagnostic ===")
    overall_status = root.run_atp_scan()
    print(f"\nFinal Module ATP Result: {'PASS' if overall_status else 'FAIL'}")
