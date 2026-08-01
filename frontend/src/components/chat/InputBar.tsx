"use client";

import { useRef, useState } from "react";
import type { KeyboardEvent } from "react";

type Props = {
  onSend: (message: string) => void;
  disabled: boolean;
  model?: string;
};

export default function InputBar({ onSend, disabled, model = "qwen2.5:14b" }: Props) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSend = () => {
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
    if (textareaRef.current) textareaRef.current.style.height = "auto";
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setValue(e.target.value);
    const ta = e.target;
    ta.style.height = "auto";
    ta.style.height = `${Math.min(ta.scrollHeight, 200)}px`;
  };

  return (
    <div className="shrink-0 border-t border-zinc-800 p-4">
      <div
        className={`flex items-end gap-3 bg-zinc-900 border rounded-2xl px-4 py-3 transition-colors ${
          disabled ? "border-zinc-800" : "border-zinc-700 focus-within:border-zinc-500"
        }`}
      >
        <textarea
          ref={textareaRef}
          value={value}
          onChange={handleChange}
          onKeyDown={handleKeyDown}
          placeholder={disabled ? "Generating…" : "Message Mission OS  (⏎ send · ⇧⏎ newline)"}
          disabled={disabled}
          rows={1}
          className="flex-1 bg-transparent text-sm text-zinc-100 placeholder-zinc-600 resize-none outline-none leading-relaxed disabled:opacity-40"
          style={{ maxHeight: 200 }}
        />
        <button
          onClick={handleSend}
          disabled={disabled || !value.trim()}
          className="shrink-0 rounded-xl bg-blue-600 p-2 text-white transition-colors hover:bg-blue-500 disabled:opacity-30 disabled:cursor-not-allowed"
          title="Send"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
          </svg>
        </button>
      </div>
      <p className="text-[11px] text-zinc-700 mt-1.5 text-center">
        Local · <span className="font-mono">{model}</span> · All data stays on your machine
      </p>
    </div>
  );
}
