# Cutover plan for a 50-branch finance network

**Recommendation** — Start with three branches. Keep the current circuits through each rollback window. Retain hybrid access for sites where suppliers cannot document diverse local access or where the application tests fail.

## Current design

```mermaid
flowchart LR
    B["Branch"] --> M["MPLS WAN"]
    M --> H["Regional hub"]
    U["Remote staff"] --> V["Remote access VPN"]
    V --> H
    H --> P["Private invoice app"]
    H --> F["Internet firewall"]
    F --> S["SaaS and AI"]
```

Remote and branch traffic share a hub. Measure the current hub utilisation, p95 invoice response time, DNS resolution and remote sign-in success during the finance team's busy hour. A shorter path alone is a weak reason to migrate.

## Proposed design

```mermaid
flowchart TD
    A["Carrier A"] --> W["Branch SD-WAN edge"]
    B["Carrier B"] --> W
    W -->|Inspected web traffic| S["Regional security edge"]
    R["Remote user with managed device"] --> S
    I["Identity and device status"] --> S
    S -->|Web and data policy| C["Approved AI tenant"]
    S -->|Per-app access| Z["Private app connector"]
    Z --> P["Invoice app"]
    W -->|Private service prefixes only| T["Cloud transit via IPsec"]
    T --> L["Branch service workloads"]
```

The carrier edges in this diagram represent available links. The two cloud paths have different purposes. Branch infrastructure gets only its approved service prefixes. Staff reach the invoice application through the private connector, including after a WAN change. Keep the user segment out of the private transit route table. A second internet circuit must not create an uninspected web exit.

| Decision | Chosen approach | Trade-off to surface in discovery |
| --- | --- | --- |
| Access | Dual internet after a diversity check | Shared ducts and power can take out both links |
| Remote staff | Bind access to the finance application, role and managed device | An unavailable identity provider may stop new sessions |
| AI traffic | Restrict uploads to a corporate tenant with data checks | During an inspection outage staff need a manual process |
| Legacy applications | Keep approved machine-to-machine routes separate | Extra routing policy and monitoring effort |
| Edge outage | Use a tested secondary inspection point or pause affected traffic | Applications can see new source IPs and sessions may reset |

## Acceptance tests

Run each test at each pilot branch. These are proposed acceptance criteria. The examples in `pilot.py` are synthetic. Never paste production logs or customer data into the repository.

| Owner | Test | Required evidence |
| --- | --- | --- |
| Network | Confirm diverse carriers | Independent physical path and power review |
| Network | Interrupt one test path | Longest gap between successful application transactions at most 5 seconds |
| Application | Replay 100 synthetic invoice reads during a busy period | Finance login succeeds and the 95th fastest response is at most 180 ms. Record failures separately and investigate any failed read before sign-off |
| Security | Sign in remotely and try guest access | Finance user completes MFA. Guest cannot reach the app |
| Security | Submit a marked fictional document before and after failover | Matching policy denial and zero mock deliveries in both cases |
| Operations | Restore previous routing and security policies | Demonstrate the rollback with the branch lead |

Score each branch separately. Any failure in the technical gates triggers rollback at that branch and freezes expansion. Missing evidence holds the next wave. A GO requires the site owner to verify the evidence, including the application test, before entering the corresponding booleans and metrics. Finance approves pricing separately.

## Migration and rollback

| Start month | Singapore | Malaysia | Australia | Purpose |
| --- | ---: | ---: | ---: | --- |
| 1 | 1 | 1 | 1 | One representative site per market |
| 3 | 4 | 6 | 5 | Repeat the pilot at low-risk sites |
| 5 | 5 | 6 | 5 | Add sites with private service dependencies |
| 7 | 5 | 7 | 4 | Migrate the remaining sites only after sign-off |

1. Record the approved routing, DNS, identity and filtering baseline. Assign an owner to each path and confirm that the old circuits remain available.
2. Move a test segment. Validate branch and remote journeys separately, then run the failure scenarios. Keep the previous policy available during the overlap.
3. If a control fails, freeze further migrations. Isolate the affected segment, restore the approved route preferences and corresponding inspection path, then verify DNS and application behaviour.
4. Repeat the blocked upload, guest denial and successful invoice read. Require the application owner and security lead to agree before reopening. Review the cause and rerun the cost model if the overlap grows.

**Troubleshooting example.** If finance logins succeed but protected uploads work only after failover, compare the egress identity, tenant selection and inspection coverage on each path. Pause the cutover until the negative test holds on both.

[Design reference — NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) · [Return to the cost model](README.md)
