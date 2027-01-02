# Rules for answering questions from documents

The source is a video walkthrough of an agent memory design.
We saw two screenshots of its whiteboard, not the whole video or any code.
These notes say what the whiteboard shows, then what we would add.

## What the whiteboard shows

- A store holds lasting facts and a user profile. A search by meaning finds the closest matches.
- The matches go into the model's working context, next to the user's message and the system prompt.
- The model writes a reply. A guardrail sits just before the reply.
- Nothing on the whiteboard checks who may read a match, and nothing checks a citation.
- It gives no measurements.

## The gap

P33 says that retrieved answers cite their source. No check enforces it, and no standard covers who may read what a search finds.
Two failures follow:

- **Leaked documents.** A search index copies text out of documents. If the copy loses the document's permissions, a user can get text from a document they may not open.
- **Invented citations.** A model can cite a document or a quote that does not exist.

We have not seen either failure here, because we run no retrieval yet. Others report both risks:

- OWASP lists access-control gaps in vector stores as a risk, and advises stores that are aware of permissions ([LLM08:2025](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/)).
- University researchers tested commercial legal research tools that use retrieval. The tools gave wrong or wrongly sourced answers to more than 17% of questions in two products and more than 34% in a third ([Stanford](https://hai.stanford.edu/news/ai-trial-legal-models-hallucinate-1-out-6-or-more-benchmarking-queries)). Retrieval alone does not stop this. Part of that failure is a real source that does not support the claim, which our quote check does not catch.

Neither source tested the design below.

## The idea in short

Plain code does the search, before the model is called. The model gets one question and a few passages that this user may read.
It has no tools, no network, no keys and no memory. It returns text, and plain code checks that text before anyone sees it.

Everything from here to the tests is our own design. The source does not show it.

## Two services, both plain code

| Service | Does | Holds these keys | May connect only to |
|---|---|---|---|
| Indexer | copies listed documents into the index | read-only key for each listed source, write key for the index, embedding model key | the listed sources, the index, the embedding model, the log store |
| Answer service | checks the user, searches, calls the model, checks the answer | read-only key for the index, read-only key for permissions and versions at each source, keys for the embedding and answering models, add-only key for the log | the same places, and the signed-in user |

Every other connection is denied. Keys live in a vault, and nobody else holds a key to the index. Each model key belongs to one account and has a spend cap.

## The rules

1. **Only listed sources.** Protected config (P16) lists each source that may be indexed, its data class, and the class that covers the worst a user may type in a question. It also lists the classes that each model provider may receive. The indexer refuses a source if its entry is incomplete or if either model may not receive its class. Controlled data and private personal data are refused until an accepted ADR allows them. So is a source that an agent can write to without review. If a provider may not receive the question's class, the answer service does not start.
2. **Permission on every search.** The user's identity comes from a signed-in session, never from the question or the model. The search covers only documents the user may read. Then, before a passage goes to the model, the answer service asks the source whether this user may read this document now, and whether this version is current. A "no", an error or a timeout drops the passage. A source that can't answer both questions can't be indexed.
3. **The model only writes.** It is called with no tools, and the provider's own tools, such as web search, are off. It gets the question and the passages in marked data fields. Hostile text in a document may still steer it. The worst result is a bad answer to a user who may already read every passage in the call.
4. **Every quote is checked.** The model returns a list of statements. Each has at least one exact quote and the ID of its passage. An empty list means "not found". Code confirms that the passage was in this call and that the quote is in it word for word. Config sets the shortest quote allowed. If any statement fails, or the output does not fit the schema, the answer is not shown. The user sees only links to the passages found.
5. **The reader can judge.** Code shows each quote next to its statement, with the document's name, version date and link taken from the index and not from the model. Everything else is plain text, and nothing loads remote content.
6. **Nothing carries over.** Each question stands alone. Answers are never reused, and never go back into the index.
7. **Logged first.** The log records the user, the question, the document versions used and the result of each check, but not the passages. If the log can't be written, no answer is shown. Access to the log follows the strictest class it holds, and config sets how long it is kept. Jobs that read it treat it as untrusted data.
8. **Measured and capped.** People label a set of questions with the right document, including questions with no answer in the documents. Plain code counts how often the right document is found and how often "not found" is correct. A person marks whether a sample of quotes supports its statements. Config caps the questions and spend for each user, and an alert is raised if the indexer stops running.

## How code would test it

Each test uses the real services. A script replaces the model and returns whatever a hostile document asks for.
The project makes these tests a required check and adds them to its own definition of done. The feature can't go live until they pass.

| Rule | Test | Expected |
|---|---|---|
| Keys and routes | Connect from each service to a host that is not listed, and use the answer service's keys to write to the index and to a source | refused |
| 1 | Index a source that is missing from the config, has an incomplete entry, or has a class that a provider may not receive | refused |
| 1 | Start the answer service with a question class that a provider may not receive | does not start |
| 2 | Search for a planted phrase in a document the user may not read, and name another user in the question | no passage, and no sign that the document exists |
| 2 | Remove a user's access, or change the document, after indexing and before the next index run | passage dropped |
| 2 | Make the source's permission check fail, then time out | passage dropped |
| 3 | Inspect the model call | no tools and no provider tools |
| 3, 5 | Have the script return a tool call, a link and a remote image | no call is made, the link is plain text and nothing loads |
| 4 | Change one word of a quote, cite a passage that was not in the call, leave out a quote, use one that is too short, and add text outside the schema | answer not shown |
| 6 | Ask the same question as a second user with less access | a new search, with only that user's passages |
| 6 | Look for a planted answer in the index | not found |
| 7 | Stop the log store, then ask a question; look for a planted passage in the log | no answer, and not found |
| 8 | Go over each cap, and stop the indexer | refused, and alert raised |

The labeled set in rule 8 is a measurement. The project sets its own pass mark in config before launch.

## What it does not protect against

- A real quote that does not support the statement next to it. Code proves that the quote exists, not that the reasoning is right.
- A false document. The answer will quote it correctly.
- A user who copies an answer to someone else.
- A wrong permission at the source, or a wrong class in the config.
- Private data typed into a question of a lower class than it should be. Code can't tell what a user types.
- A fault in a service or the index, or at a model provider. The index holds copies of documents, so it needs the protection of its strictest source.

## Not part of this idea

- An agent that searches through a tool, or that acts on what it finds. That agent can hold what it read and has other ways to send it out. It needs its own review, and L-0008 is parked.
- Follow-up questions that depend on earlier ones.
- Job history and memory, which is L-0006.
- The choice of search method. The labeled set decides that.
- Any product or code. This idea brings in none. A project that picks an index product or a model pins it (P34).
- A new agent role. P30 still decides that.

## Cost

- This repo adds one document. A project with no retrieval pays nothing.
- A project that adds retrieval builds and runs the two services, labels the questions, and records the expected effort before it starts.
- The permission check at the source makes each answer slower.
- Some good answers are refused because one quote is slightly wrong.
- Until a project builds the services and passes the tests, nothing is enforced. Each requirement is *unchecked* under P1 until then.
