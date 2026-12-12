# Requirements and compatibility scope

The public ISO targets **amd64/x86_64 PCs**. It is not an ARM image or an Apple
Silicon operating system. A Mac can write a USB for a PC; this does not establish
Mac hardware support.

| Resource | Project guidance | Evidence limit |
|---|---|---|
| RAM | 8 GB target; 16 GB preferred | Not a benchmarked minimum. |
| USB | Disposable 16 GB or larger drive | The entire selected drive is erased. |
| Internal storage | 128 GB target; 500 GB preferred | Installation planning guidance, not a measured minimum; back up and verify the target disk. |
| Firmware | Record UEFI/Legacy and Secure Boot state | No universal firmware claim; Secure Boot is unverified. |
| GPU, network, peripherals | Evaluate on spare/test hardware | No certified compatibility matrix exists. |

Historical installer UI thresholds are not measured desktop minimums. Free RAM,
graphics support and storage needs vary with workload. Use [Getting started](GETTING-STARTED.md)
for live evaluation and [hardware reporting](HARDWARE.md) to document results.
