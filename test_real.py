from reader import read_circular

# A REAL messy section from the actual SEBI Master Circular (page 42)
real_messy_text = """
17.4. Enhanced obligation on the system auditor:
i. Considering the extensive use of technology by the stock brokers, the system auditor shall verify the following aspects during the audit: Reporting of all technical glitches occurred in the system of SBs to the exchanges as per the requirements. Remedial steps taken by SBs to resolve technical glitches occurred in past 1 year. Capacity planning in proportion to increase in clients/turnover etc.

17.5. Other due diligence by stock exchanges:
i. Exchanges shall carry out due diligence to ensure authenticity of the system audit report. The system audit report submitted by SB/TM shall be validated against the last submitted report.
iii. Stock Exchanges shall prescribe financial disincentive on SBs for instances where serious lacunas found in the system audit process.
v. Stock Exchanges are mandated to submit summary of system audits of SBs/TMs to SEBI on half yearly basis giving details of stock brokers who have carried out the audit.

18.1. It has been decided to put in place an Early Warning Mechanism and sharing of information between Stock Exchanges, Depositories and Clearing Corporations to detect the diversion of client's securities by the stock broker at an early stage.
"""

rules = read_circular(real_messy_text)
print(f"Found {len(rules)} rules in REAL SEBI text:\n")
for r in rules:
    print(f"Clause {r['clause']}: {r['who']} must {r['what']} — {r['how_often']}")