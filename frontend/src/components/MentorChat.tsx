import { useRef, useState } from "react";
import { Loader2, Send } from "lucide-react";
import { ChatBubble } from "@/components/ChatBubble";
import { ErrorBanner } from "@/components/ErrorBanner";
import { StarterChips } from "@/components/StarterChips";
import { chat } from "@/lib/api";
import {
  createHistoryId,
  type HistoryEntry,
  type Mentor,
  type MentorPersona,
} from "@/lib/types";
import { buildChatMessages } from "@/lib/utils";

interface MentorChatProps {
  activeMentors: Mentor[];
  activeMentorIds: string[];
  persona: MentorPersona;
  history: HistoryEntry[];
  setHistory: React.Dispatch<React.SetStateAction<HistoryEntry[]>>;
}

export function MentorChat({
  activeMentors,
  activeMentorIds,
  persona,
  history,
  setHistory,
}: MentorChatProps) {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  const mentorHistory = history.filter((h) => h.mode === "mentor");
  const hasSentMessage = mentorHistory.some((h) => h.role === "user");
  const chips = activeMentors[0]?.starter_chips ?? [];

  const scrollToBottom = () => {
    requestAnimationFrame(() => bottomRef.current?.scrollIntoView({ behavior: "smooth" }));
  };

  const sendMessage = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || loading || activeMentorIds.length === 0) return;

    setError(null);
    setLoading(true);
    setInput("");

    const userEntry: HistoryEntry = {
      id: createHistoryId(),
      timestamp: new Date().toISOString(),
      mode: "mentor",
      role: "user",
      mentor_id: null,
      mentor_name: "You",
      content: trimmed,
    };
    setHistory((prev) => [...prev, userEntry]);
    scrollToBottom();

    try {
      const priorMessages = buildChatMessages(mentorHistory, trimmed);
      const { responses } = await chat(activeMentorIds, priorMessages, persona);

      const mentorEntries: HistoryEntry[] = responses.map((r) => ({
        id: createHistoryId(),
        timestamp: new Date().toISOString(),
        mode: "mentor",
        role: "mentor",
        mentor_id: r.mentor_id,
        mentor_name: r.mentor_name,
        content: r.content,
      }));

      setHistory((prev) => [...prev, ...mentorEntries]);
      scrollToBottom();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Chat failed");
    } finally {
      setLoading(false);
    }
  };

  const handleInputKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
      e.preventDefault();
      void sendMessage(input);
    }
  };

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="flex-1 space-y-4 overflow-y-auto pr-2">
        {mentorHistory.length === 0 && (
          <p className="type-body-md py-8 text-center text-[color:var(--text-muted)]">
            Ask your mentor board anything — each active mentor will respond in their voice.
          </p>
        )}
        {mentorHistory.map((entry) => (
          <ChatBubble key={entry.id} entry={entry} />
        ))}
        {loading &&
          activeMentors.map((m) => (
            <div key={m.id} className="flex justify-start">
              <div className="glass-default edge-top-highlight max-w-[85%] rounded-[var(--radius-lg)] px-4 py-3">
                <p className="type-caption mb-2 text-[color:var(--text-muted)]">{m.name}</p>
                <div className="flex items-center gap-2 text-[color:var(--text-secondary)]">
                  <Loader2 className="h-4 w-4 animate-spin" />
                  <span className="type-body-sm">Thinking…</span>
                </div>
              </div>
            </div>
          ))}
        <div ref={bottomRef} />
      </div>

      <div className="mt-4 shrink-0 space-y-3 border-t border-[color:var(--border-subtle)] pt-4">
        {!hasSentMessage && chips.length > 0 && (
          <StarterChips chips={chips} disabled={loading} onSelect={(chip) => void sendMessage(chip)} />
        )}
        {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}
        <form
          className="flex gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            void sendMessage(input);
          }}
        >
          <input
            className="input-meantor flex-1"
            placeholder="Ask your mentors… (Ctrl+Enter to send)"
            value={input}
            disabled={loading}
            onChange={(e) => {
              setInput(e.target.value);
              if (error) setError(null);
            }}
            onKeyDown={handleInputKeyDown}
          />
          <button
            type="submit"
            className="btn-meantor btn-meantor-primary inline-flex items-center gap-2"
            disabled={loading || !input.trim()}
          >
            <Send className="h-4 w-4" />
            Send
          </button>
        </form>
      </div>
    </div>
  );
}
