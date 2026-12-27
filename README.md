# When should a branch give up MPLS?

A finance team in Kuala Lumpur uses a private invoice application and a cloud AI assistant. Moving the branch to two internet links looks cheaper. Both carriers might still share the same access duct. **Would you sign off on the cutover?**

This Secure Access Service Edge (SASE) case study covers 50 fictional branches across Singapore, Malaysia and Australia. It puts two decisions side by side. The business case estimates cost. The pilot determines whether operations can accept the change.

[Architecture and cutover plan](cutover.md) · [Assumptions](branches.json) · [Tests](test_pilot.py) · [Automated checks](https://github.com/minder1986/enterprise-sase-architecture/actions)

## Run the decision model

Use Python 3.10+ from the project folder. On Windows substitute `py -3` for `python3`. No packages, accounts or network access are needed.

```sh
python3 pilot.py
python3 pilot.py --extra 300
python3 pilot.py --ledger
python3 -m unittest -v
```

| 36 months in SGD | Keep current service | Migrate in four waves | Migrate with an extra S$300 per site per month |
| --- | ---: | ---: | ---: |
| Total cost | 2,970,000 | 2,498,500 | 2,981,500 |
| Savings against baseline | — | 471,500 | −11,500 |
| First month ahead for the rest of the term | — | 13 | None |

At the end of month 7 the transition has consumed **S$108,500 more** than staying put. Budget for that gap before treating the long-run saving as usable cash. An additional S$293 per active site per month is enough to turn the 36-month comparison negative.

## How I would make the decision

```mermaid
flowchart TD
    P["Three pilot branches"] --> V{"Any failed control?"}
    V -->|Yes| R["Roll back the affected cutover"]
    V -->|No| E{"All evidence present?"}
    E -->|No| H["Hold the next wave"]
    E -->|Yes| C{"Costs accepted?"}
    C -->|No| B["Rework the business case"]
    C -->|Yes| G["Authorise the next wave"]
```

`pilot.py` calculates the forecast and evaluates the technical checks independently. The cost decision belongs to the sponsor. If a site fails, the rollout dates and cost projection need revisiting. The model assumes all planned waves proceed.

| Pilot record | Technical decision | Reason |
| --- | --- | --- |
| All checks complete, 3 s failover, 147 ms ERP p95 | GO | Meets this pilot's acceptance thresholds |
| No evidence of last-mile diversity | HOLD | Two invoices cannot prove physical separation |
| Confidential upload reaches the mock sink | ROLLBACK | A functioning application can still break the data policy |

### Check the arithmetic

The existing service costs S$1,650 per site per month. The target costs S$1,250. The schedule produces 1,610 migrated site-months. Deduct S$1,800 per site for setup and one extra month of legacy service per site from the S$644,000 gross saving. Change the fictional amounts in [branches.json](branches.json) to evaluate a different scenario.

The model uses nominal whole SGD and a fixed site allocation for security subscriptions. There is no discounting, tax, traffic growth, early termination fee or currency conversion. Obtain carrier quotes, contract exit terms, seat counts and local access surveys before using a real budget.

### What I would test next

The [SD-WAN replay](https://github.com/minder1986/sdwan-multicloud-connectivity) asks whether voice and invoices should change paths together. The [SSE policy exercise](https://github.com/minder1986/sse-data-protection-lab) tests which uploads reach an AI application. Both are independent simulations. A field pilot still needs real carrier surveys and end-to-end application measurements.

---

[Chris MINDER](https://github.com/minder1986) · Personal lab built with AI assistance. All costs, sites and pilot observations are fictional.
