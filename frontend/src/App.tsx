import { useState, useRef, useEffect } from "react";
import "./App.css";
import { API_ENDPOINTS, API_TIMEOUT } from "./config";

interface Source {
  file: string;
  symbol: string;
  type: string;
  class: string | null;
  start_line: number;
  end_line: number;
}

interface SearchResponse {
  answer: string;
  sources: Source[];
}

interface IndexResponse {
  status: string;
  chunks_indexed: number;
}

function App() {
  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState<string | null>(null);
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [repoPath, setRepoPath] = useState("test-repo");
  const [indexLoading, setIndexLoading] = useState(false);
  const [indexError, setIndexError] = useState<string | null>(null);
  const [indexSuccess, setIndexSuccess] = useState<string | null>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const handleAsk = async () => {
    if (!query.trim()) {
      setError("Please enter a query");
      return;
    }

    setLoading(true);
    setError(null);
    setAnswer(null);
    setSources([]);

    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), API_TIMEOUT);

      const response = await fetch(API_ENDPOINTS.ask, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          query: query.trim(),
          limit: 5,
        }),
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(
          errorData.detail ||
            `API error: ${response.status} ${response.statusText}`
        );
      }

      const data: SearchResponse = await response.json();
      setAnswer(data.answer);
      setSources(data.sources || []);
    } catch (err) {
      const errorMessage =
        err instanceof Error ? err.message : "Unknown error occurred";
      setError(`Failed to query the API: ${errorMessage}`);
      setAnswer(null);
      setSources([]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      handleAsk();
    }
  };

  const handleIndex = async () => {
    setIndexLoading(true);
    setIndexError(null);
    setIndexSuccess(null);

    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), API_TIMEOUT);

      const response = await fetch(API_ENDPOINTS.index, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          repo_path: repoPath,
        }),
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(
          errorData.detail ||
            `API error: ${response.status} ${response.statusText}`
        );
      }

      const data: IndexResponse = await response.json();
      setIndexSuccess(
        `Successfully indexed ${data.chunks_indexed} code chunks.`
      );
    } catch (err) {
      const errorMessage =
        err instanceof Error ? err.message : "Unknown error occurred";
      setIndexError(`Failed to index codebase: ${errorMessage}`);
    } finally {
      setIndexLoading(false);
    }
  };

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  return (
    <div className="app">
      <div className="header">
        <h1 className="title">Code Intelligence</h1>
        <p className="subtitle">
          Ask questions about your codebase and get intelligent answers with source citations.
        </p>
      </div>

      <div className="main-content">
        <div className="search-section">
          <div className="input-group">
            <textarea
              ref={inputRef}
              className="query-input"
              placeholder="Ask a question about the codebase... (Ctrl+Enter to search)"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={loading}
            />
            <div className="repo-path-input-wrapper">
              <label htmlFor="repo-path" className="repo-path-label">
                Repository Path:
              </label>
              <input
                id="repo-path"
                type="text"
                className="repo-path-input"
                value={repoPath}
                onChange={(e) => setRepoPath(e.target.value)}
                placeholder="e.g., test-repo"
                disabled={indexLoading}
              />
            </div>
            <div className="button-group">
              <button
                className="ask-button"
                onClick={handleAsk}
                disabled={loading || !query.trim()}
              >
                {loading ? "Searching..." : "Ask"}
              </button>
              <button
                className="index-button"
                onClick={handleIndex}
                disabled={indexLoading}
              >
                {indexLoading ? "Indexing..." : "Re-index Codebase"}
              </button>
            </div>
          </div>
        </div>

        {indexError && (
          <div className="error-container">
            <div className="error-icon">⚠️</div>
            <div className="error-message">{indexError}</div>
          </div>
        )}

        {indexSuccess && (
          <div className="success-container">
            <div className="success-icon">✓</div>
            <div className="success-message">{indexSuccess}</div>
          </div>
        )}

        {error && (
          <div className="error-container">
            <div className="error-icon">⚠️</div>
            <div className="error-message">{error}</div>
          </div>
        )}

        {answer !== null && (
          <div className="results-section">
            <div className="answer-container">
              <h2 className="answer-title">Answer</h2>
              <div className="answer-text">{answer}</div>
            </div>

            {sources.length > 0 && (
              <div className="sources-container">
                <h2 className="sources-title">Sources</h2>
                <div className="sources-list">
                  {sources.map((source, index) => (
                    <div key={index} className="source-item">
                      <div className="source-header">
                        <span className="source-file">{source.file}</span>
                      </div>
                      <div className="source-details">
                        <div className="source-symbol">
                          <strong>Symbol:</strong> {source.symbol}
                        </div>
                        {source.type && (
                          <div className="source-type">
                            <strong>Type:</strong> {source.type}
                          </div>
                        )}
                        {source.class && (
                          <div className="source-class">
                            <strong>Class:</strong> {source.class}
                          </div>
                        )}
                        <div className="source-lines">
                          <strong>Lines:</strong> {source.start_line}–
                          {source.end_line}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {loading && (
          <div className="loading-container">
            <div className="spinner"></div>
            <p className="loading-text">Searching your codebase...</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;