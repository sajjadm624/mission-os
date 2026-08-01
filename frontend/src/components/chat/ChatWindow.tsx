"use client";

import { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";
import type { Message } from "@/types";

type Props = {
  messages: Message[];
  streamingContent: string;
  isStreaming: boolean;
};

export default function ChatWindow({ messages, streamingContent, isStreaming }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages.length, streamingContent]);

  if (messages.length === 0 && !isStreaming) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center text-center gap-2 select-none">
        <p className="text-zinc-400 font-semibold text-lg">Mission OS</p>
        <p className="text-zinc-600 text-sm">Operation Australia 2027</p>
        <p className="text-zinc-700 text-xs mt-4">Ask about your mission, CKA preparation, IELTS, universities, or anything else.</p>
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto py-6 space-y-5">
      {messages.map((msg) => (
        <MessageBubble key={msg.id} message={msg} />
      ))}

      {/* Streaming assistant message */}
      {isStreaming && streamingContent && (
        <MessageBubble
          message={{
            id: "__streaming__",
            conversation_id: "",
            role: "assistant",
            content: streamingContent,
            created_at: new Date().toISOString(),
          }}
          isStreaming
        />
      )}

      {/* Thinking indicator before first token */}
      {isStreaming && !streamingContent && (
        <div className="flex items-center gap-1 px-4 text-zinc-600">
          <span className="w-1.5 h-1.5 rounded-full bg-zinc-600 animate-bounce [animation-delay:0ms]" />
          <span className="w-1.5 h-1.5 rounded-full bg-zinc-600 animate-bounce [animation-delay:150ms]" />
          <span className="w-1.5 h-1.5 rounded-full bg-zinc-600 animate-bounce [animation-delay:300ms]" />
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
}
