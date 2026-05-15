import { useMemo, useState } from "react";
import { Dashboard } from "@/pages/Dashboard";
import { Session } from "@/pages/Session";
import {
  DEFAULT_INTERVIEW_PERSONA,
  DEFAULT_INTERVIEW_SESSION,
  DEFAULT_MENTOR_PERSONA,
  type HistoryEntry,
  type InterviewPersona,
  type InterviewSessionState,
  type Mentor,
  type MentorPersona,
  type SessionTab,
} from "@/lib/types";

type View = "dashboard" | "session";

function App() {
  const [view, setView] = useState<View>("dashboard");
  const [mentors, setMentors] = useState<Mentor[]>([]);
  const [activeMentorIds, setActiveMentorIds] = useState<string[]>([]);
  const [mentorPersona, setMentorPersona] = useState<MentorPersona>(DEFAULT_MENTOR_PERSONA);
  const [interviewPersona, setInterviewPersona] =
    useState<InterviewPersona>(DEFAULT_INTERVIEW_PERSONA);
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [sessionTab, setSessionTab] = useState<SessionTab>("mentor");
  const [interviewState, setInterviewState] =
    useState<InterviewSessionState>(DEFAULT_INTERVIEW_SESSION);

  const activeMentors = useMemo(
    () => mentors.filter((m) => activeMentorIds.includes(m.id)),
    [mentors, activeMentorIds],
  );

  return (
    <>
      <div className="grain-overlay" />
      <div className="mesh-bg" />
      {view === "dashboard" ? (
        <Dashboard
          mentors={mentors}
          setMentors={setMentors}
          activeMentorIds={activeMentorIds}
          setActiveMentorIds={setActiveMentorIds}
          onEnterSession={() => setView("session")}
        />
      ) : (
        <Session
          activeMentors={activeMentors}
          activeMentorIds={activeMentorIds}
          mentorPersona={mentorPersona}
          setMentorPersona={setMentorPersona}
          interviewPersona={interviewPersona}
          setInterviewPersona={setInterviewPersona}
          history={history}
          setHistory={setHistory}
          sessionTab={sessionTab}
          setSessionTab={setSessionTab}
          interviewState={interviewState}
          setInterviewState={setInterviewState}
          onBack={() => setView("dashboard")}
        />
      )}
    </>
  );
}

export default App;
