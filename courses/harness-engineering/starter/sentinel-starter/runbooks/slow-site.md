# One site is slow or intermittent
One line: find why one site has loss or slowness when the others don't.

1. Compare the site's uplink utilization with its usual pattern. A primary link going quiet while a backup gets busy means traffic moved.
2. Traffic moves when routing changes: check config_history on the site's distribution switch and the core for OSPF cost, interface or route changes.
3. Line up the change time with the first bad monitoring sample. Symptoms that only appear during school hours suggest capacity, not a hard failure.
4. DHCP conflicts and PoE events are common background noise; they don't cause site-wide loss.
