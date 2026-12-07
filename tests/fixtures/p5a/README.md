# Synthetic P5A sources

Every record here is fictitious. The minimal CSV establishes date and directed shipment identity without prices. The representative freight CSV covers two carriers, equivalent modes, two directions, metric and US units, separately labeled charges, and different completion and duration observations. It is suitable for P5B reference development once the owner approves the P5A handoff.

The exceptions CSV contains a negative adjustment, explicit zero, blank charge, exact and conflicting duplicate shipment identifiers, and a missing destination. Tests generate small XLSX packages from explicit cells, as well as alternate encodings, malformed CSV, ambiguous dates and currency, unsupported workbook structures, and bounded resource cases. No customer material is used.
