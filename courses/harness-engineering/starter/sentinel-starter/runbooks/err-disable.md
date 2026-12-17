# err-disable: a port shut itself down
One line: find why a switch port went err-disabled and recover it safely.

1. Find the reason: `show interfaces status err-disabled` and the %PM-4-ERR_DISABLE log line name it (bpduguard, psecure-violation, link-flap, udld).
2. bpduguard on an access port means something behind it sent a BPDU: a rogue switch or a loop. On an uplink it almost always means the feature was applied to the wrong port.
3. Check recent config changes on the device before re-enabling anything.
4. Recover with `shutdown` / `no shutdown` on the port only after the cause is removed.
5. Record the change id in the incident ticket.
