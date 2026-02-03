"use client";

import { useMemo, useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type Message = {
  role: "user" | "assistant";
  content: string;
  sources?: { path?: string; page?: number; chunk_id?: string }[];
};

export default function Home() {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content:
        "Ask me about your documents. I will answer using page-level citations from the indexed sources."
    }
  ]);

  const lastSources = useMemo(() => {
    const last = [...messages].reverse().find((m) => m.role === "assistant" && m.sources);
    return last?.sources ?? [];
  }, [messages]);

  async function sendQuery() {
    const question = input.trim();
    if (!question) return;

    setInput("");
    setLoading(true);

    setMessages((prev) => [...prev, { role: "user", content: question }]);

    try {
      const resp = await fetch(`${API_URL}/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: question })
      });

      if (!resp.ok) {
        throw new Error(`API error: ${resp.status}`);
      }

      const data = await resp.json();
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer || "No answer returned.",
          sources: data.sources || []
        }
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Something went wrong: ${err?.message || "Unknown error"}`
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container">
      <header className="header">
        <div className="brand">
          <h1>SATHI</h1>
          <p>Hybrid retrieval with page-level citations. Self-hosted.</p>
        </div>
        <div className="badge">Latency target: 2–6s</div>
      </header>

      <section className="panel">
        <div className="card chat">
          <div className="messages">
            {messages.map((m, idx) => (
              <div key={idx} className={`message ${m.role}`}>
                <span className="meta">{m.role === "user" ? "You" : "Assistant"}</span>
                <div>{m.content}</div>
              </div>
            ))}
          </div>

          <div className="inputRow">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about your documents..."
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  sendQuery();
                }
              }}
              disabled={loading}
            />
            <button onClick={sendQuery} disabled={loading}>
              {loading ? "Thinking..." : "Ask"}
            </button>
          </div>
        </div>

        <aside className="card sidebar">
          <h3>Latest Sources</h3>
          <p className="footer">
            These are the sources cited in the most recent answer.
          </p>
          {lastSources.length === 0 && <p>No sources yet.</p>}
          {lastSources.map((s, idx) => (
            <div key={idx} className="source">
              <div><strong>Path:</strong> {s.path || "unknown"}</div>
              <div><strong>Page:</strong> {s.page ?? "n/a"}</div>
              <div><strong>Chunk:</strong> {s.chunk_id ?? "n/a"}</div>
            </div>
          ))}
        </aside>
      </section>

      <footer className="footer">
        Tip: For deep analysis, ask multi-part questions or specify document names to improve retrieval precision.
      </footer>
    </main>
  );
}
