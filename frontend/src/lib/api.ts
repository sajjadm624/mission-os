import type { Conversation, Message, StreamEvent } from "@/types";

const API = "/api/backend";

export async function fetchConversations(): Promise<Conversation[]> {
  const res = await fetch(`${API}/conversations`);
  if (!res.ok) throw new Error("Failed to fetch conversations");
  return res.json();
}

export async function fetchMessages(convId: string): Promise<Message[]> {
  const res = await fetch(`${API}/conversations/${convId}/messages`);
  if (!res.ok) throw new Error("Failed to fetch messages");
  return res.json();
}

export async function deleteConversation(convId: string): Promise<void> {
  await fetch(`${API}/conversations/${convId}`, { method: "DELETE" });
}

/**
 * Open a streaming chat request via the Next.js Route Handler (avoids rewrite buffering).
 * Returns after the stream closes.
 */
export async function streamChat(
  message: string,
  convId: string | null,
  handlers: {
    onConversationId: (id: string) => void;
    onToken: (token: string) => void;
    onDone: () => void;
    onError: (msg: string) => void;
  }
): Promise<void> {
  const res = await fetch("/api/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, conversation_id: convId ?? undefined }),
  });

  if (!res.ok || !res.body) {
    handlers.onError(`HTTP ${res.status}`);
    return;
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";

    for (const line of lines) {
      if (!line.startsWith("data: ")) continue;
      const raw = line.slice(6).trim();
      if (!raw) continue;

      const event: StreamEvent = JSON.parse(raw);

      if (event.type === "conversation_id") handlers.onConversationId(event.conversation_id);
      else if (event.type === "token") handlers.onToken(event.content);
      else if (event.type === "done") handlers.onDone();
      else if (event.type === "error") handlers.onError(event.content);
    }
  }
}
