import { useState } from "react";
import {
  Upload,
  Send,
  FileText,
  Bot,
  CheckCircle,
  Loader2,
  Trash2,
} from "lucide-react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [file, setFile] = useState(null);
  const [uploadedFile, setUploadedFile] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState([]);
  const [chatHistory, setChatHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState("");

  const uploadFile = async () => {
    if (!file) return;

    setUploading(true);
    setUploadMessage("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Upload failed");
      }

      setUploadedFile(data.filename);
      setUploadMessage(`Document indexed successfully — ${data.chunks} chunks`);
    } catch (error) {
      setUploadMessage(`Error: ${error.message}`);
    } finally {
      setUploading(false);
    }
  };

  const askQuestion = async () => {
    if (!question.trim() || loading) return;

    const currentQuestion = question.trim();

    setLoading(true);
    setAnswer("");
    setSources([]);
    setQuestion("");

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: currentQuestion,
          chat_history: chatHistory,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
      }

      setAnswer(data.answer);
      setSources(data.sources || []);

      setChatHistory((prev) => [
        ...prev,
        {
          role: "user",
          content: currentQuestion,
        },
        {
          role: "assistant",
          content: data.answer,
        },
      ]);
    } catch (error) {
      setAnswer(`Error: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const clearChat = () => {
    setQuestion("");
    setAnswer("");
    setSources([]);
    setChatHistory([]);
  };

  return (
    <div className="app">
      <header className="header">
        <div className="logo">
          <div className="logo-icon">
            <Bot size={22} />
          </div>
          <span>DocuMind AI</span>
        </div>

        <div className="status">
          <span className="status-dot"></span>
          AI Online
        </div>
      </header>

      <main className="container">
        <section className="hero">
          <div className="hero-badge">
            <Bot size={15} />
            AI-Powered Documentation Assistant
          </div>

          <h1>
            Understand your
            <span> documents </span>
            with AI.
          </h1>

          <p>
            Upload technical documentation, ask questions, and get context-aware
            answers backed by relevant source information.
          </p>
        </section>

        <section className="upload-card">
          <div className="section-title">
            <div className="title-icon">
              <FileText size={19} />
            </div>

            <div>
              <h2>Upload Documentation</h2>
              <p>Upload a PDF to create your searchable knowledge base.</p>
            </div>
          </div>

          <div className="upload-area">
            <div className="upload-icon">
              <Upload size={28} />
            </div>

            <h3>{file ? file.name : "Choose a PDF document"}</h3>

            <p>
              {file
                ? "Ready to process your document"
                : "PDF files up to your available system resources"}
            </p>

            <label className="file-button">
              Choose PDF
              <input
                type="file"
                accept=".pdf"
                onChange={(e) => setFile(e.target.files[0])}
              />
            </label>

            {file && (
              <button
                className="upload-button"
                onClick={uploadFile}
                disabled={uploading}
              >
                {uploading ? (
                  <>
                    <Loader2 size={17} className="spin" />
                    Processing & Indexing...
                  </>
                ) : (
                  <>
                    <Upload size={17} />
                    Upload & Index
                  </>
                )}
              </button>
            )}

            {uploadMessage && (
              <div
                className={
                  uploadMessage.startsWith("Error")
                    ? "upload-message error"
                    : "upload-message success"
                }
              >
                {!uploadMessage.startsWith("Error") && (
                  <CheckCircle size={16} />
                )}
                {uploadMessage}
              </div>
            )}

            {uploadedFile && !uploadMessage.startsWith("Error") && (
              <div className="active-document">
                <FileText size={16} />
                <span>{uploadedFile}</span>
                <CheckCircle size={16} />
              </div>
            )}
          </div>
        </section>

        <section className="chat-card">
          <div className="chat-header">
            <div className="section-title">
              <div className="title-icon">
                <Bot size={19} />
              </div>

              <div>
                <h2>Ask your documentation</h2>
                <p>Ask questions about the uploaded document.</p>
              </div>
            </div>

            {chatHistory.length > 0 && (
              <button className="clear-button" onClick={clearChat}>
                <Trash2 size={15} />
                New Chat
              </button>
            )}
          </div>

          {chatHistory.length > 0 && (
            <div className="conversation">
              {chatHistory.map((message, index) => (
                <div
                  className={`message ${
                    message.role === "user" ? "user-message" : "ai-message"
                  }`}
                  key={index}
                >
                  <div className="message-icon">
                    {message.role === "user" ? "U" : <Bot size={16} />}
                  </div>

                  <div className="message-content">
                    <span className="message-label">
                      {message.role === "user" ? "You" : "DocuMind AI"}
                    </span>
                    <p>{message.content}</p>
                  </div>
                </div>
              ))}
            </div>
          )}

          <div className="question-box">
            <textarea
              placeholder="Ask something about your documentation..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  askQuestion();
                }
              }}
            />

            <button
              className="ask-button"
              onClick={askQuestion}
              disabled={!question.trim() || loading}
            >
              {loading ? (
                <>
                  <Loader2 size={18} className="spin" />
                  Thinking...
                </>
              ) : (
                <>
                  <Send size={18} />
                  Ask
                </>
              )}
            </button>
          </div>

          {loading && (
            <div className="thinking">
              <div className="thinking-icon">
                <Bot size={16} />
              </div>
              <span>Searching documentation and generating an answer...</span>
            </div>
          )}

          {answer && !loading && (
            <div className="latest-answer">
              <div className="answer-header">
                <div className="answer-icon">
                  <Bot size={17} />
                </div>
                <strong>Latest Answer</strong>
              </div>

              <p>{answer}</p>

              {sources.length > 0 && (
                <div className="sources">
                  <div className="sources-header">
                    <FileText size={17} />
                    <strong>Retrieved Sources</strong>
                    <span>{sources.length} relevant chunks</span>
                  </div>

                  {sources.slice(0, 3).map((source) => (
                    <div className="source" key={source.source}>
                      <div className="source-top">
                        <div className="source-title">
                          <FileText size={15} />
                          Source {source.source}
                        </div>

                        <span className="relevance">
                          Relevance {source.score.toFixed(2)}
                        </span>
                      </div>

                      <p>{source.text}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </section>

        <footer>
          <span>DocuMind AI</span>
          <span>RAG • FAISS • BGE Reranker • Llama 3.2</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
