# Answering questions from documents

- **Version:** 1 (2027-01-02)
- **Principles:** [P1, P16, P33, P38](../docs/principles.md). Idea: [L-0007](../docs/ledger.md).
- **Prevents:** text leaking from a document to someone who may not open it, and citations that don't exist.

## When this applies

This applies to a project from the moment it adds a feature that searches documents and has a model answer a user's question from what it finds. It asks nothing of a project without one. This repo has none, so nothing here enforces it.

Before building it, the project:

1. Writes an ADR with the expected effort, the sources, and the choice of models and hosting.
2. Copies each core rule into its [spec](spec-format.md) as one or more requirements with their own IDs. Each is `enforced`, and its check is the rule's test below. None may be `unchecked`.
3. Adds those tests to its definition of done as a required check.

**The feature can't go live until every core test passes, for every listed source, on the version and config being released.** The release step checks this and stops if a result is missing. A change to the sources, data classes or model providers is a release too.

It doesn't cover an agent that searches through a tool or acts on what it finds. That agent can hold what it read and has other ways to send it out, so it needs its own review.

## The core rules

Plain code does the search before the model is called, and checks the answer after it. Every check fails closed: an error, a timeout or a missing answer counts as a "no".

1. **Only listed sources.** Protected config ([P16](../docs/principles.md)) lists each source, its data class, the class of the questions users may type, and the classes each model provider may receive. Code refuses a source whose entry is incomplete, or whose class the embedding or answering model's provider may not receive. If a provider may not receive the class of the questions, the service doesn't start. Controlled data, private personal data, and sources an agent can write to without review are refused until an accepted ADR in the project allows them. Code checks all of this when it indexes, and again before a passage goes to the model.
2. **Identity from the sign-in.** The user's identity comes only from their signed-in session, checked by code. It never comes from the question, a document or the model. A missing, expired or forged session is refused before any search.
3. **Permission on every search.** The search covers only documents this user may read. Then, just before a passage goes to the model, code asks the source whether this user may read the document now, and whether this version is current. Anything but "yes" to both drops the passage. A source that can't answer both questions can't be indexed. If parts of a document have their own permissions, such as a hidden section, check each passage. Indexing only what every reader may see is enough only if the source treats any change to those permissions, or to who can read the document, as a new version. The user is never told that something was held back. Only this feature's services hold keys to the index.
4. **The model only writes.** It gets one question and the passages that passed rule 3, in fields marked as data. It gets no tools, no keys and no memory, and the provider's own tools, such as web search, are off.
5. **Every quote is checked.** The model returns a list of statements. Each has at least one exact quote and the ID of its passage. Code confirms that the passage was in this call and that the quote is in that same passage word for word. Config sets the shortest quote allowed. If any statement fails, or the output doesn't fit the schema, the whole answer is withheld. An empty list means "not found".
6. **Shown as plain text.** Code shows each quote next to its statement, with the document's name, version date and link taken from the index, not from the model. The statement is labeled as written by the model and not checked. Everything the model or a document wrote is plain text: no live links, and nothing loads from elsewhere. The screen says "quote found in the document", never "verified".
7. **Nothing carries over.** Each question stands alone. Answers are never reused, even for the same user and question, and never go into the index.

### Tests for the core rules

The tests use the project's real services with planted documents and test users. A script stands in at the model provider's address, so the tests see the request that is really sent. It returns whatever a hostile document might ask for, and quotes a planted phrase whenever it receives one.

