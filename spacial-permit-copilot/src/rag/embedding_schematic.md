# MiniLM sentence vector (what we actually run)

One text in, one 384-d vector out. Token embeddings still exist; we average them after the last transformer layer. There is **no logits / classification head**.

```mermaid
flowchart TB
  subgraph input [Input]
    Q["Question or clause text<br/>e.g. Does this unit's exit door meet ..."]
  end

  subgraph tok [Tokenizer]
    T["WordPiece tokens<br/>[CLS] Does unit ##s exit door ... [SEP]<br/>+ pad to batch length"]
  end

  subgraph enc [AutoModel encoder — MiniLM-L6]
    E["Token + position embeddings<br/>one vector per token, 384-d"]
    L1["Transformer block 1<br/>self-attention + FFN"]
    L2["Blocks 2 … 5"]
    L6["Transformer block 6 — LAST LAYER"]
    H["last_hidden_state<br/>shape: tokens × 384<br/>contextual vector per token"]
    E --> L1 --> L2 --> L6 --> H
  end

  subgraph pool [Pooling we wrote]
    M["Attention mask<br/>drop pad tokens"]
    AVG["Mean pool<br/>sentence = average of real token vectors"]
    N["L2 normalize<br/>||v|| = 1"]
    M --> AVG --> N
  end

  subgraph out [One sentence embedding]
    V["v ∈ R^384"]
  end

  Q --> T --> E
  H --> M
  N --> V
```

Logits would sit **after** `last_hidden_state` (a linear layer → vocab or classes). We never add that. `AutoModel` stops at hidden states.

```mermaid
flowchart LR
  H["last_hidden_state<br/>per token"] --> P["mean pool + L2<br/>THIS is our embedding"]
  H -.-> X["linear → logits<br/>NOT used"]
```

## Retrieval

Each of the 32 clauses was encoded the same way and stored as rows of `self.matrix` (32 × 384). A question becomes `q` (384,). Score is cosine = dot product because vectors are unit length.

```mermaid
flowchart LR
  Q2["question text"] --> ENC["same MiniLM + mean pool"]
  ENC --> QV["q  384-d, ||q||=1"]
  M32["clause matrix<br/>32 × 384"] --> DOT["scores = matrix @ q"]
  QV --> DOT
  DOT --> TOP["top 3 clause IDs"]
```

Code: `MiniLMEncoder.encode` and `ClauseIndex.search` in `src/rag/index.py`.
