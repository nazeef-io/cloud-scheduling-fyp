"""Datacenter Model.

Encapsulates the cloud datacenter infrastructure containing the 10 heterogeneous VMs.
"""

from typing import Dict, List, Optional
from src.config import TABLE_5_VM_SPECS
from src.models.vm import VirtualMachine


class Datacenter:
    """Manages the simulated cloud datacenter and its Virtual Machines.

    Default configuration provisioned per IEEE Access 2024 Table 5 (10 VMs, 32,340 MIPS total).
    """

    def __init__(self, vm_specs: Optional[Dict[str, int]] = None):
        specs = vm_specs if vm_specs is not None else TABLE_5_VM_SPECS
        if not specs:
            raise ValueError("Datacenter requires at least one Virtual Machine specification.")

        self.vms: Dict[str, VirtualMachine] = {}
        for vm_id, mips in specs.items():
            self.vms[vm_id] = VirtualMachine(vm_id=vm_id, mips=mips)

    @property
    def vm_list(self) -> List[VirtualMachine]:
        """Ordered list of virtual machines."""
        return list(self.vms.values())

    @property
    def vm_count(self) -> int:
        """Total number of provisioned VMs."""
        return len(self.vms)

    @property
    def total_capacity_mips(self) -> float:
        """Sum of all VM processing capacities in MIPS."""
        return sum(vm.mips for vm in self.vms.values())

    @property
    def total_mips(self) -> float:
        """Convenience alias for total_capacity_mips."""
        return self.total_capacity_mips

    def get_vm(self, vm_id: str) -> VirtualMachine:
        """Retrieve a specific VM by identifier."""
        if vm_id not in self.vms:
            raise KeyError(f"Virtual Machine '{vm_id}' not found in datacenter. Available: {list(self.vms.keys())}")
        return self.vms[vm_id]

    def reset(self) -> None:
        """Reset state of all VMs in the datacenter to idle at t=0.0."""
        for vm in self.vms.values():
            vm.reset()

    def get_earliest_available_vm(self) -> VirtualMachine:
        """Find the VM that becomes available earliest.

        Ties are broken deterministically by VM ID order.
        """
        return min(self.vm_list, key=lambda vm: (vm.available_time, vm.vm_id))

    def get_summary(self) -> List[Dict]:
        """Return list of summary dictionaries for all VMs."""
        return [vm.to_dict() for vm in self.vm_list]

    def __repr__(self) -> str:
        return f"Datacenter(VMs={self.vm_count}, Total_MIPS={self.total_capacity_mips})"
