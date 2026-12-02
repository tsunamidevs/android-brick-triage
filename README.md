# android-brick-triage

A small, dependency-free Python script that tells you what state a non-booting Android phone is in, how much
your data is at risk, and which "fixes" will erase it. It works from any of:

- the exact words on the phone screen (`SW REV CHECK FAIL`, `Can't load Android system`, `dm-verity corruption`...)
- the USB ID the computer sees (`05c6:9008` Qualcomm EDL, `0e8d:2000` MediaTek PreLoader, `04e8:685d` Samsung Download mode...)
- the output of `fastboot getvar all` (finds an unbootable A/B slot and a locked bootloader)

Most data loss on a "bricked" phone happens after the brick: a factory reset, a `fastboot -w`, an Odin
CSC flash or an SP Flash Tool "Format All". This tool's main job is to flag those before you run them.

## Usage

```sh
python3 triage.py "SW REV CHECK FAIL DEVICE: 3 BINARY: 2"
python3 triage.py 05c6:9008            # a USB VID:PID from lsusb or Windows Device Manager
python3 triage.py --usb                # Linux: scan lsusb for known flash/recovery modes
fastboot getvar all 2>&1 | python3 triage.py --getvar -
```

Python 3.8+, no packages. On Windows, the VID and PID are in Device Manager > the device > Properties >
Details > Hardware Ids (for example `USB\VID_05C6&PID_9008` becomes `05c6:9008`).

## States it knows

| State | USB ID | Data risk | Longer write-up |
|---|---|---|---|
| Qualcomm EDL (Emergency Download) mode | `05c6:9008` | Storage is usually intact. Data is lost by tools that flash a full image with erase, or that re-partition. | [guide](https://bootwell.ca/fix/qualcomm-edl-mode-recovery/) |
| MediaTek PreLoader / BROM mode | `0e8d:2000`, `0e8d:0003` | Storage is usually intact. 'Format All + Download' in SP Flash Tool erases everything, including calibration (NVRAM). | [guide](https://bootwell.ca/fix/mediatek-phone-dead-preloader-brom/) |
| Samsung Download (Odin) mode | `04e8:685d` | Flashing full firmware with the HOME_CSC file keeps user data. The plain CSC file wipes it. | [guide](https://bootwell.ca/fix/samsung-odin-fail-download-mode/) |
| Android Fastboot / bootloader mode | `18d1:4ee0`, `18d1:d00d` | Fastboot itself is safe. 'fastboot -w', 'fastboot flashing unlock' and unedited flash-all scripts erase user data. | [guide](https://bootwell.ca/fix/pixel-stuck-on-fastboot/) |
| Odin / Download mode: SW REV CHECK FAIL | - | None by itself; the phone refused the file before writing. | [guide](https://bootwell.ca/fix/samsung-odin-sw-rev-check-fail/) |
| Odin: FAIL! (Auth) | - | None by itself; nothing was written. | [guide](https://bootwell.ca/fix/odin-fail-auth/) |
| Odin: Complete(Write) operation failed | - | A partial write can leave the phone unbootable, but user data usually survives if HOME_CSC was used. | [guide](https://bootwell.ca/fix/odin-complete-write-operation-failed/) |
| Samsung: SECURE CHECK FAIL | - | Data is still there; a full stock flash with HOME_CSC usually restores boot without a wipe. | [guide](https://bootwell.ca/fix/samsung-secure-check-fail/) |
| Samsung: ddi : mmc_read failed | - | High: if the storage chip is failing, every write attempt makes recovery harder. | [guide](https://bootwell.ca/fix/samsung-ddi-mmc-read-failed/) |
| Samsung: An error has occurred while updating the device software | - | Smart Switch emergency recovery and Odin with HOME_CSC usually keep data; Smart Switch 'initialization' wipes. | [guide](https://bootwell.ca/fix/samsung-error-updating-device-software/) |
| Can't load Android system. Your data may be corrupt | - | Data is usually intact. 'Factory data reset' on this screen erases it. | [guide](https://bootwell.ca/fix/cant-load-android-system/) |
| Android 'No command' screen | - | None by itself. | [guide](https://bootwell.ca/fix/android-no-command-screen/) |
| dm-verity corruption / Your device is corrupt | - | User data is separate; a stock reflash can clear the warning without a wipe. A factory reset does NOT fix it. | [guide](https://bootwell.ca/fix/dm-verity-corruption-your-device-is-corrupt/) |
| Xiaomi: The system has been destroyed | - | Data survives until something erases it. MiFlash 'clean all' wipes; unlocking wipes. | [guide](https://bootwell.ca/fix/xiaomi-the-system-has-been-destroyed/) |
| Xiaomi: NV data is corrupted | - | User data is separate, but the wipe options in recovery erase it. | [guide](https://bootwell.ca/fix/xiaomi-nv-data-is-corrupted/) |
| Recovery: E: failed to mount /data (Invalid argument) | - | High if you choose 'Format data': it erases everything permanently. | [guide](https://bootwell.ca/fix/failed-to-mount-data-invalid-argument/) |
| Fastboot: Slot unbootable / Load error | - | Data is on a shared partition; switching or reflashing the slot keeps it, '-w' erases it. | [guide](https://bootwell.ca/fix/fastboot-slot-unbootable-load-error/) |
| Qualcomm CrashDump Mode | - | None by itself. | [guide](https://bootwell.ca/fix/oneplus-qualcomm-crashdump-mode/) |
| Stuck on 'Phone is starting...' | - | Low. Resets erase data. | [guide](https://bootwell.ca/fix/android-stuck-on-phone-is-starting/) |

The longer write-ups are the Bootwell fix guides at https://bootwell.ca/fix/. Patterns and states live in
`states.json` (generated by `gen_states.py`); pull requests with more error strings or USB IDs are welcome.

## Disclaimer

This is general information, not a guarantee. If the phone holds data you cannot lose, stop before any
step that writes to it.

## License

MIT
