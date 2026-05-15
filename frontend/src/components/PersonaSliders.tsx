import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import type { InterviewPersona, MentorPersona } from "@/lib/types";

type PersonaMode = "mentor" | "interview";

const MENTOR_FIELDS: { key: keyof MentorPersona; label: string }[] = [
  { key: "warmth", label: "Warmth" },
  { key: "directness", label: "Directness" },
  { key: "challenge_level", label: "Challenge" },
  { key: "formality", label: "Formality" },
  { key: "detail_depth", label: "Detail depth" },
];

const INTERVIEW_FIELDS: { key: keyof InterviewPersona; label: string }[] = [
  { key: "difficulty", label: "Difficulty" },
  { key: "followup_depth", label: "Follow-up depth" },
  { key: "friendliness", label: "Friendliness" },
  { key: "specificity", label: "Specificity" },
  { key: "pressure", label: "Pressure" },
];

interface PersonaSlidersProps {
  mode: PersonaMode;
  mentorValues: MentorPersona;
  interviewValues: InterviewPersona;
  onMentorChange: (values: MentorPersona) => void;
  onInterviewChange: (values: InterviewPersona) => void;
  onReset: () => void;
}

export function PersonaSliders({
  mode,
  mentorValues,
  interviewValues,
  onMentorChange,
  onInterviewChange,
  onReset,
}: PersonaSlidersProps) {
  const fields = mode === "mentor" ? MENTOR_FIELDS : INTERVIEW_FIELDS;
  const values = mode === "mentor" ? mentorValues : interviewValues;

  const handleChange = (key: string, uiValue: number) => {
    const normalized = uiValue / 100;
    if (mode === "mentor") {
      onMentorChange({ ...mentorValues, [key]: normalized });
    } else {
      onInterviewChange({ ...interviewValues, [key]: normalized });
    }
  };

  return (
    <div className="glass-fluent edge-top-highlight card-meantor flex h-full flex-col gap-5 p-5">
      <div className="flex items-center justify-between gap-2">
        <h2 className="type-heading-sm">
          {mode === "mentor" ? "Mentor persona" : "Interview style"}
        </h2>
        <button type="button" className="btn-meantor btn-meantor-ghost btn-meantor-sm" onClick={onReset}>
          Reset
        </button>
      </div>

      <div className="flex flex-col gap-5 overflow-y-auto pr-1">
        {fields.map(({ key, label }) => {
          const v = values[key as keyof typeof values] as number;
          return (
            <div key={key} className="space-y-2">
              <div className="flex items-center justify-between">
                <Label htmlFor={`slider-${key}`}>{label}</Label>
                <span className="type-caption text-[color:var(--text-muted)]">
                  {Math.round(v * 100)}
                </span>
              </div>
              <Slider
                id={`slider-${key}`}
                min={0}
                max={100}
                step={1}
                value={[Math.round(v * 100)]}
                onValueChange={([next]) => handleChange(key, next ?? 50)}
              />
            </div>
          );
        })}
      </div>
    </div>
  );
}