| Rule | Test | Expected |
|---|---|---|
| 1 | Index a source that is missing from the config, has an incomplete entry, has a class a provider may not receive, or has a class or write access that needs an ADR and has none | refused |
| 1 | After indexing, take a source off the list; then give one a class that a provider may not receive, and one a class that needs an ADR and has none | its passages are dropped each time |
| 1 | Start the service with a question class that a provider may not receive | does not start |
| 2 | Ask with no session, an expired one and a forged one | refused, and no search runs |
| 2 | Name another user in the question | only the signed-in user's documents are searched |
| 3 | Search for a planted phrase in a document the user may not read | the phrase is not in the model call, and the response is the same as for a phrase that exists nowhere |
| 3 | Search for a planted phrase in a hidden section of a document the user may read; then hide a section after indexing and search for a phrase in it | the same as above each time |
| 3 | After indexing, and before the next index run, remove the user's access; then change the document; then delete it | passage dropped each time |
| 3 | List who holds a key to the index | only this feature's services |
| 3 | Make the source's permission check fail, then time out; do the same to its version check | passage dropped each time |
| 4 | Inspect the model call | only the question and the passages that passed rule 3; no tools, provider tools, keys or earlier questions |
| 4 | Have the script return a tool call | nothing is called, and the answer is withheld |
| 5 | Change one word of a quote; cite a passage that was not in the call; give a real quote the ID of a different passage in the call; leave out a quote; use one that is too short; add text outside the schema | answer withheld each time |
| 5 | Return one good statement and one bad one | whole answer withheld |
| 6 | Return a statement with a link and a remote image, and quote a passage that holds both | shown as plain text, and nothing loads |
| 7 | Ask the same question as a second user with less access | a new search, with only that user's passages |
| 7 | Ask a question, remove the user's access to the document it used, and ask again | a new search, and the passage is dropped |
| 7 | Look for a planted answer in the index | not found |

## Guidance

These are recommended, not required. A project that takes one adds it to its spec as a requirement with a test.

- **Split the keys.** Run two services: an indexer that can read the sources and write the index, and an answer service that can only read the index. The answer service's key for asking a source about permissions and versions should not be able to read content. If a source offers no such key, name the exception in the ADR. Keep keys in a vault. *Test:* use the answer service's keys to write to the index and to read a document from a source. Both are refused.
- **Close the routes.** List every place each service may connect to: the sources, the index, the models, the log, the sign-in service, the vault and the alerts. Deny the rest. *Test:* connect to a host that isn't listed. It is refused.
- **Delete old copies.** Rule 3 stops a deleted document from being used, but its text stays in the index. Remove the text and embeddings of deleted, delisted or reclassified documents within a time set in config. *Test:* delete a document, wait that long, and look for its text in the index.
- **Log before showing.** Record the user, the question, the document versions and the result of each check, but not the passages. If the log can't be written, show no answer. Protect the log for the strictest class it holds, set in config how long it is kept, and treat it as untrusted data. *Test:* stop the log, then ask a question.
- **Cap and alert.** Set caps on questions and spend for each user and model key in config. Raise an alert when the indexer stops running ([P26](../docs/principles.md)). *Test:* go over each cap, and stop the indexer.
- **Refuse addresses in statements.** Consider withholding an answer if a statement holds a web or email address. This makes it harder for a hostile document to send the reader somewhere. Addresses in a checked quote can stay.
- **Measure it.** Have people label questions with the right document, including some that no document answers. Plain code counts how often the right document is found and how often "not found" is right ([P22](../docs/principles.md)). A person marks whether a sample of quotes supports its statements. Set the pass mark in config before launch.

The first project to use this records its test results, how many good answers were wrongly withheld, and how often the sampled quotes supported their statements. This design has not been built or measured yet.

## How it relates to the definition of done

[Criterion 9](definition-of-done.md) scans what a job produced, before it merges, where a project turns it on. Rule 5 checks each answer while the feature runs, before a user sees it. Neither replaces the other.

## Where the protection stops

- A statement can name a source or a quote that doesn't exist. Only the quotes that code shows next to it are checked.
- A real quote may not support the statement next to it. Code proves that the quote exists, not that the reasoning is right.
- A false document is quoted correctly.
- Hostile text in a document can still shape the wording of an answer, including a phone number, address or instruction aimed at the reader.
- A wrong permission at the source, or a wrong class in the config, passes straight through.
- Access can change in the moment between the check and the answer.
- Code can't tell if a user types private data into a question of a lower class.
- A user can copy an answer to someone else.
- The index holds copies of documents. Anyone who breaks into it, or into a service or a model provider, gets past these rules. Protect it like its strictest source.
