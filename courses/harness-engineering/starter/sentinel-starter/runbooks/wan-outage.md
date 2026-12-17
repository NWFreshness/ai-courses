# WAN or internet outage
One line: decide whether an internet outage is local or the carrier's, and who acts.

1. Is the WAN interface up? Interface down or input errors point local (optics, cabling, our router).
2. Interface up but the BGP hold timer expired and probes fail: the far end stopped answering. That's usually the carrier.
3. Check config_history for the edge router. A change only explains the outage if it touches the WAN interface, routing or the WAN ACL, and comes before the first symptom.
4. If nothing local explains it: open a ticket with the carrier (NorthStar Fiber, circuit NSF-44-1187), note the time BGP dropped, and keep probing.
5. Don't reload routers to "see if it helps": it destroys evidence and rarely fixes a carrier fault.
