"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import ConversationList from "@/components/sidebar/ConversationList";
import ChatWindow from "@/components/chat/ChatWindow";
import InputBar from "@/components/chat/InputBar";
import { deleteConversation, fetchConversations, fetchMessages, streamChat } from "@/lib/api";
import type { Conversation, Message } from "@/types";

export default function Home() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [streamingContent, setStreamingContent] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  // Stable ref so event handlers inside the stream closure always see the latest convId
  const activeConvIdRef = useRef<string | null>(null);

  const loadConversations = useCallback(async () => {
    try {
      setConversations(await fetchConversations());
    } catch {
      /* non-fatal */
    }
  }, []);

  const selectConversation = async (convId: string) => {
    setActiveConvId(convId);
    activeConvIdRef.current = convId;
    setStreamingContent("");
    try {
      setMessages(await fetchMessages(convId));
    } catch {
      setMessages([]);
    }
  };

  const handleNewChat = () => {
    setActiveConvId(null);
    activeConvIdRef.current = null;
    setMessages([]);
    setStreamingContent("");
  };

  const handleDelete = async (convId: string) => {
    await deleteConversation(convId);
    if (activeConvId === convId) handleNewChat();
    await loadConversations();
  };

  const handleSend = async (text: string) => {
    if (isStreaming) return;
    setIsStreaming(true);
    setStreamingContent("");

    // Optimistic user message
    const optimisticUserMsg: Message = {
      id: crypto.randomUUID(),
      conversation_id: activeConvIdRef.current ?? "",
      role: "user",
      content: text,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, optimisticUserMsg]);

    let accumulated = "";

    try {
      await streamChat(text, activeConvIdRef.current, {
        onConversationId: (id) => {
          setActiveConvId(id);
          activeConvIdRef.current = id;
          // Fix the optimistic message's conversation_id
          setMessages((prev) =>
            prev.map((m) => (m.id === optimisticUserMsg.id ? { ...m, conversation_id: id } : m))
          );
        },
        onToken: (token) => {
          accumulated += token;
          setStreamingContent(accumulated);
        },
        onDone: () => {
          // Promote streaming content into the messages array
          setMessages((prev) => [
            ...prev,
            {
              id: crypto.randomUUID(),
              conversation_id: activeConvIdRef.current ?? "",
              role: "assistant",
              content: accumulated,
              created_at: new Date().toISOString(),
            },
          ]);
          setStreamingContent("");
          loadConversations();
        },
        onError: (msg) => {
          setMessages((prev) => [
            ...prev,
            {
              id: crypto.randomUUID(),
              conversation_id: activeConvIdRef.current ?? "",
              role: "assistant",
              content: `⚠️ ${msg}`,
              created_at: new Date().toISOString(),
            },
          ]);
          setStreamingContent("");
        },
      });
    } catch (err) {
      console.error("Stream failed:", err);
    } finally {
      setIsStreaming(false);
    }
  };

  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  return (
    <div className="flex h-screen bg-zinc-950 text-zinc-100 overflow-hidden">
      <ConversationList
        conversations={conversations}
        activeId={activeConvId}
        onSelect={selectConversation}
        onNew={handleNewChat}
        onDelete={handleDelete}
      />
      <div className="flex flex-col flex-1 min-w-0">
        <ChatWindow
          messages={messages}
          streamingContent={streamingContent}
          isStreaming={isStreaming}
        />
        <InputBar onSend={handleSend} disabled={isStreaming} />
      </div>
    </div>
  );
}
