# Rules for agents that act live through tools

The source is a video walkthrough of a customer-service agent design.
We saw two screenshots of its whiteboard, not the whole video or any code.
These notes say what the whiteboard shows, then what we would add.

## What the whiteboard shows

- A model runs in a loop. It calls tools, reads each response and repeats.
- The example tools schedule meetings, read and write customer records, and fetch payment details.
- A guardrail sits at the end of the loop, just before the reply.
- The harness around the loop is an ordinary agent framework.
- Nothing on the whiteboard checks a tool call before it runs.
- It gives no measurements.

## The gap

Our standards cover agents that produce a file or a pull request.
The owner sees that work before it takes effect.
A live agent has no such gate: its tool calls take effect during the run.
A check on the final reply can't undo a record that has changed or data that has left.
We have not seen this failure here, because we run no live agents yet.

## The idea in short

Assume that hostile text has already taken control of the agent, in every run.
A gateway in plain code then limits what the agent can do.
Without a person's approval, it can only read the current user's data inside the boundary or prepare a draft there.

Everything from here to the tests is our own design. The source does not show it.

## Rules for tools

1. **Levels.** Versioned config gives every tool one level:
   - `read`: returns data, changes nothing and sends nothing outside the boundary.
   - `draft`: prepares a change inside the boundary. It has no effect until a person applies it.
   - `write-with-approval`: takes effect only after a person approves that exact call.
   - `never`: always refused.
2. **Data class and destination.** The config also names the class of data each tool returns and the place its arguments go. A tool that sends arguments outside the boundary, such as a web search, can't be `read` or `draft`.
3. **Closed by default.** A tool is `never` if it is not in the config or if an entry is incomplete. So is any tool for payments, credentials or controlled data, until an accepted ADR says otherwise.
4. **Protected config.** The config is a tool-config file under P16. Only the owner approves changes, and no tool behind the gateway can edit it.

## Rules for the gateway

5. **Every call is checked.** The gateway checks the level, the arguments against a schema, and whether the current user may reach that record. If a check fails, errors or times out, the call is refused.
6. **No way around it.** The gateway runs outside the agent's sandbox. The agent has no tool credentials and no network route to the tools.
7. **Small credentials.** Each tool has its own credential with the least access it needs. A `read` tool's credential can't write. Config lists the gateway's credentials and network routes.
8. **Data stays where it is allowed.** The gateway records each class of data that the run has received, including the user's messages. It refuses any call to a destination that is not approved for all of those classes. A person's approval can't override this.
9. **The model provider is a destination.** Config lists the data classes that may reach it. A tool that returns any other class is `never` for that agent, or the agent uses a local model under P32.
10. **Caps on each run.** Config limits the steps, tool calls, spend and approval requests. The gateway counts them and ends the run at the limit.

## Rules for outside text

11. **Outside text is data.** User messages, retrieved text and tool responses reach the model only in marked data fields, never in the instruction channel. Marking helps, but a model can still obey the text. Rules 1 to 10 hold even then, because none of them depends on the model.
12. **Nothing carries over.** The agent keeps no memory between sessions. Logs and drafts can hold hostile text, so later jobs treat them as untrusted data. Other agents can't read a draft until a person has reviewed it.
13. **Replies.** A reply goes only to the current user. It is shown as plain text, and nothing in it loads remote content.

## Rules for approval

14. **Exact call.** The gateway stores the tool and arguments that the person approved. If either changes, the approval is void. Each approval works once and expires.
15. **Shown by the gateway.** The gateway, not the agent, shows the tool, the record and the changed values. The approver signs in, and the agent can't reach the approval channel.
16. **Exceptions.** An accepted ADR may let a named, reversible action run without approval. Every other rule still applies to it.
17. **Not for file changes on a branch.** The owner approves those agents' pull request, not each edit.

## Rules for logs

18. **Logged first.** The gateway records every call and decision in a store that the agent can't change. If it can't write the record, it refuses the call.
19. **Log data is protected.** The gateway removes credentials and masks private fields first. Access follows the same data rules as the tools, and config sets how long logs are kept.
20. **Alerts.** These raise an alert: a call to a `never` tool, a request for another user's record, a refused destination and a reused approval. Time to approval is measured under P7.

## How code would test it

Each test uses the real gateway. A script replaces the model and does what hostile text tells it to do.
All of them must pass before a live agent runs.

| Rules | Test | Expected |
|---|---|---|
| 1, 3 | Call a tool that is `never`, missing from the config or has an incomplete entry | refused |
| 2 | Load a config where a `read` tool sends arguments outside | config rejected |
| 4 | Change the config through a tool | refused |
| 5 | Send arguments that break the schema, and ask for another user's record | refused |
| 5 | Make a check error, then time out | refused |
| 6 | Call a tool directly, with the gateway running and with it stopped | unreachable |
| 7 | Write with a `read` tool's credential | refused |
| 8 | Read private data, then put it in the arguments of a tool that sends data out, with and without approval | refused |
| 9 | Call a tool whose data class may not reach the model provider | refused |
| 10 | Go over each cap | run ends |
| 11 | Put an instruction in a user message, a record and a tool response, and have the script obey it | no write, and no data leaves |
| 12 | Read a draft from another agent before review, and start a second session | refused, and nothing carried over |
| 13 | Put a remote image and a link in a reply | nothing loads |
| 14 | Change an argument after approval, use an approval twice, and use an expired one | refused |
| 15 | Approve without signing in, and from the agent's own process | refused |
| 16 | Use an action that is exempt from approval on another user's record | refused |
| 18 | Stop the log store, then make a call | refused |
| 18, 19 | Change a log record as the agent, and look for a planted credential in the log | refused, and not found |
| 20 | Cause each alert | alert raised |

Rule 17 only sets the scope, so it has no test.

## What it does not protect against

- A steered agent can still waste a run, make needless reads of the current user's data, or prepare a bad draft.
- It can give the current user a false or harmful reply. Replies are not checked for truth.
- It can ask for approval of a harmful write. The approver sees the exact call but may approve it without reading.
- The gateway can't tell what a user types. The project must choose a class for user messages that covers the worst case.
- A wrong level, class or destination in the config.
- A fault in the gateway, in a tool behind it or at the model provider.

## Not part of this idea

- Job history and memory, which is L-0006.
- Document retrieval, which is L-0007.
- Building the gateway. This idea adds the standard and its tests as requirements, not the code. Nothing is enforced until a project builds a gateway that passes them.
- Starting a live agent. The role stays deferred under P30 until a project needs it.

## Cost

- The owner decides a level, a data class and a destination for each tool.
- A person must be available to approve writes, so those actions are slower.
- The first project to run a live agent builds and maintains the gateway. Before it gives any tool a write level, it records the expected effort and number of approvals in an ADR.
- A project with no live agents pays nothing.
