# Reference runner contract: sandboxed per-job agent runners

- **Version:** 0.2 (2027-01-01), reference design. Adapt names, addresses and sizes to your environment; keep the guarantees.
- **Principles:** [P15–P19, P33](../principles.md).

This contract states what a runner platform guarantees to the projects that use it. A consuming project owns which work runs headless, its protected paths, its review tiers and its workflows.

## 1. Trust zones

| Zone | Component | Role | Trust |
|---|---|---|---|
| Control | control host | secrets vault, source-host app key, **dispatcher** (a service, not a CI runner), chat bot | trusted |
| Control | egress proxy | allowlisting forward proxy; the only egress for runner and sandboxes | trusted |
| Control | log sink | receives logs, push-only from the runner tier | trusted |
| Runner | runner host | bare hypervisor: golden image and per-job VMs, nothing else of value | untrusted |
| Sandbox | per-job VMs, one per slot | run one job, then are destroyed | hostile |

Sandbox VMs never run on the hypervisor that hosts the vault and app key.

## 2. Network

- One VLAN (or equivalent) per sandbox slot, isolated at the router, not by host firewall rules on the untrusted hypervisor.
- The runner host bridges sandbox networks with no host IP on them, so a sandbox can't reach its own hypervisor.
- No DHCP or DNS on sandbox networks; addressing and proxy settings come from VM provisioning. The proxy resolves names.
- Default-deny routing, with logging:

| # | Source | Destination | Verdict |
|---|---|---|---|
| 1 | sandbox networks | egress proxy port | permit |
| 2 | sandbox networks | anything else (DNS, NTP, LAN, peer slot, hypervisor) | deny, log |
| 3 | control host | runner host SSH | permit (control → runner only) |
| 4 | runner host | log sink (syslog over TLS) | permit, push-only |
| 5 | runner host | egress proxy port | permit |
| 6 | runner host | rest of control zone | deny, log |
| 7 | control zone | internet (HTTPS) | permit |
| 8 | anything else | any | deny, log |

- Any overlay network (for example a mesh VPN) is excluded from sandboxes, and its policy must deny runner → control. A default allow-all overlay policy silently bypasses the router.

## 3. Egress

- v1: a plain allowlisting forward proxy (CONNECT by hostname), no caching. TLS-intercepting caches are out of scope.
- Allowlist classes keyed on source address: **session** (the model API only; non-essential client telemetry disabled and verified against deny logs), **runner agent** (the source host's documented runner endpoints, re-read and dated at implementation), **build** (package registries, enabled per slot only for the lifetime of a container-build job), **host** and **control**.
- Residual risk, stated: some required endpoints (for example blob storage used for artifacts) can't be narrowed. The allowlist limits drive-by command-and-control and accidents; it is not exfiltration protection. Exfiltration resistance comes from what the sandbox holds (§5).

## 4. Job flow

1. A project workflow is dispatched on the default branch; the job branch is an input. Workflows always run from the default branch's copy.
2. The dispatcher (a service on the control host) polls for queued jobs. No inbound webhook.
3. It mints a single-use, just-in-time runner registration, fetches the default branch's agent settings and hooks at the dispatched commit, reads the session key from the vault, and creates a linked clone of the golden image in a free slot.
4. The default branch's settings and hooks are installed as root-owned managed settings. The session runs unprivileged; container tooling in the VM is rootless. The branch's own agent config is never trusted. Tool (MCP) servers come only from a fixed list, installed the same way and empty by default ([template](../../templates/managed-mcp.json)); adding one is a reviewed change on the default branch. Hooks shape behavior; they are not a security boundary — every rule that matters is also enforced by the dispatcher or CI.
5. Repo in: checkout with a job-scoped read-only token.
6. Commits out: the session writes a git bundle and a schema-valid [handoff](../../standards/handoff.md), uploaded as job artifacts. Sessions hold no write credential for the source host.
7. The dispatcher validates the bundle: exactly one branch ref matching the job, ancestry from the dispatched commit, nothing outside declared write paths, no protected instruction files, size limits. Then it pushes and opens the PR.
8. Teardown only after the dispatcher confirms outputs were received.

For Claude Code, the fixed list is the file `/etc/claude-code/managed-mcp.json` on Linux. With it in place, servers from the repo, the user, plugins and the `--mcp-config` flag don't load. Limits: a session that gains root can change the file, and an app that starts the session, such as an editor, can still register its own servers. The list doesn't judge what a listed server does.

## 5. Credentials

| Secret | Lives | Read by | Exposed if a sandbox is burned |
|---|---|---|---|
| Model API key (sandbox-only, per role, spend-capped) | vault | dispatcher → injected per job | spend up to the cap until rotated |
| Just-in-time runner registration | minted per job | runner agent | nothing reusable |
| Job token (read-only) | issued per job | runner agent | read of this repo for the job's duration |
| Source-host app private key | vault | dispatcher only | not present |
| Control → runner SSH key | control host | dispatcher | not present |

- Long-lived, uncappable credentials (personal subscriptions) are never used in sandboxes.
- Key locations are written down. Vault unseal keys and backup encryption keys are not stored next to the backups or in the lab.

## 6. Sizing, timeouts, failure

- Per-kind VM sizes and hypervisor-enforced hard timeouts, set from measured usage (handoff `usage`), kept in config.
- Global concurrency cap; container-build jobs limited by host memory.
- On failure the VM is shut down and its disk overlay kept for a short, fixed period for offline inspection, then deleted by a timer. Each failure posts what to inspect. If retained overlays are never opened, shorten retention.
- Golden image rebuilt from a pinned digest; current and previous kept for rollback; every job records its image version.

## 7. Logs and evidence

Session and runner logs leave the VM over a host channel (not the network) and are forwarded to the log sink. Transcript, handoff and bundle are job artifacts. Nothing needed for forensics lives only in the sandbox. Two alerts that should never fire in normal operation: any sandbox deny other than an allowlist miss, and any runner → control deny.

## 8. Recovery

Sandboxes: destroy all; nothing is lost. Runner host: reinstall, apply the configuration-management role, rebuild the golden image, rotate its keys — one command after the OS install. Restore and rebuild are tested on a schedule, not assumed.

## 9. Tests before cutover

1. Package managers work through the proxy with no DNS.
2. Rootless container builds complete through the proxy.
3. Managed settings take precedence over a branch's agent config. A tool server that the branch defines, in a file or through a start-up flag, never starts.
4. Proxy deny logs show no unexpected hosts from a full session.
5. Clone-to-ready time and per-kind peak resources measured and recorded.
6. Every deny rule verified by a probe from each tier, including over any overlay network.
