# Distributed Consensus: Raft vs Paxos

## Overview
Consensus algorithms allow a cluster of machines to operate as a coherent group that can survive failures of some of its members. Raft was specifically designed to be more understandable than Multi-Paxos by decomposing consensus into three clean subproblems: leader election, log replication, and safety.

## Leader Election and Terms
Raft divides time into monotonically increasing terms. Every node starts as a follower. If a follower receives no AppendEntries heartbeat before its randomized election timeout (typically 150ms to 300ms), it increments its term, transitions to candidate, votes for itself, and broadcasts RequestVote RPCs. Randomized timeouts prevent split votes from repeating indefinitely.

## Log Replication and Commitment
All client writes go through the leader. The leader appends each command to its log and replicates it in parallel using AppendEntries RPCs. Once a majority quorum acknowledges the entry, the leader commits it and applies it to its finite state machine. A leader never overwrites or deletes entries in its own log; followers with conflicting entries are forced to match the leader's log via nextIndex backtracking.

## Split-Brain Prevention
Because both leader election and log commitment require a strict majority (N/2 + 1 nodes), two disjoint partitions cannot both elect leaders simultaneously. When an isolated old leader attempts to commit a write, it fails to reach a quorum, preventing stale writes and split-brain divergence.
