export type MessageRole = "user" | "assistant" | "system";

export type Message = {
  id: string;
  conversation_id: string;
  role: MessageRole;
  content: string;
  created_at: string;
};

export type Conversation = {
  id: string;
  title: string | null;
  agent: string;
  created_at: string;
  updated_at: string;
};

export type ChatRequest = {
  message: string;
  conversation_id?: string;
  agent?: string;
};

export type StreamEvent =
  | { type: "conversation_id"; conversation_id: string }
  | { type: "token"; content: string }
  | { type: "done" }
  | { type: "error"; content: string };
