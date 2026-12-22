# Retrieval results

50 questions, 579 chunks.

| Method | Hit@1 | Hit@3 | Hit@5 | MRR@10 | Median time per query |
|---|---|---|---|---|---|
| keyword | 34% | 50% | 62% | 0.458 | 1.4 ms |
| vector | 28% | 50% | 62% | 0.432 | 9.0 ms |
| vector + reranker | 50% | 74% | 76% | 0.614 | 595.1 ms |

Reranker's change in MRR@10: +0.182 (95% interval +0.086 to +0.284): a reliable gain.

**Questions the reranker improved**

- What is the smallest thing Kubernetes lets me deploy? (rank 2 to 1)
- My container used more memory than allowed. What kills it? (rank 3 to 1)
- My container keeps crashing. What is the longest Kubernetes waits before trying to start it again? (rank 8 to 7)
- During an update, what share of my desired Pods stays running unless I change the settings? (rank 2 to 1)
- What kind of change makes a Deployment start a new rollout? (rank 2 to 1)
- Is it possible to go back to an older version while a rollout is paused? (rank 7 to 1)
- In what order does a StatefulSet replace its Pods during an update? (rank 2 to 1)
- How do I roll out a new version to only some Pods of a StatefulSet first? (rank 5 to 3)
- How many Pods does a Job run at once when I leave parallelism out? (rank 5 to 3)
- What is the only thing I have to fill in under a Job's spec? (rank 8 to 1)
- How often does the CronJob controller look for work? (rank 3 to 2)
- What happens when a CronJob has missed over a hundred runs? (rank 6 to 3)
- Which network protocol does a Service use unless told otherwise? (rank 8 to 1)
- Which ports can a NodePort Service be given by default? (rank 2 to 1)
- How do I point a Service at an outside DNS name? (rank 9 to 5)
- With no policies at all, which traffic can reach my Pods? (rank 4 to 1)
- Are Secrets encrypted out of the box? (rank 3 to 1)
- How can I write a Secret without encoding the values myself? (rank 7 to 1)
- What happens to a dynamically created volume when its claim is removed? (rank 8 to 1)
- Can two claims share one PersistentVolume? (rank 8 to 6)
- How long after a machine goes silent does Kubernetes begin evicting its Pods? (rank 4 to 2)
- How often are unused images cleaned up? (rank 4 to 1)
- Which namespace holds the objects that record node heartbeats? (rank 4 to 2)

**Questions the reranker made worse**

- How long must a container run cleanly before the crash delay goes back to the start? (rank 2 to 3)
- Which setting controls how many old ReplicaSets are kept? (rank 1 to 2)
- What number does the first Pod of a StatefulSet get? (rank 1 to 2)
- Can I put the time zone inside the schedule string? (rank 1 to 2)
- What share of broken machines in a zone makes Kubernetes slow down evictions? (rank 2 to 3)
