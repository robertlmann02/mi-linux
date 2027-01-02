# Requirements and compatibility scope

## MI Linux 2027.1 Alpha 1

Desktop and Server support compatible physical computers and virtual machines with a 64-bit Intel or AMD processor and UEFI. For the documented minimal Server installation, provide serial console access at 115200 baud. See [Getting started](GETTING-STARTED.md) and [known issues](KNOWN-ISSUES.md). The estimates below are not Alpha 1 minimums.

## Historical Founder Preview

The Founder ISO targets **amd64/x86_64 PCs**. It is not an ARM image or an Apple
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
