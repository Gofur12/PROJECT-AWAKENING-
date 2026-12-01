# Architecture

## Data flow
1. **Perception adapters** (future) normalize external inputs into events.
2. **Global Workspace** holds a bounded set of events and selects salient items.
3. **Cognitive cycle** broadcasts attended items to memory, world-model learning, and metacognitive monitoring.
4. **Self Model** exposes operational state and declared limitations.
5. **Motivation and Action** will later propose and record bounded internal actions.

## Current implementation
The initial prototype contains a coordinator, salience-based workspace, bounded episodic memory, operational self-state, a simple frequency predictor, and prediction-error bookkeeping. It is deliberately deterministic and dependency-free.

## Planned extensions
- SQLite-backed episodic and semantic memory with schema versioning.
- Working-memory decay and retrieval policies.
- Event provenance, timestamps, and typed perception adapters.
- Competing goal proposals and a permission-gated action interface.
- Replayable event logs and experiment instrumentation.

## Design constraint
A shared workspace or self-description is a functional architecture feature. Its presence does not establish phenomenal consciousness.
