import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import type { ChatMessage, HistoryEntry } from "@/lib/types";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Stable hue (120–200) for mentor accent borders/avatars from mentor id. */
export function mentorAccentHue(mentorId: string | null): number {
  if (!mentorId) return 161;
  let hash = 0;
  for (let i = 0; i < mentorId.length; i++) {
    hash = mentorId.charCodeAt(i) + ((hash << 5) - hash);
  }
  return 120 + (Math.abs(hash) % 80);
}

/** Collapse consecutive mentor replies into one assistant turn for /api/chat. */
export function buildChatMessages(
  mentorHistory: HistoryEntry[],
  newUserMessage: string,
): ChatMessage[] {
  const messages: ChatMessage[] = [];
  let pendingMentors: HistoryEntry[] = [];

  const flushMentors = () => {
    if (pendingMentors.length === 0) return;
    const content = pendingMentors
      .map((e) => `[${e.mentor_name}]: ${e.content}`)
      .join("\n\n");
    messages.push({ role: "assistant", content });
    pendingMentors = [];
  };

  for (const entry of mentorHistory) {
    if (entry.role === "user") {
      flushMentors();
      messages.push({ role: "user", content: entry.content });
    } else {
      pendingMentors.push(entry);
    }
  }
  flushMentors();
  messages.push({ role: "user", content: newUserMessage });
  return messages;
}
