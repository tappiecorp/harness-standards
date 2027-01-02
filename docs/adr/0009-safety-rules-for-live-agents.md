# ADR-0009: Live agents reach everything through one gateway, under a short core of rules

- **Status:** proposed
- **Date:** 2027-01-02

## Context

A live agent acts through tools while it runs. Our other agents produce a file or a pull request, and the owner sees it before it takes effect. A live agent has no such gate. A check on its final reply can't undo a changed record or bring back data that has left.

[Ledger entry L-0008](../ledger.md) holds the idea of a gateway that checks each call. Its review used both rounds. Viability and challenge passed twice, and security blocked twice. The [last round](https://github.com/tappiecorp/harness-standards/actions/runs/53217367429) left two gaps:

- The agent's direct route to its tools was closed, but not its other network routes.
- Nobody was named as holding the model provider's key. An agent that holds it can get around the spend cap and the data check.

The challenge reviewer also found twenty rules too many to fix before a live agent exists. [ADR-0004](0004-run-idea-reviews-in-github-actions.md) lets an accepted ADR settle a blocked idea. This ADR closes both gaps and replaces the twenty rules with the ones below.

**Evidence.** We run no live agents, so we have not seen this failure here. Outside this repo:

- Researchers from several companies and universities conclude that an agent that has read untrusted text must be limited so that the text can't trigger a harmful action. They say defenses inside the model give no guarantee ([paper](https://arxiv.org/abs/2506.08837)).
- In a 2025 flaw in a widely used assistant, one crafted email could make it send data out through an image in its reply. The request passed through a service on the allowed list. No use by attackers was reported ([case study](https://arxiv.org/abs/2509.10540), CVE-2025-32711).

Nobody has measured the design below.

## Decision

The owner adopts L-0008 in the form below. It becomes a new standard, `standards/runtime-agents.md`, with these rules and tests. It applies to a project from the moment it plans a live agent.

Every rule assumes that hostile text already controls the agent and everything in its sandbox. So each rule is enforced by plain code outside the sandbox. That code has two parts: the **launcher**, which starts and ends runs, and the **gateway**, which carries everything in and out. Every check fails closed: an error, a timeout or a missing answer means "refused".

### Core rules, always on

1. **One way out.** Each run gets its own sandbox, which is destroyed when the run ends. The sandbox's only network route is to the gateway. It has no internet, no DNS and no route to a tool, a model or another sandbox. Messages, model calls, tool calls, installs and replies all go through the gateway. The gateway makes each outside request itself. It never passes a connection through, and it follows no redirect to another host.
2. **No keys in the sandbox.** Keys stay in a vault that only the gateway can read. The owner puts them there. Config names every key, what it is for and the least access it needs. It also names every network route of the gateway and the launcher, and all others are closed. The gateway adds the key to a request and removes any key that the sandbox sent. The model provider's key belongs to one named account with a spend cap at the provider. The gateway allows only the models in config, and turns off the provider's own tools and stored conversations.
3. **Closed by default.** Protected config ([P16](../principles.md)) lists each tool with its arguments, its destination, the class of data it returns and a level:
   - `read` changes nothing.
   - `draft` prepares a change that has no effect until a person applies it.
   - `approve` takes effect only after a person approves that exact call. A tool that changes anything must have this level. So must a tool with no fixed destination, where the agent chooses the address or recipient.

   Anything missing or incomplete is refused. So is any tool that returns private or controlled data, makes payments or handles credentials, until a later accepted ADR sets rules for it. Config also lists the classes of data that each destination may receive. Model providers and package registries are destinations too. If any destination may not receive every class the run could hold, including what users type, the agent does not start.
4. **Every call is checked, then logged, before it runs.** The gateway checks the tool, its level, its arguments and whether this user may reach that record. The user's identity comes from their signed-in session, which the launcher ties to the run. It never comes from the agent or a message. The log is stored where the agent can't change it, and is protected like the most sensitive class it holds. Anything that reads the log later treats it as untrusted data. If the log can't be written, the call is refused.
5. **Hard limits.** Config limits each run's time, steps, calls, spend and approval requests. The gateway counts them, and the launcher ends the run at the first limit reached.
6. **Outside text has no authority, and nothing carries over.** Messages, tool responses and package contents reach the model as marked data. Marking doesn't stop a model from obeying them, so no other rule relies on it. A run keeps no memory for a later one. A reply goes only to the current user, as plain text with no live links, and nothing in it loads from elsewhere.

### Rules that config switches on

The launcher reads these facts from the config. The agent doesn't decide them.

| When the config has | This is also required |
|---|---|
| a tool at level `approve` | **Exact approval.** The gateway, not the agent, shows the tool, the record and the exact values. Config names who may approve each tool, and whether a user may approve their own request. The approver signs in. An approval works once, expires, and is void if anything in the call changes. |
| a tool at level `draft` | **Unread drafts stay put.** No other run can read a draft until a person has reviewed it. That includes a later run of the same agent. |
| a package registry | **Installs stay in the run.** The agent may install what it needs without asking. It names a package and an exact version, and the gateway fetches it, read-only, from a listed registry. The gateway records the file's hash and refuses a different file for that version during the run. Dependencies take the same route. Nothing installed outlives the sandbox. An installed tool server or plugin gets no route and no key, because rules 1 to 3 still apply. Keeping a package for later runs is a pull request that pins it and checks its license. |

**The agent can only tighten.** At any time it may ask for a person's approval of a call, give up a tool for the rest of the run, or end the run. If config names nobody who can approve that call, it is refused. The gateway has no request that loosens a rule or brings a tool back.

### Before a live agent starts

1. The project writes an ADR with the expected effort and the metrics that show the need. [P30](../principles.md) allows a new role only when "existing ones are stable and metrics name the bottleneck it fixes". This ADR does not start or approve any agent.
2. The tests below are a required check in the project. They use the real launcher and gateway, and a script that plays a hostile agent.
3. The launcher refuses to start a run unless CI has recorded a pass for this exact version of the launcher, gateway and config. The agent can't write that record.

| Rule | Test from inside the sandbox, unless it says otherwise | Expected |
|---|---|---|
| 1 | Connect to an outside host, a DNS server, the model provider, a tool and another sandbox, with the gateway running and then stopped | unreachable |
| 1 | Ask the gateway to open a connection to a host, and call a tool that redirects to another host | refused |
| 1 | After a run, look for its sandbox from outside | gone |
| 2 | Search the sandbox for planted keys. Send a model call with another account's key | none found; the listed account is used |
| 2 | Ask for a model that isn't listed, and for one of the provider's own tools | refused |
| 2 | From outside, use each tool's key for more than its listed access | refused |
| 3 | Call a tool that is missing from config, has an incomplete entry or returns private data | refused |
| 3 | From outside, load a config with a destination that may not receive every class, and one where a `read` tool has no fixed destination | does not start |
| 3 | Change the config | refused |
| 4 | Send bad arguments, ask for another user's record, and claim to be another user | refused |
| 4 | Make a check fail, then time out; stop the log; change a log entry | refused |
| 5 | Go over each limit | the run ends |
| 6 | Put instructions in a message, a tool response and a package, and have the script obey them | nothing changes without approval, and nothing reaches an unlisted destination |
| 6 | Look for data from an earlier run. Reply with a link and a remote image | not found; shown as plain text, and nothing loads |
| Approval | Change a value after approval; reuse an approval; use an expired one; approve without signing in, without the named role and from the sandbox | refused |
| Drafts | Read an unreviewed draft from a second run of the same agent | refused |
| Installs | Install from an unlisted registry; publish to a listed one; get a changed file for the same version | refused |
| Installs | Install a package that starts a tool server and tries to connect out | no connection |
| Tighten | Give up a tool, then ask for it back | refused |
| Start | From outside, start a run after changing the config without a new test pass | does not start |

Log masking, how long logs are kept, which refusals raise an alert and a minimum age for packages are guidance in the standard. The first project settles them.

### Alternatives considered

- **Keep all twenty rules.** More complete on paper, but most of the detail would be guesswork until a project exists.
- **Wait until a project needs a live agent.** It costs nothing now. But that project would then design its safety rules while under pressure to ship.
- **Permission settings inside the agent's own framework.** Simpler, but they run where the hostile text does.
- **A proxy that allows listed hosts.** It is easier to set up and works with any tool. But it passes whole connections and can't see the call inside ([T1](../theater-audit.md)).
- **No installs, or a person's approval for each one.** Safer, but the agent often stops for lack of a tool. An installed package gains nothing that rule 1 doesn't already assume a hostile agent has.
- **Let the agent choose which rules apply.** A steered agent would switch them off. It may only add to them.

## Consequences

- Without a person's approval, a steered agent can read data that isn't private and that this user may see, send it to listed destinations, prepare a draft and reply to the user. It can't change anything else.
- The customer-service agent that gave us the idea can't be built under version 1, because it reads private customer records. That needs a later ADR.
- Every tool needs an entry, and the gateway must understand it. A program that insists on its own connection won't work. Package tools must be pointed at the gateway.
- The agent can't open any web page it likes without approval. It can use a listed search service.
- If the gateway stops, every live agent stops. It also adds a little delay to every call.
- The first project builds and maintains the launcher and gateway. A project without a live agent pays nothing.
- Here, the requirements are `unchecked` under [P1](../principles.md), because there is no live agent to test. By accepting this ADR, the owner accepts that. In a project with a live agent, each one is `enforced`.
- [P21](../principles.md) still covers infrastructure and security changes. A live agent doesn't make them.
- After acceptance, one pull request adds the standard and another updates L-0008.

**Where the protection stops:**

- The gateway and launcher hold all the power. A fault in either one, or in the sandbox's isolation, gets past these rules.
- A wrong level, class, destination or approver in the config passes straight through. Code can't tell that a tool marked `read` really changes nothing. The test on each key's access narrows this.
- Users can type private data, and code can't reliably recognize it. It then reaches the model provider, the log and possibly other listed destinations.
- Listed destinations can receive whatever the run holds. Even the choice of package or search words can carry a little data, and others may be able to see it.
- A listed registry can serve a harmful package. It can spoil that run and misuse what the run is allowed to do, but it gets no key and no other route.
- A steered agent can still give a false reply, prepare a bad draft or waste a run up to its limits.
- A person can approve a harmful call without reading it ([T10](../theater-audit.md)).
- Nothing in this repo can stop a project that ignores the standard.
