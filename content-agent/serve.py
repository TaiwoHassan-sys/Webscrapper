from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import subprocess
import textwrap

app = FastAPI()


def _run_pipeline():
    proc = subprocess.run(
        ["python", "run_daily.py"],
        capture_output=True,
        text=True,
    )
    return proc


class ChatRequest(BaseModel):
    message: str


@app.get("/", response_class=HTMLResponse)
def index():
    html = textwrap.dedent(
        """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0" />
            <title>Content Hub Assistant</title>
            <style>
                :root {
                    color-scheme: light dark;
                    font-family: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                }
                body {
                    margin: 0;
                    background: radial-gradient(circle at top, #1f2937 0%, #111827 60%, #0b1120 100%);
                    min-height: 100vh;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    padding: 32px;
                    color: #f9fafb;
                }
                .chat-shell {
                    background: rgba(15, 23, 42, 0.85);
                    border: 1px solid rgba(148, 163, 184, 0.35);
                    border-radius: 24px;
                    box-shadow: 0 24px 60px rgba(15, 23, 42, 0.5);
                    width: min(960px, 100%);
                    height: min(720px, 90vh);
                    display: flex;
                    flex-direction: column;
                    overflow: hidden;
                    backdrop-filter: blur(10px);
                }
                header {
                    padding: 24px 32px;
                    border-bottom: 1px solid rgba(148, 163, 184, 0.2);
                    display: flex;
                    align-items: center;
                    gap: 16px;
                }
                header h1 {
                    margin: 0;
                    font-size: 1.75rem;
                    letter-spacing: 0.04em;
                }
                header p {
                    margin: 4px 0 0 0;
                    color: rgba(226, 232, 240, 0.75);
                    font-size: 0.95rem;
                }
                .dot {
                    width: 12px;
                    height: 12px;
                    border-radius: 999px;
                    background: #34d399;
                    box-shadow: 0 0 12px rgba(52, 211, 153, 0.65);
                }
                #chat {
                    flex: 1;
                    overflow-y: auto;
                    padding: 32px;
                    display: flex;
                    flex-direction: column;
                    gap: 18px;
                    scrollbar-width: thin;
                }
                .bubble {
                    max-width: 78%;
                    padding: 16px 20px;
                    border-radius: 18px;
                    line-height: 1.6;
                    letter-spacing: 0.01em;
                    white-space: pre-wrap;
                }
                .bubble.bot {
                    align-self: flex-start;
                    background: linear-gradient(140deg, rgba(56, 189, 248, 0.25), rgba(103, 232, 249, 0.12));
                    border: 1px solid rgba(56, 189, 248, 0.3);
                }
                .bubble.user {
                    align-self: flex-end;
                    background: rgba(226, 232, 240, 0.15);
                    border: 1px solid rgba(148, 163, 184, 0.35);
                }
                .bubble pre {
                    margin: 12px 0 0;
                    padding: 12px;
                    background: rgba(15, 23, 42, 0.55);
                    border-radius: 12px;
                    overflow-x: auto;
                }
                form {
                    display: flex;
                    gap: 16px;
                    padding: 24px 32px 32px;
                    background: linear-gradient(0deg, rgba(15, 23, 42, 0.92), rgba(15, 23, 42, 0.75));
                    border-top: 1px solid rgba(148, 163, 184, 0.2);
                }
                input[type="text"] {
                    flex: 1;
                    padding: 16px 20px;
                    border-radius: 14px;
                    border: 1px solid rgba(148, 163, 184, 0.35);
                    background: rgba(15, 23, 42, 0.6);
                    color: inherit;
                    font-size: 1rem;
                }
                input[type="text"]:focus {
                    outline: 2px solid rgba(56, 189, 248, 0.45);
                }
                button {
                    padding: 0 26px;
                    border-radius: 14px;
                    border: none;
                    font-weight: 600;
                    font-size: 1rem;
                    cursor: pointer;
                    background: linear-gradient(135deg, #38bdf8, #22d3ee);
                    color: #0f172a;
                    transition: transform 0.15s ease, box-shadow 0.15s ease;
                }
                button:hover {
                    transform: translateY(-1px);
                    box-shadow: 0 10px 30px rgba(34, 211, 238, 0.45);
                }
                button:disabled {
                    opacity: 0.65;
                    cursor: not-allowed;
                    box-shadow: none;
                }
                @media (max-width: 768px) {
                    body {
                        padding: 12px;
                    }
                    .chat-shell {
                        height: 100vh;
                        border-radius: 0;
                    }
                    header {
                        padding: 20px;
                    }
                    #chat {
                        padding: 20px;
                    }
                    form {
                        padding: 20px;
                    }
                }
            </style>
        </head>
        <body>
            <div class="chat-shell">
                <header>
                    <div class="dot"></div>
                    <div>
                        <h1>Content Hub Assistant</h1>
                        <p>Ask me to run the newsletter pipeline or request guidance.</p>
                    </div>
                </header>
                <main id="chat">
                    <div class="bubble bot">👋 Hi! I'm ready to orchestrate your Content Hub pipeline. Say <strong>run</strong> to process Gmail newsletters or ask what I can do.</div>
                </main>
                <form id="chat-form">
                    <input id="message" type="text" name="message" autocomplete="off" placeholder="Type 'run' to start the pipeline..." required />
                    <button type="submit">Send</button>
                </form>
            </div>
            <script>
                const chat = document.getElementById('chat');
                const form = document.getElementById('chat-form');
                const input = document.getElementById('message');

                const appendMessage = (sender, text, stdout = '', stderr = '') => {
                    const bubble = document.createElement('div');
                    bubble.className = `bubble ${sender}`;
                    bubble.textContent = text;
                    const cleanStdout = typeof stdout === 'string' ? stdout.trim() : '';
                    const cleanStderr = typeof stderr === 'string' ? stderr.trim() : '';
                    if (cleanStdout || cleanStderr) {
                        const pre = document.createElement('pre');
                        let content = '';
                        if (cleanStdout) {
                            content += `stdout\n${cleanStdout}\n\n`;
                        }
                        if (cleanStderr) {
                            content += `stderr\n${cleanStderr}`;
                        }
                        pre.textContent = content.trim();
                        bubble.appendChild(pre);
                    }
                    chat.appendChild(bubble);
                    chat.scrollTop = chat.scrollHeight;
                };

                form.addEventListener('submit', async (event) => {
                    event.preventDefault();
                    const message = input.value.trim();
                    if (!message) {
                        return;
                    }
                    appendMessage('user', message);
                    input.value = '';
                    input.focus();
                    const button = form.querySelector('button');
                    button.disabled = true;
                    try {
                        const response = await fetch('/chat', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ message }),
                        });
                        if (!response.ok) {
                            throw new Error(`Request failed with status ${response.status}`);
                        }
                        const data = await response.json();
                        appendMessage('bot', data.reply, data.stdout, data.stderr);
                    } catch (error) {
                        appendMessage('bot', `⚠️ ${error.message}`);
                    } finally {
                        button.disabled = false;
                    }
                });
            </script>
        </body>
        </html>
        """
    )
    return HTMLResponse(content=html)


@app.post("/run")
def run():
    proc = _run_pipeline()
    return {"ok": proc.returncode == 0, "stdout": proc.stdout, "stderr": proc.stderr}


@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    normalized = message.lower()
    if "run" in normalized or "start" in normalized or "execute" in normalized:
        proc = _run_pipeline()
        reply = "Pipeline run complete." if proc.returncode == 0 else "Pipeline run finished with issues."
        return {
            "reply": reply,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
        }

    guidance = (
        "I can orchestrate the content pipeline. Say 'run' to process newsletters, "
        "or ask about setup for Gmail, Sheets, or OpenAI credentials."
    )
    return {"reply": guidance, "stdout": "", "stderr": ""}
