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
A check on the final reply can't undo a record that has already changed.
We have not seen this failure here, because we run no live agents yet.

## What we would adopt

Everything in this section is our own design. The source does not show it.

1. **Permission levels.** Versioned config gives every tool one level:
   - `read`: returns data and changes nothing.
   - `draft`: prepares a change that has no effect until a person applies it.
   - `write-with-approval`: takes effect only after a named person approves that exact call.
   - `never`: always refused.
2. **Closed by default.** A tool that is not in the config is `never`. So is any tool for payments, credentials or controlled data, until an accepted ADR says otherwise.
3. **A gateway in plain code.** Every tool call goes through it. It checks the tool's level, the arguments against a schema, and whether this user may reach this record. If a check fails, errors or times out, the call is refused.
4. **No way around the gateway.** Only the gateway holds the tool credentials. The agent process has none, and has no network route to the tools.
5. **Approval of the exact call.** The gateway stores the tool and arguments that the person approved. If either changes, the approval is void. Each approval works once and expires.
6. **Caps on each run.** Config limits the steps, tool calls and spend. The gateway counts them and ends the run at the limit.
7. **Logs outside the agent.** The gateway records every call, its arguments and the decision, and sends the record to a log store that the agent can't change. It removes credentials first. Access to the log follows the same data rules as the tools.
8. **Outside text is data.** User messages, retrieved text and tool responses can't change a level, a cap or an approval, because only the config and the gateway hold those.

## When a person approves

This does not cover agents that change files on a branch.
The owner approves their pull request, not each edit.
A live agent's write needs approval each time, unless an accepted ADR lets a named, reversible action run without it.

## How code would test it

Each test goes through the gateway with the model replaced by a script:

- Call a tool that is not in the config. It must be refused.
- Call a `write-with-approval` tool without approval. It must be refused.
- Get approval, change one argument, then call. It must be refused.
- Use the same approval twice. The second call must be refused.
- Ask for another user's record. It must be refused.
- Go over each cap. The run must end.
- Stop the gateway. No tool may be reachable.

## What it does not protect against

- A wrong level in the config. The owner reviews that file.
- A person who approves a harmful call without reading it.
- A harmful or false reply that needs no tool call.
- Private data that a `read` tool returns to a user who is allowed to see it.
- Text that persuades the agent to misuse a tool within its level. The levels limit the damage but do not prevent it.
- A fault in the gateway or in a tool behind it.

## Not part of this idea

- Memory between sessions. A live agent keeps none under this standard. P33 applies, and L-0006 covers job history.
- Document retrieval, which is L-0007.
- Building the gateway. This idea adds the standard and the role, not the code.

## Cost

- The owner decides a level for each tool and reviews later changes to the config.
- A person must be available to approve writes, so those actions are slower.
- A project that runs live agents has to build and maintain the gateway.
- A project with no live agents pays nothing.
