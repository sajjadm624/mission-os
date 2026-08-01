"use client";

import type { Conversation } from "@/types";

type Props = {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
};

export default function ConversationList({
  conversations,
  activeId,
  onSelect,
  onNew,
  onDelete,
}: Props) {
  return (
    <aside className="w-64 shrink-0 flex flex-col border-r border-zinc-800 bg-zinc-900">
      <div className="p-3 border-b border-zinc-800">
        <button
          onClick={onNew}
          className="w-full flex items-center gap-2 rounded-lg border border-zinc-700 px-3 py-2 text-sm text-zinc-300 hover:bg-zinc-800 transition-colors"
        >
          <svg className="w-4 h-4 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
          </svg>
          New conversation
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto p-2 space-y-0.5">
        {conversations.length === 0 && (
          <p className="text-xs text-zinc-600 text-center py-6">No conversations yet</p>
        )}
        {conversations.map((conv) => (
          <div
            key={conv.id}
            className={`group flex items-center rounded-lg transition-colors ${
              conv.id === activeId ? "bg-zinc-700" : "hover:bg-zinc-800"
            }`}
          >
            <button
              onClick={() => onSelect(conv.id)}
              className="flex-1 min-w-0 text-left px-3 py-2 text-sm truncate"
            >
              <span className={conv.id === activeId ? "text-zinc-100" : "text-zinc-400 group-hover:text-zinc-200"}>
                {conv.title ?? "New conversation"}
              </span>
            </button>
            <button
              onClick={() => onDelete(conv.id)}
              className="hidden group-hover:flex shrink-0 p-2 text-zinc-600 hover:text-red-400 transition-colors"
              title="Delete"
            >
              <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        ))}
      </nav>

      <div className="p-3 border-t border-zinc-800">
        <p className="text-xs text-zinc-500 font-medium">Mission OS</p>
        <p className="text-xs text-zinc-700">Operation Australia 2027</p>
      </div>
    </aside>
  );
}
