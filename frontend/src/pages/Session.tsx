import { ArrowLeft } from "lucide-react";
import { InternView } from "@/components/InternView";
import { MentorChat } from "@/components/MentorChat";
import { PersonaSliders } from "@/components/PersonaSliders";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { mentorAccentHue } from "@/lib/utils";
import {
  DEFAULT_INTERVIEW_PERSONA,
  DEFAULT_MENTOR_PERSONA,
  type HistoryEntry,
  type InterviewPersona,
  type InterviewSessionState,
  type Mentor,
  type MentorPersona,
  type SessionTab,
} from "@/lib/types";

interface SessionProps {
  activeMentors: Mentor[];
  activeMentorIds: string[];
  mentorPersona: MentorPersona;
  setMentorPersona: React.Dispatch<React.SetStateAction<MentorPersona>>;
  interviewPersona: InterviewPersona;
  setInterviewPersona: React.Dispatch<React.SetStateAction<InterviewPersona>>;
  history: HistoryEntry[];
  setHistory: React.Dispatch<React.SetStateAction<HistoryEntry[]>>;
  sessionTab: SessionTab;
  setSessionTab: React.Dispatch<React.SetStateAction<SessionTab>>;
  interviewState: InterviewSessionState;
  setInterviewState: React.Dispatch<React.SetStateAction<InterviewSessionState>>;
  onBack: () => void;
}

export function Session({
  activeMentors,
  activeMentorIds,
  mentorPersona,
  setMentorPersona,
  interviewPersona,
  setInterviewPersona,
  history,
  setHistory,
  sessionTab,
  setSessionTab,
  interviewState,
  setInterviewState,
  onBack,
}: SessionProps) {
  return (
    <main className="relative mx-auto flex min-h-screen w-full max-w-7xl flex-col gap-6 px-6 py-8">
      <header className="glass-fluent edge-top-highlight card-meantor flex flex-wrap items-center justify-between gap-4 p-4">
        <div className="flex items-center gap-4">
          <button type="button" className="btn-meantor btn-meantor-ghost" onClick={onBack}>
            <ArrowLeft className="mr-1 inline h-4 w-4" />
            Back
          </button>
          <div>
            <p className="type-overline text-brand">Session</p>
            <h1 className="type-heading-md gradient-text">Mentor.me</h1>
          </div>
        </div>
        <div className="flex flex-col items-end gap-2">
          <p className="type-caption text-[color:var(--text-muted)]">
            Board ({activeMentors.length}/3)
          </p>
          <div className="flex flex-wrap items-center gap-2">
            {activeMentors.map((m) => {
              const hue = mentorAccentHue(m.id);
              return (
                <span
                  key={m.id}
                  className="badge-meantor badge-meantor-subtle inline-flex items-center gap-2"
                >
                  <span
                    className="flex h-6 w-6 items-center justify-center rounded-pill text-xs font-bold text-brand"
                    style={{ backgroundColor: `hsl(${hue} 40% 20% / 0.35)` }}
                  >
                    {m.name.charAt(0)}
                  </span>
                  {m.name}
                </span>
              );
            })}
          </div>
        </div>
      </header>

      <div className="flex min-h-0 flex-1 flex-col gap-6 lg:flex-row">
        <aside className="w-full shrink-0 lg:w-80">
          <PersonaSliders
            mode={sessionTab}
            mentorValues={mentorPersona}
            interviewValues={interviewPersona}
            onMentorChange={setMentorPersona}
            onInterviewChange={setInterviewPersona}
            onReset={() => {
              if (sessionTab === "mentor") setMentorPersona({ ...DEFAULT_MENTOR_PERSONA });
              else setInterviewPersona({ ...DEFAULT_INTERVIEW_PERSONA });
            }}
          />
        </aside>

        <section className="glass-default edge-top-highlight card-meantor flex min-h-[70vh] flex-1 flex-col p-4 md:p-6">
          <Tabs
            value={sessionTab}
            onValueChange={(v) => setSessionTab(v as SessionTab)}
            className="flex min-h-0 flex-1 flex-col"
          >
            <TabsList>
              <TabsTrigger value="mentor">Mentor Chat</TabsTrigger>
              <TabsTrigger value="interview">INTERN-View</TabsTrigger>
            </TabsList>

            <TabsContent
              value="mentor"
              forceMount
              className="flex min-h-[60vh] flex-1 flex-col data-[state=inactive]:hidden"
            >
              <MentorChat
                activeMentors={activeMentors}
                activeMentorIds={activeMentorIds}
                persona={mentorPersona}
                history={history}
                setHistory={setHistory}
              />
            </TabsContent>

            <TabsContent
              value="interview"
              forceMount
              className="flex min-h-[60vh] flex-1 flex-col data-[state=inactive]:hidden"
            >
              <InternView
                activeMentorIds={activeMentorIds}
                activeMentors={activeMentors}
                interviewPersona={interviewPersona}
                interviewState={interviewState}
                setInterviewState={setInterviewState}
                history={history}
                setHistory={setHistory}
              />
            </TabsContent>
          </Tabs>
        </section>
      </div>
    </main>
  );
}
